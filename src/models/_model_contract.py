from flask import current_app

import sqlite3
import os
import pandas as pd
import numpy as np
from sqlalchemy.orm.context import FromStatement
from sqlalchemy import func, and_, literal, case, cast, String
from sqlalchemy.sql import column
import random
import math
import dash

from sqlalchemy import Select, UpdateBase, text
from sqlalchemy.dialects import postgresql
from sqlalchemy.orm import aliased
from src.extensions import db

from src.models.contract import Contract
from src.models.constants.risky_product import RiskyProduct
from src.models.constants.guarantee_type import GuaranteeType
from src.models.constants.deadline_unit import DeadlineUnit
from src.models.constants.periodicity import Periodicity
from src.models.constants.interest_rate_model import InterestRateMode
from src.models.constants.intervention_type import InterventionType
from src.models.constants.intervention_nature import InterventionNature
from src.models.constants.status import Status
from src.models.constants.deprecation_rate import DepreciationRate
from src.models.constants.collateral_type import CollateralType

from src.models.client_contract import ClientContract
from src.models.client import Client
from src.models.client_collateral import ClientCollateral
from src.models.collateral import Collateral
from src.models.account_detail import AccountDetail
from src.models.security_price import SecurityPrice
from src.models.outstanding_balance import OutstandingBalance
from src.models.pledged_assets import PledgedAssets
from src.models.guarantee import Guarantee
from src.models.attachment_info import AttachmentInfo
from src.models.notice import Notice

from flask import current_app
 

divisa = 'EUR'
fecha_valoracion = '2023-09-01'
columnas_a_quitar = ['ID_USER_ALTA', 'ID_USER_MOD', 'FCH_ALTA', 'FCH_MOD'] 
ID_USER_ALTA = 1  
    

def obtener_datos_contratos_paginados(page_size=10, offset=0, filter=None):   
    try:  
        with current_app.app_context():
            current_app.logger.info("Consultando contratos con paginación y filtro.")  
            query = db.session.query( 
                                    Contract.contract_number.label("Número de contrato"),
                                    RiskyProduct.name.label("Producto"),  
                                    Contract.risky_sub_product.label("Tipo de Producto"),  
                                    Contract.amount_granted_euros.label("Importe concedido"), 
                                    Contract.approval_user.label("Cliente"),
                                    Status.name.label("Estado")) \
                                    .outerjoin(RiskyProduct, Contract.risky_product_id == RiskyProduct.id) \
                                    .outerjoin(Status,Contract.status_id == Status.id) 
            if filter:
                pattern = f"%{filter}%"
                query = query.filter(Contract.contract_number.like(pattern))
    
            query = query.limit(page_size).offset(offset) 

            contratos_data = pd.read_sql(query.statement, db.session.connection())   
            # Formatear la columna del importe
            contratos_data['Importe concedido'] = contratos_data['Importe concedido'].apply(
                                                                                            lambda x: None if pd.isna(x) else f"{x:,.0f} €"
                                                                                        ).str.replace(',', '.') 

            # Añadir columna de estado aleatorio
            columnas_existentes = [col for col in columnas_a_quitar if col in contratos_data.columns]
            contratos_data = contratos_data.drop(columns=columnas_existentes)  
            return contratos_data
    except Exception as e:
        current_app.logger.error("Error fetching data: %s", e)
        return None
    
def get_total_filtered_contracts(filter=None) -> int:
    with current_app.app_context():
        query = db.session.query(Contract)
        if filter:
            pattern = f"%{filter}%"
            query = query.filter(Contract.contract_number.like(pattern))
        return query.count()

def get_npages_contracts(page_size=10, filter=None):
    total = get_total_filtered_contracts(filter)
    return math.ceil(total / page_size)
    
interest_instalments = aliased(Periodicity)
tactical_renewal = aliased(Periodicity)
principal_repayments = aliased(Periodicity)
period = aliased(Periodicity)
availability = aliased(Periodicity)
manteinance = aliased(Periodicity) 
rating_frequency = aliased(Periodicity)
outstanding_alias = aliased(OutstandingBalance)

