from typing import List, Optional
from sqlalchemy.orm import Session

from src.models.invariante import Invariante
from src.models.account_detail import AccountDetail
from src.models.pledged_assets import PledgedAssets
from src.models.collateral import Collateral
from src.models.guarantee import Guarantee 
from sqlalchemy import cast, String

from src.models.simulaciones_isins import SimulacionIsins


from sqlalchemy import func, literal, case
from src.extensions import db
from flask import current_app

import pandas as pd

class InvarianteRepository:

    def __init__(self, session: Optional[Session] = None):
        self.session = session or db.session
        current_app.logger.info("InvarianteRepository inicializado con sesión: %s", self.session)

    def get_by_isin(self,isin_list):
        query = (
            self.session.query(
                Invariante) 
            .where(Invariante.isin.in_(isin_list))
        .all()
        ) 
        # Convert the result set to a list of dictionaries
        result = [
            {column.name: getattr(row, column.name) for column in Invariante.__table__.columns}
            for row in query
        ]

        return result

    def get_elegibles(self, url_param, collaterals = None, filter_value: str = None) -> List[Invariante]:
        """
        Devuelve todos los registros de Invariante donde elegibilidad = 1
        """

        try:   

            if filter_value == "Fondos":
                filter_items = ["Fondo"]
            elif filter_value == "Bonos":
                filter_items = ["Renta Fija", "Titulización", "Renta Fija - Otro"]

            elif filter_value == "Acciones":
                filter_items = ["Renta Variable", "Renta Variable - Otro"]

            elif filter_value == "Efectivo":
                filter_items = ["Cash - Otro"]
            



            if url_param == 'ficticia':

                query = (
                    self.session.query(Invariante.isin,
                                       Invariante.nombre_activo,
                                       Invariante.desc_tipo_instrumento,
                                       Invariante.precio,
                                       Invariante.volatilidad,
                                       Invariante.desc_clase_activo,
                                       Invariante.elegible_por,
                                       Invariante.desc_bono,
                                       Invariante.vencimiento,
                                       Invariante.rating,
                                       Invariante.elegibilidad,
                                       Invariante.haircut_vol,
                                       Invariante.haircut_div,
                                       Invariante.elegibilidad_hc,
                                        literal(0).label("Títulos pignorados"),
                                        literal(0).label("Valor posición"),
                                        literal(0).label("Número títulos")) 
                    .where(Invariante.desc_tipo_instrumento.in_(filter_items))
                    .statement
                )

            elif url_param == 'existente':

                try:
                                    # 1) Posiciones de la cartera (por collateral) -> SOLO para sacar número títulos y conectar con pledged_assets
                    pos = (
                        self.session.query(
                            AccountDetail.id.label("account_detail_id"),
                            AccountDetail.collateral_id.label("collateral_id"),
                            AccountDetail.isin.label("isin"),
                            AccountDetail.number_of_titles.label("number_of_titles"),
                        )
                        .filter(AccountDetail.collateral_id.in_(collaterals))
                        .filter(AccountDetail.number_of_titles > 0)
                        .subquery("pos")
                    )

                    # 2) Pignoración ISIN-a-ISIN: sumar pledged_assets por account_detail_id
                    pa_agg = (
                        self.session.query(
                            PledgedAssets.account_detail_id.label("account_detail_id"),
                            func.sum(PledgedAssets.quantity).label("pa_quantity"),
                        )
                        .group_by(PledgedAssets.account_detail_id)
                        .subquery("pa_agg")
                    )

                    # 3) Guarantee: si puede haber varias por collateral, elegimos 1 (la de id mayor) usando window function
                    g_ranked = (
                        self.session.query(
                            Guarantee.id.label("guarantee_id"),
                            Guarantee.collateral_id.label("collateral_id"),
                            Guarantee.amount_applied.label("amount_applied"),
                            Guarantee.percentage_applied.label("percentage_applied"),
                            func.row_number()
                                .over(
                                    partition_by=Guarantee.collateral_id,
                                    order_by=Guarantee.id.desc()
                                )
                                .label("rn"),
                        )
                        .filter(Guarantee.collateral_id.in_(collaterals))
                        .subquery("g_ranked")
                    )

                    g = (
                        self.session.query(
                            g_ranked.c.guarantee_id,
                            g_ranked.c.collateral_id,
                            g_ranked.c.amount_applied,
                            g_ranked.c.percentage_applied,
                        )
                        .filter(g_ranked.c.rn == 1)
                        .subquery("g")
                    )

                    # 4) Valor total de la cartera (para caso IMPORTE): sum(number_of_titles * precio) para los ISIN en pos
                    tot = (
                        self.session.query(
                            pos.c.collateral_id.label("collateral_id"),
                            func.sum(pos.c.number_of_titles * Invariante.precio).label("total_value"),
                        )
                        .select_from(pos)
                        .join(Invariante, Invariante.isin == pos.c.isin)
                        .group_by(pos.c.collateral_id)
                        .subquery("tot")
                    )

                    # 5) % aplicado final (porcentaje directo o derivado de amount/total)
                    #    Ajuste si percentage_applied viene en 0..100:
                    #    pct_from_percentage = (g.c.percentage_applied / 100.0)
                    pct_from_percentage = g.c.percentage_applied  # <-- cambia si está en 0..100

                    pct_applied = case(
                        (g.c.percentage_applied.isnot(None), pct_from_percentage),
                        (
                            g.c.amount_applied.isnot(None),
                            case(
                                (func.coalesce(tot.c.total_value, 0) > 0, g.c.amount_applied / tot.c.total_value),
                                else_=literal(0),
                            ),
                        ),
                        else_=literal(0),
                    )

                    # 6) Títulos pignorados (3 casos):
                    #    - Si existe fila en pa_agg (ISIN-a-ISIN) -> usar pa_quantity
                    #    - Si no -> pct_applied * number_of_titles (por porcentaje o por importe)
                    titulos_pignorados_expr = case(
                        # OJO: comprobamos existencia de account_detail en pa_agg, no pa_quantity
                        # (si la suma da 0, sigue siendo ISIN-a-ISIN)
                        (pa_agg.c.account_detail_id.isnot(None), func.coalesce(pa_agg.c.pa_quantity, 0)),
                        else_=(func.coalesce(pct_applied, 0) * func.coalesce(pos.c.number_of_titles, 0)),
                    )

                    # 7) Query final: BASE = Invariante (para mantener TODOS los elegibles)
                    query = (
                        self.session.query(
                            Invariante.isin,
                            Invariante.nombre_activo,
                            Invariante.desc_tipo_instrumento,
                            Invariante.precio,
                            Invariante.volatilidad,
                            Invariante.desc_clase_activo,
                            Invariante.elegible_por,
                            Invariante.desc_bono,
                            Invariante.vencimiento,
                            Invariante.rating,
                            Invariante.elegibilidad,
                            Invariante.haircut_vol,
                            Invariante.haircut_div,
                            Invariante.elegibilidad_hc,
                            func.coalesce(titulos_pignorados_expr, 0).label("Títulos pignorados"),
                            (func.coalesce(titulos_pignorados_expr, 0) * Invariante.precio).label("Valor posición"),
                            func.coalesce(pos.c.number_of_titles, 0).label("Número títulos"),
                        )
                        .select_from(Invariante)
                        .outerjoin(pos, pos.c.isin == Invariante.isin)
                        .outerjoin(pa_agg, pa_agg.c.account_detail_id == pos.c.account_detail_id)
                        .outerjoin(g, g.c.collateral_id == pos.c.collateral_id)
                        .outerjoin(tot, tot.c.collateral_id == pos.c.collateral_id)
                        .where(Invariante.desc_tipo_instrumento.in_(filter_items))
                    ).statement

                except Exception as e:
                    current_app.logger.error("Fallo en la query:", e)
                    return {}
                            

            elif url_param == 'previa':

                subq = (
                    self.session.query(
                        SimulacionIsins.isin,
                        SimulacionIsins.titulos_pignorados,
                        SimulacionIsins.numero_titulos
                    )
                    .where(SimulacionIsins.id_simulacion == collaterals)
                    .subquery()
                )

                query = (
                    self.session.query(
                        Invariante.isin,
                        Invariante.nombre_activo,
                        Invariante.desc_tipo_instrumento,
                        Invariante.precio,
                        Invariante.volatilidad,
                        Invariante.desc_clase_activo,
                        Invariante.elegible_por,
                        Invariante.desc_bono,
                        Invariante.vencimiento,
                        Invariante.rating,
                        Invariante.elegibilidad,
                        Invariante.haircut_vol,
                        Invariante.haircut_div,
                        Invariante.elegibilidad_hc,
                        func.coalesce(subq.c.titulos_pignorados, 0).label("Títulos pignorados"),
                         (
                            func.coalesce(subq.c.titulos_pignorados, 0) * Invariante.precio
                        ).label("Valor posición"),
                        func.coalesce(subq.c.numero_titulos, 0).label("Número títulos")
                    )
                    .outerjoin(subq, subq.c.isin == Invariante.isin) 
                    .where(Invariante.desc_tipo_instrumento.in_(filter_items))
                ).statement


            df = pd.read_sql(query, db.session.connection())  

            return df
            

        except Exception as e: 
            current_app.logger.error("Error al obtener invariantes elegibles: %s", e)
            raise


    def get_selected(self) -> List[Invariante]:
        """
        Devuelve todos los registros de Invariante donde elegibilidad = 1
        """
        try:
            resultados = (
                self.session.query(Invariante) 
                .all()
            )
            current_app.logger.info("Se encontraron %s registros elegibles", len(resultados))
            return resultados
        except Exception as e:
            current_app.logger.error("Error al obtener invariantes elegibles: %s", e)
            raise
    