# # Obtener detalles contratos
def obtener_detalles_contrato(id_contrato): 
    try:
        with current_app.app_context():
            id_contrato = int(id_contrato)
    
            latest_outstanding_balance_subq = (
                db.session.query(OutstandingBalance.contract_id, 
                                func.max(OutstandingBalance.id).label("max_id")).group_by(OutstandingBalance.contract_id).subquery())
            subquery = (db.session.query(latest_outstanding_balance_subq.c.contract_id, 
                                        latest_outstanding_balance_subq.c.max_id,
                                            outstanding_alias.outstanding_balance,
                                        ).outerjoin(outstanding_alias, latest_outstanding_balance_subq.c.max_id == outstanding_alias.id).subquery()) 
            df_dispuesto = pd.read_sql(
                    db.session.query(subquery.c.contract_id, subquery.c.outstanding_balance).filter(subquery.c.contract_id == id_contrato).statement,
                    db.session.connection()) 
            
            current_app.logger.info("Obteniendo detalles del contrato ID: %d", id_contrato)
            query = db.session.query(
                                    Contract.id, 
                                    Contract.contract_number.label("NUMERO_CONTRATO"), \
                                    Contract.source_system.label("SISTEMA_FUENTE"), \
                                    Contract.sequence.label("SECUENCIA"), \
                                    RiskyProduct.name.label("PRODUCTO_RIESGOS"),
                                    Contract.risky_sub_product.label("SUBPRODUCTO_RIESGOS"),
                                    GuaranteeType.name.label("TIPO_GARANTIA"),
                                    Contract.operation_destination.label("DESTINO_OPERACION"),
                                    Contract.operation_currency.label("DIVISA_OPERACION"),
                                    Contract.amount_granted_currency.label("IMPORTE_CONCEDIDO_DIVISA"), \
                                    Contract.amount_granted_euros.label("IMPORTE_CONCEDIDO_EUROS"), \
                                    Contract.deadline.label("PLAZO"),
                                    DeadlineUnit.name.label("UNIDAD_PLAZO"),
                                    Contract.banker.label("BANQUERO"),
                                    Contract.office.label("OFICINA"),
                                    cast(Contract.request_date, String).label("FECHA_SOLICITUD"),
                                    cast(Contract.approval_date, String).label("FECHA_APROBACION"),
                                    cast(Contract.notary_sign_date, String).label("FECHA_FIRMA_NOTARIO"),
                                    cast(Contract.formalization_date, String).label("FECHA_FORMALIZACION"),
                                    Contract.operation_without_maturity.label("OPERACION_SIN_VENCIMIENTO"),
                                    cast(Contract.expiry_date, String).label("FECHA_VENCIMIENTO"),
                                    tactical_renewal.name.label("PERIODICIDAD_RENOVACION_TACTICA"),   
                                    cast(Contract.next_tacit_renewal_date, String).label("FECHA_PROXIMA_RENOVACION_TACTICA"),
                                    Contract.approval_user.label("USUARIO_RESPONSABLE"),
                                    Contract.formalization_user.label("USUARIO_FORMALIZACION"),
                                    InterestRateMode.name.label("MODALIDAD_TIPO_INTERES"), 
                                    Contract.initial_annual_interest_rate.label("TIPO_INTERES_ANUAL_INICIAL"),
                                    cast(Contract.end_date_of_the_initial_interest_rate, String).label("FECHA_FIN_TIPO_INTERES_INICIAL"),
                                    Contract.reference_index.label("INDICE_REFERENCIA"),
                                    (Contract.spread).label("DIFERENCIAL"),
                                    (Contract.value_of_annual_interest_rate).label("VALOR_TIPO_INTERES_ANUAL"), 
                                    period.name.label("PERIODICIDAD_REPRECIO"),
                                    cast(Contract.next_repricing_date, String).label("FECHA_PROXIMO_REPRECIO"),
                                    Contract.interest_rate_floor.label("SUELO_TIPO_INTERES"),
                                    Contract.interest_rate_cap.label("TECHO_TIPO_INTERES"),
                                    Contract.bonuses_life_insurance.label("BONIFICACION_SEGURO_VIDA"),
                                    Contract.bonuses_investment_product_pension_fund.label("BONIFICACION_PRODUCTO_INVERSION"),
                                    Contract.bonuses_payroll_recurring_income.label("BONIFICACION_NOMINA"),
                                    Contract.bonuses_other.label("BONIFICACION_OTROS"),
                                    Contract.bonuses_step_up_clause.label("CLAUSULA_STEP_UP"),      
                                    Contract.portfolio_amount_under_step_up.label("IMPORTE_CARTERA_STEP_UP"),
                                    Contract.maximum_allowable_drop.label("BAJADA_MAXIMA_STEP_UP"), 
                                    DepreciationRate.name.label("TIPO_AMORTIZACION"), 
                                    Contract.principal_balloon.label("PRINCIPAL_BALLOON"),
                                    interest_instalments.name.label("FRECUENCIA"),
                                    principal_repayments.name.label("PERIODICIDAD_CUOTAS_PRINCIPAL"),
                                    cast(Contract.date_of_the_next_instalment_of_principal, String).label("FECHA_PROXIMA_CUOTA_PRINCIPAL"),
                                    cast(Contract.date_of_the_next_interest_payment, String).label("FECHA_PROXIMA_CUOTA_INTERESES"),
                                    (Contract.opening_commission).label("COMISION_APERTURA"),
                                    (Contract.study_commission).label("COMISION_ESTUDIO"),
                                    (Contract.maintenance_commission).label("COMISION_MANTENIMIENTO"),
                                    manteinance.name.label("PERIODICIDAD_COMISION_MANTENIMIENTO"), 
                                    cast(Contract.date_of_the_next_maintenance_commission, String).label("FECHA_PROXIMA_COMISION_MANTENIMIENTO"),
                                    (Contract.non_availability_fee).label("COMISION_NO_DISPOSICION"),
                                    availability.name.label("PERIODICIDAD_COMISION_NO_DISPOSICION"),
                                    cast(Contract.date_of_the_next_non_disposition_commission, String).label("FECHA_PROXIMA_COMISION_NO_DISPOSICION"),
                                    (Contract.change_of_conditions_fee).label("COMISION_CAMBIO_CONDICIONES"),
                                    (Contract.partial_cancellation_fee).label("COMISION_CANCELACION_PARCIAL"),
                                    (Contract.total_cancellation_fee).label("COMISION_CANCELACION_TOTAL"),
                                    rating_frequency.name.label("FRECUENCIA_VALORACION"),  
                                    (Contract.margin_call).label("MARGIN_CALL"),
                                    (Contract.stop_out).label("STOP_OUT"),
                                    Contract.valuation_limit_in_euro.label("VALORACION_LIMITE_EUROS")  
                                    ).outerjoin(RiskyProduct, Contract.risky_product_id == RiskyProduct.id) \
                                    .outerjoin(GuaranteeType,Contract.guarantee_type_id == GuaranteeType.id) \
                                    .outerjoin(DeadlineUnit,Contract.deadline_unit_id == DeadlineUnit.id) \
                                    .outerjoin(tactical_renewal, Contract.tactical_renewal_periodicity_id == tactical_renewal.id) \
                                    .outerjoin(principal_repayments , Contract.principal_repayments_periodicity_id == principal_repayments.id) \
                                    .outerjoin(period , Contract.periodicity_id == period.id) \
                                    .outerjoin(availability , Contract.availability_commission_periodicity_id == availability.id) \
                                    .outerjoin(manteinance , Contract.maintenance_fee_periodicity_id == manteinance.id) \
                                    .outerjoin(rating_frequency , Contract.rating_frequency_id == rating_frequency.id) \
                                    .outerjoin(interest_instalments , Contract.interest_instalments_periodicity_id == interest_instalments.id) \
                                    .outerjoin(InterestRateMode,Contract.interest_rate_mode_id == InterestRateMode.id) \
                                    .outerjoin(DepreciationRate,Contract.depreciation_rate_id == DepreciationRate.id) \
                                        .where(Contract.id == id_contrato) \
                                    .statement  
            detalles_contrato = pd.read_sql(query, db.session.connection())    
            detalles_contrato = pd.merge(detalles_contrato, df_dispuesto, left_on="id", right_on="contract_id", how="left")
            detalles_contrato.rename(columns={"outstanding_balance": "DISPUESTO"}, inplace=True)
            detalles_contrato.drop(columns=["contract_id"], inplace=True) 

            for col in ['DIFERENCIAL','VALOR_TIPO_INTERES_ANUAL','COMISION_APERTURA','COMISION_NO_DISPOSICION',
                        'COMISION_CAMBIO_CONDICIONES', 'MARGIN_CALL', 'STOP_OUT']: 
                detalles_contrato[col] = pd.to_numeric(detalles_contrato[col], errors='coerce') 
            columnas_existentes = [col for col in columnas_a_quitar if col in detalles_contrato.columns]
            detalles_contrato = detalles_contrato.drop(columns=columnas_existentes) 
            current_app.logger.info("Detalles del contrato ID: %d obtenidos con éxito.", id_contrato)
            return detalles_contrato
    except Exception as e:
        current_app.logger.error("Error fetching contract details for contract ID %d: %s", id_contrato, e)
        current_app.logger.debug("La query ejecutada ha sido: %s", query)
        return None
    
    
# Obtener detalles intervinientes
def obtener_detalles_interviniente(id_contrato) -> None:
    try:
        with current_app.app_context():
            current_app.logger.info("Obteniendo detalles del interviniente para el contrato ID: %d", id_contrato)
            query = db.session.query(ClientContract.intervention_type_id, 
                                        Client.client_name.label("NOMBRE"), 
                                        Client.first_surname.label("APELLIDO_1"),
                                        Client.second_surname.label("APELLIDO_2"),
                                        Client.id.label("ID_INTERVINIENTE"),
                                        Client.code.label("NUM_INTERVINIENTE"),
                                        ClientContract.order_of_intervention.label("ORDEN_INTERVENCION"),
                                        InterventionType.name.label("TIPO_INTERVINIENTE"),
                                        InterventionNature.name.label("NATURALEZA_INTERVENCION"),
                                        (ClientContract.percentage_guaranteed*100).label("PORCENTAGE_GARANTIZADO"),
                                        ClientContract.amount_guaranteed.label("CANTIDAD_GARANTIZADA"),
                                        ClientContract.start_date_of_intervention.label("INICIO_FECHA_INTERVENCION"),
                                        ClientContract.end_date_of_the_intervention.label("FIN_FECHA_INTERVENCION")
                                        ).join(Client,Client.id == ClientContract.client_id) \
                                        .outerjoin(InterventionType)\
                                        .outerjoin(InterventionNature) \
                                        .where(ClientContract.contract_id == id_contrato) \
                                                    .statement 
            intervinientes: pd.DataFrame = pd.read_sql(query,db.session.connection())

            
            for col in ['PORCENTAGE_GARANTIZADO']:
                intervinientes[col] = pd.to_numeric(intervinientes[col], errors='coerce')
                intervinientes[col] = intervinientes[col].round(2)
    
            current_app.logger.info("Detalles del interviniente obtenidos exitosamente para el contrato ID: %d", id_contrato)
            return intervinientes 
    except Exception as e:
        current_app.logger.error("Error al obtener información de intervinientes para el contrato ID %d: %s", id_contrato, e)
        return None
 

# # Obtener detalles cartera
def obtener_detalles_cartera(id_contrato):
    try:
        with current_app.app_context():
            current_app.logger.info("Obteniendo detalles de la cartera para el contrato ID: %d", id_contrato)
            query = db.session.query(Collateral.id.label("ID_CARTERA"),  
                                    Collateral.code.label("NUMERO_CARTERA"),
                                    Collateral.current_account.label("NUMERO_CUENTA"),
                                    Guarantee.is_pledge_whole_account.label("CUENTA_PIGNORADA"),
                                    Guarantee.amount_applied.label("CANTIDAD_APLICADA"),
                                    Guarantee.percentage_applied.label("PORCENTAJE_APLICADO"),
                                    CollateralType.name.label("TIPO_COLATERAL"),
                                    Collateral.appraisal_value.label("VALOR_HPTC"),
                                    Collateral.is_external.label("EXTERNAL"),
                                    Collateral.type_id.label("TIPO_COLATERAL_ID")
                                    ).join(Guarantee, Guarantee.collateral_id == Collateral.id) \
                                    .join(CollateralType, CollateralType.id == Collateral.type_id) \
                                    .where(Guarantee.contract_id == id_contrato) \
                                    .statement 
            detalles_cartera: pd.DataFrame = pd.read_sql(query,db.session.connection())
            detalles_cartera = detalles_cartera.drop_duplicates()
            current_app.logger.info("Detalles de la cartera obtenidos exitosamente para el contrato ID: {id_contrato}")
            columnas_existentes = [col for col in columnas_a_quitar if col in detalles_cartera.columns]
            detalles_cartera = detalles_cartera.drop(columns=columnas_existentes)
            return detalles_cartera
    except Exception as e:
        current_app.logger.error("Error al obtener detalles de la cartera para el contrato ID {id_contrato}: {e}")
        return None


# Obtener detalles colateral
def obtener_detalles_colateral(id_contrato):
    try:
        with current_app.app_context():
        
            guarantee_ids = db.session.query(
                Guarantee.collateral_id.label("col_id"),
                Guarantee.id.label("g_id")
            ).filter(Guarantee.contract_id == id_contrato, Guarantee.is_pledge_whole_account == False
                    ).cte("guarantee_ids")
    
    
            pledged_assets_ids = db.session.query(
                PledgedAssets.account_detail_id,
                PledgedAssets.quantity
            ).join(guarantee_ids, PledgedAssets.guarantee_id == guarantee_ids.c.g_id) \
                .filter(PledgedAssets.quantity > 0).cte("pledged_assets_ids")
        
    
            guarantee_ids_unpledged = db.session.query(
                Guarantee.collateral_id.label("col_id"),
                Guarantee.id.label("g_id")
            ).filter(Guarantee.contract_id == id_contrato, Guarantee.is_pledge_whole_account == True
            ).cte("guarantee_ids_unpledged")
    
    
            account_details_ids_unpledged = db.session.query(
                AccountDetail.id.label('account_detail_id'),
                AccountDetail.number_of_titles.label('quantity')
            ).join(guarantee_ids_unpledged, AccountDetail.collateral_id == guarantee_ids_unpledged.c.col_id
            ).cte("account_details_ids_unpledged")
    
            combined_ids_union_all = db.session.query(
                account_details_ids_unpledged.c.account_detail_id.label("account_detail_id"),
                account_details_ids_unpledged.c.quantity.label("quantity")
            ).union_all(
                db.session.query(
                    pledged_assets_ids.c.account_detail_id.label("account_detail_id"),
                    pledged_assets_ids.c.quantity.label("quantity")
                )
            ).cte("combined_ids_union_all")
    
            maximum_id = db.session.query(
                SecurityPrice.account_detail_id,
                func.max(SecurityPrice.id).label("max_id")
            ).join(combined_ids_union_all, SecurityPrice.account_detail_id == combined_ids_union_all.c.account_detail_id) \
                .group_by(SecurityPrice.account_detail_id).cte("maximum_id")
        
        
            sp = aliased(SecurityPrice)
            ad = aliased(AccountDetail)
            c = aliased(Collateral)
        
            query = (
                db.session.query(
                    c.id.label("ID_CARTERA"),
                    c.code.label("NUMERO_CARTERA"),
                    c.current_account.label("NUMERO_CUENTA"),
                    ad.isin.label("ISIN"),
                    ad.description.label("DESCRIPCION_ISIN"),
                    ad.number_of_titles.label("NUMERO_TITULOS"),
                    func.coalesce(sp.valuation, 0).label("VALORACION"),
                    combined_ids_union_all.c.quantity.label("NUMERO_TITULO_PIGNORADOS")
                )
                .select_from(c)
                .outerjoin(ad, ad.collateral_id == c.id)
                .outerjoin(sp, sp.account_detail_id == ad.id)
                .outerjoin(combined_ids_union_all, combined_ids_union_all.c.account_detail_id == ad.id)
                .filter(sp.id.in_(db.session.query(maximum_id.c.max_id).subquery()))
            )
    
            sql_statement = query.statement
        
            detalles_colateral: pd.DataFrame = pd.read_sql(sql_statement, db.session.connection())
    
            columnas_existentes = [col for col in columnas_a_quitar if col in detalles_colateral.columns]
            detalles_colateral = detalles_colateral.drop(columns=columnas_existentes)
            current_app.logger.info("Detalles del colateral obtenidos exitosamente para el contrato ID: %d", id_contrato)
            return detalles_colateral
    except Exception as e:
        current_app.logger.error("Error al obtener detalles del colateral para el contrato ID %d: %s", id_contrato, e)
        return None
    
def obtener_detalles_colateral_100pignorado(df_pignorados):

    with current_app.app_context():
        columns = ['ID_CARTERA', 'NUMERO_CARTERA', 'NUMERO_CUENTA', 'ISIN', 'DESCRIPCION_ISIN', 'NUMERO_TITULOS', 
                        'VALORACION', 'NUMERO_TITULO_PIGNORADOS', 'PRECIO', 'VALOR_PIGNORADO']
        if df_pignorados is None or df_pignorados.empty:
            return pd.DataFrame(columns=columns)
        
        ids_carteras = df_pignorados['ID_CARTERA'].unique().tolist()
        query = (
            db.session.query(
                AccountDetail.collateral_id.label("ID_CARTERA"),
                AccountDetail.isin.label("ISIN"),
                AccountDetail.description.label("DESCRIPCION_ISIN"),
                AccountDetail.number_of_titles.label("NUMERO_TITULOS")
            )
            .filter(AccountDetail.collateral_id.in_(ids_carteras))
        )

        sql_statement = query.statement
        df_detalles: pd.DataFrame = pd.read_sql(sql_statement, db.session.connection())

        df_merged = pd.merge(df_pignorados, df_detalles, on='ID_CARTERA', how='left')
        df_merged['NUMERO_TITULO_PIGNORADOS'] = df_merged['NUMERO_TITULOS']
        df_merged['VALORACION'] = df_merged['NUMERO_TITULOS']

        for col in ['VALOR_PIGNORADO', 'PRECIO']:
            df_merged[col] = None
        df_merged = df_merged[columns]
        return df_merged
  

def obtener_colateral_detallado(collateral_code: str): 
    try:
        with current_app.app_context():
            current_app.logger.info("Obteniendo detalles del colateral para el código: %s", collateral_code)

            collateral_code = str(collateral_code)
            maximum_id_cte = (
                db.session.query(
                    SecurityPrice.account_detail_id,
                    func.max(SecurityPrice.id).label("max_id")
                )
                .filter(
                    SecurityPrice.account_detail_id.in_(
                        db.session.query(AccountDetail.id).filter(
                            AccountDetail.collateral_id.in_(
                                db.session.query(Collateral.id).filter(Collateral.code == collateral_code)
                            )
                        )
                    )
                )
                .group_by(SecurityPrice.account_detail_id)
                .cte("maximum_id")
            )

            # VIEJO: solo se usaba esta primera
            pledged_titles_no_por_cte = (
                db.session.query(
                    PledgedAssets.account_detail_id,
                    func.sum(func.coalesce(PledgedAssets.quantity, 0)).label("tit_pledged")
                )
                .join(Guarantee, Guarantee.id == PledgedAssets.guarantee_id, isouter=True)
                .filter(
                    Guarantee.collateral_id.in_(
                        db.session.query(Collateral.id).filter(Collateral.code == collateral_code)
                    )
                )
                .group_by(PledgedAssets.account_detail_id)
                .cte("pledged_titles_no_por")
            )

            pledged_titles_por_cte = (
                db.session.query(
                    AccountDetail.id.label('account_detail_id'),
                    func.sum(func.coalesce(Guarantee.percentage_applied * AccountDetail.number_of_titles, 0)).label('tit_pledged')
                )
                .select_from(Guarantee)
                .outerjoin(AccountDetail, Guarantee.collateral_id == AccountDetail.collateral_id)
                .filter(
                    and_(
                        Guarantee.collateral_id.in_(
                            db.session.query(Collateral.id).filter(Collateral.code == collateral_code)
                        ),
                        Guarantee.percentage_applied.isnot(None)
                    )
                )
                .group_by(AccountDetail.id)
                .cte("pledged_titles_por")
            )

            pledged_titles_cte = (
                db.session.query(
                    column('account_detail_id'),
                    func.sum(column('tit_pledged')).label('tit_pledged')
                )
                .select_from(
                    pledged_titles_no_por_cte.select().union_all(pledged_titles_por_cte.select()).subquery()
                )
                .group_by(column('account_detail_id'))
                .cte('pledged_titles')
            )

            sp = aliased(SecurityPrice)
            ad = aliased(AccountDetail)
            c = aliased(Collateral)
            pt = aliased(pledged_titles_cte) 

            query = (
                db.session.query(
                    c.code.label("NUMERO_CARTERA"),
                    c.current_account.label("NUMERO_CUENTA"),
                    ad.isin.label("ISIN"),
                    ad.description.label("DESCRIPCION_ISIN"),
                    ad.number_of_titles.label("NUMERO_TITULOS"),
                    func.coalesce(sp.valuation, 0).label("VALORACION"),   
                    sp.date.label("FECHA_PRECIO"),
                    pt.c.tit_pledged.label("NUMERO_TITULO_PIGNORADOS"),
                    (ad.number_of_titles - func.coalesce(pt.c.tit_pledged, 0)).label("NUMERO_TITULOS_DISPONIBLES")
                )
                .join(sp, sp.account_detail_id == ad.id)
                .outerjoin(c, ad.collateral_id == c.id)
                .outerjoin(pt, pt.c.account_detail_id == ad.id)
                .filter(sp.id.in_(db.session.query(maximum_id_cte.c.max_id)))
            )
    
            # Ejecutar la consulta y obtener DataFrame
            df_detalles = pd.read_sql(query.statement, db.session.connection())  
            df_detalles = df_detalles.drop_duplicates()
            columnas_existentes = [col for col in columnas_a_quitar if col in df_detalles.columns]
            df_detalles = df_detalles.drop(columns=columnas_existentes) 
            
            current_app.logger.info("Detalles del colateral obtenidos exitosamente para el código: %s", collateral_code)
            return df_detalles

    except Exception as e: 
        current_app.logger.error("Error al obtener detalles del colateral para el código %s: %s", collateral_code, e)
        return None

#Obtener documentos contrato
def obtener_documentos_contrato(id_contrato):
    try:
        with current_app.app_context():
            current_app.logger.info("Obteniendo documentos para el contrato ID: %d", id_contrato)
            query = db.session.query(AttachmentInfo.name.label("DESCRIPCION"), \
                                    ).where(AttachmentInfo.contract_id == id_contrato) \
                                    .statement
            documentos: pd.DataFrame = pd.read_sql(query,db.session.connection())
            columnas_existentes = [col for col in columnas_a_quitar if col in documentos.columns]
            documentos = documentos.drop(columns=columnas_existentes)
            current_app.logger.info("Documentos obtenidos exitosamente. Total: %d", len(documentos))
            return documentos
    except Exception as e:
        current_app.logger.error("Error al obtener documentos del contrato ID %d: %s", id_contrato, e)
        return None
    
    
# Obtener avisos
def obtener_avisos(id_contrato):
    try:
        with current_app.app_context():
            current_app.logger.info("Obteniendo avisos para el contrato ID: %d", id_contrato)
            query = db.session.query(Notice.name.label("NOMBRE"),
                                    Notice.description.label("DESCRIPCION"),
                                    Notice.date.label("FECHA"),
                                    ).where(Notice.contract_id == id_contrato) \
                                    .statement
            alertas: pd.DataFrame = pd.read_sql(query,db.session.connection())
            current_app.logger.info("Avisos obtenidos exitosamente. Total: %d", len(alertas)) 
            columnas_existentes = [col for col in columnas_a_quitar if col in alertas.columns]
            alertas = alertas.drop(columns=columnas_existentes) 
            return alertas
    except Exception as e:
        current_app.logger.error("Error al obtener avisos para el contrato ID %d: %s", id_contrato, e)
        return None
     
     
    
def obtener_detalles_contrato_cliente(id_cliente):
    try:
        with current_app.app_context():
            current_app.logger.info("Obteniendo detalles del contrato para el cliente ID: %d", id_cliente)
            query = db.session.query(ClientContract.intervention_type.label("TIPO_INTERVINIENTE"),
                                    Contract.contract_number.label("NUMERO_CONTRATO"),
                                    Contract.guarantee_type_id.label("TIPO_DE_GARANTIA"),
                                    Contract.operation_currency.label("DIVISA"),
                                    Contract.amount_granted_currency.label("CANTIDAD_CONCEDIDA_DIVISA"),
                                    ).join(Contract)\
                                    .where(ClientContract.contract_id == id_cliente) \
                                    .statement
            detalles_cliente: pd.DataFrame = pd.read_sql(query,db.session.connection())
            columnas_existentes = [col for col in columnas_a_quitar if col in detalles_cliente.columns]
            detalles_cliente = detalles_cliente.drop(columns=columnas_existentes)
            current_app.logger.info("Detalles del contrato obtenidos exitosamente para el cliente ID: %d", id_cliente)
            return detalles_cliente 
    except Exception as e:
        current_app.logger.error("Error al obtener detalles del contrato para el cliente ID %d: %s", id_cliente, e)
        return None      
    
