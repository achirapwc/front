from dash import html, dcc, dash_table, Input, Output, State
import dash_bootstrap_components as dbc
from urllib.parse import parse_qs, urlencode, urlparse, urlunparse
import dash
import os
import re
import time
import pandas as pd
import math
from flask import Flask
from src.components.Navbar.navbar import navbar_componente
from src.components.ui import empty_state, field, field_grid, page_header, sheet, table_props, tabs
from src.components.Button.button import get_button
from src.components.Breadcrum.breadcrum import get_breadcrum
from src.models.repository.collateral_repository import CollateralRepository
from src.models.repository.client_collateral_repository import (
    ClientCollateralRepository,
)
from src.models.repository.client_contract_repository import ClientContractRepository
from src.models.repository.client_repository import ClientRepository
from src.models.repository.contract_repository import ContractRepository
from src.models._model_contract import obtener_colateral_detallado
from src.models.account_detail import AccountDetail
from src.models.security_price import SecurityPrice
from src.models.guarantee import Guarantee
from src.utils.utils import validate_login_status
from src.utils.utils import get_url_params
from src.extensions import db
from flask import current_app
from flask import current_app
from src.models.collateral import Collateral
from src.utils.get_dropdowns_data import get_asset_type_data,get_collateral_type_data

from src.utils.permissions import can_edit

def formatear_numero_simple(valor, decimales=4):
    """
    Formatea un número con separadores europeos.
    Redondea SOLO para la visualización (no modifica el dato de origen).
    """
    if valor is None:
        return "N/A"
    try:
        v = float(valor)
        if math.isnan(v) or math.isinf(v):
            return "N/A"
        s = f"{v:,.{decimales}f}"  
        return s.replace(",", "X").replace(".", ",").replace("X", ".")
    except Exception:
        return "N/A"


def nan_a_cero(x):
    return 0 if pd.isna(x) else x


def safe_value(value):
    if value is None:
        return "N/A"
    elif isinstance(value, (str, int, float)):
        return value if value else "N/A"
    else:
        try:
            return str(value) if value else "N/A"
        except:
            return "N/A"


def obtener_colateral(collateral_code):
    current_app.logger.info("Buscando colateral con el código: %s", collateral_code)
    try:
        with current_app.app_context():
            session = db.session
            repository = CollateralRepository(session)

            # Obtener el colateral con su tipo de valuación
            valuation_result = repository.find_collateral_valuation_type(
                collateral_code
            ) 

            # Obtener el colateral con su tipo de colateral
            collateral_result = repository.find_collateral_by_code(str(collateral_code))

            if collateral_result is None:
                current_app.logger.warning(
                    "No se encontró el colateral con código: %s", collateral_code
                )
                return None

            colateral, tipo_colateral = collateral_result

            # Extraer el tipo de valuación si está disponible
            tipo_valuacion = None
            if valuation_result:
                _, tipo_valuacion, tipo_vivienda = valuation_result

            current_app.logger.info("Colateral encontrado: %s", colateral.code)
            return colateral, tipo_colateral, tipo_valuacion, tipo_vivienda
    except Exception as e:
        current_app.logger.exception("Error al buscar colateral: %s", str(e))
        return None


def obtener_colateral_contrato(colateral_id): 
    current_app.logger.info("Obteniendo contratos para el colateral con ID: %s", colateral_id)
    try:
        with current_app.app_context():
            session = db.session
            repository_collateral = CollateralRepository(session)

            contract_by_collateral = (
                repository_collateral.find_contract_by_collateral_code(colateral_id)
            ) 

            # Crear una lista de diccionarios con la información de los contratos
            contracts_data = []

            for (
                contract,
                intervention_type,
                risky_product,
                guarantee_type,
            ) in contract_by_collateral:
                contract_dict = {
                    "NUMERO_CONTRATO": contract.contract_number,
                    "DIVISA": contract.operation_currency,
                    "TIPO_INTERVINIENTE": getattr(intervention_type, "name", "--"),
                    "amount_granted_currency": contract.amount_granted_currency,
                    "PRODUCTO": getattr(risky_product, "name", "--"),
                    "TIPO_GARANTIA": getattr(guarantee_type, "name", "--"),
                    "id": contract.id,
                }
                contracts_data.append(contract_dict)
            df = pd.DataFrame(contracts_data)
            current_app.logger.info("Datos de contratos obtenidos y formateados correctamente.")

            return df

    except Exception as e: 
        current_app.logger.exception("Error al obtener contratos para el colateral: %s", str(e))
        return pd.DataFrame()  # Devuelve un DataFrame vacío en caso de error


def obtener_colateral_cliente(colateral_id):
    with current_app.app_context():
        session = db.session
        repository = ClientCollateralRepository(session)
        client_collaterals = repository.find_info_by_collateral_id(colateral_id) 
        clientes_info = [] 
        for cc, cliente, document_type, intervention in client_collaterals:
            clientes_info.append(
                {
                    "ID_INTERVINIENTE": cliente.code,
                    "NOMBRE": cliente.client_name,
                    "APELLIDO_1": cliente.first_surname
                    if cliente.first_surname is not None
                    else " ",
                    "TIPO_INTERVINIENTE": intervention.name,
                    "TIPO_DOCUMENTO": document_type.name,
                    "NUMERO_DOCUMENTO": cliente.document_number,
                    "PAIS_RESIDENCIA": cliente.country_of_residence,
                    "SECTOR_CONTABLE": cliente.accounting_sector
                    if cliente.accounting_sector is not None
                    else "--",
                    "SECTOR_ACTIVIDAD": cliente.activity_sector
                    if cliente.activity_sector is not None
                    else "--",
                    "ID_INTERNO": cliente.id,
                }
            )
        df_clientes = pd.DataFrame(clientes_info)
        return df_clientes


TARGET_VIEW = "/gestion/view-colateral"
dash.register_page(__name__, path=TARGET_VIEW)

divisa = "EUR"
fecha_valoracion = "2023-09-01"
columnas_a_quitar = ["ID_USER_ALTA", "ID_USER_MOD", "FCH_ALTA", "FCH_MOD"]


edit_colateral_modal = dbc.Modal(
    [
        dbc.ModalHeader(html.H3("Editar colateral")),
        dbc.ModalBody(
            [
                # Sección de IDENTIFICACIÓN
                html.Div(
                    [
                        html.H4("Identificación", className="mt-3"),
                        dbc.Row(
                            [
                                dbc.Col(
                                    [
                                        dbc.Label("Identificador del colateral *"),
                                        dbc.Input(
                                            type="text",
                                            id="view-identificador-colateral",
                                            required=True,
                                        ),
                                    ],
                                    width=6,
                                ),
                                dbc.Col(
                                    [
                                        dbc.Label("Tipo de colateral *"),
                                        dcc.Dropdown(
                                            id="view-tipo-colateral",
                                            options=[],
                                            placeholder="Selecciona el tipo de colateral",
                                        ),
                                    ],
                                    width=6,
                                ),
                            ]
                        ),
                    ],
                    className="mb-4",
                ),
                html.Br(),
                # Sección de INMOBILIARIO
                html.Div(
                    [
                        html.H4("Inmobiliario", className="mt-3"),
                        dbc.Row(
                            [
                                dbc.Col(
                                    [
                                        dbc.Label("Tipo de bien"),
                                        dcc.Dropdown(
                                            id="view-tipo-bien",
                                            options=[],
                                            placeholder="Selecciona el tipo de bien",
                                        ),
                                    ],
                                    width=6,
                                ),
                                dbc.Col(
                                    [
                                        dbc.Label("Tipo de garantía"),
                                        dcc.Dropdown(
                                            id="view-tipo-garantia-col",
                                            options=[
                                                {"label": "Inmbueble", "value": 1},
                                                {
                                                    "label": "Pignoración de derechos de cobro",
                                                    "value": 2,
                                                },
                                            ],
                                            placeholder="Selecciona el tipo de garantía",
                                        ),
                                    ],
                                    width=6,
                                ),
                            ]
                        ),
                        html.Br(),
                        dbc.Row(
                            [
                                dbc.Col(
                                    [
                                        dbc.Label("Referencia catastral"),
                                        dbc.Input(
                                            type="text",
                                            id="view-ref-catastral",
                                            required=True,
                                        ),
                                    ],
                                    width=6,
                                ),
                                dbc.Col(
                                    [
                                        dbc.Label("Registro"),
                                        dbc.Input(
                                            type="text",
                                            id="view-registro",
                                            required=True,
                                        ),
                                    ],
                                    width=6,
                                ),
                            ]
                        ),
                        html.Br(),
                        dbc.Row(
                            [
                                dbc.Col(
                                    [
                                        dbc.Label("Finca"),
                                        dbc.Input(
                                            type="text", id="view-finca", required=True
                                        ),
                                    ],
                                    width=6,
                                ),
                                dbc.Col(
                                    [
                                        dbc.Label("Tomo"),
                                        dbc.Input(
                                            type="text", id="view-tomo", required=True
                                        ),
                                    ],
                                    width=6,
                                ),
                            ]
                        ),
                        html.Br(),
                        dbc.Row(
                            [
                                dbc.Col(
                                    [
                                        dbc.Label("Libro"),
                                        dbc.Input(
                                            type="text", id="view-libro", required=True
                                        ),
                                    ],
                                    width=6,
                                ),
                                dbc.Col(
                                    [
                                        dbc.Label("Folio"),
                                        dbc.Input(
                                            type="text", id="view-folio", required=True
                                        ),
                                    ],
                                    width=6,
                                ),
                            ]
                        ),
                        html.Br(),
                        dbc.Row(
                            [
                                dbc.Col(
                                    [
                                        dbc.Label("Idufir"),
                                        dbc.Input(
                                            type="text", id="view-idufir", required=True
                                        ),
                                    ],
                                    width=6,
                                ),
                                dbc.Col(
                                    [
                                        dbc.Label("Latitud"),
                                        dbc.Input(
                                            type="text",
                                            id="view-latitud",
                                            required=True,
                                        ),
                                    ],
                                    width=6,
                                ),
                            ]
                        ),
                        html.Br(),
                        dbc.Row(
                            [
                                dbc.Col(
                                    [
                                        dbc.Label("Longitud"),
                                        dbc.Input(
                                            type="text",
                                            id="view-longitud",
                                            required=True,
                                        ),
                                    ],
                                    width=6,
                                ),
                                dbc.Col(
                                    [
                                        dbc.Label("Tipo y nombre de vía"),
                                        dbc.Input(
                                            type="text", id="view-via", required=True
                                        ),
                                    ],
                                    width=6,
                                ),
                            ]
                        ),
                        html.Br(),
                        dbc.Row(
                            [
                                dbc.Col(
                                    [
                                        dbc.Label("Número"),
                                        dbc.Input(
                                            type="number",
                                            id="view-numero-via",
                                            step="1",
                                        ),
                                    ],
                                    width=6,
                                ),
                                dbc.Col(
                                    [
                                        dbc.Label("Planta"),
                                        dbc.Input(
                                            type="text",
                                            id="view-planta-via",
                                            required=True,
                                        ),
                                    ],
                                    width=6,
                                ),
                            ]
                        ),
                        html.Br(),
                        dbc.Row(
                            [
                                dbc.Col(
                                    [
                                        dbc.Label("Puerta"),
                                        dbc.Input(
                                            type="text",
                                            id="view-puerta-via",
                                            required=True,
                                        ),
                                    ],
                                    width=6,
                                ),
                                dbc.Col(
                                    [
                                        dbc.Label("Código postal"),
                                        dbc.Input(
                                            type="text", id="view-ccpp", required=True
                                        ),
                                    ],
                                    width=6,
                                ),
                            ]
                        ),
                        html.Br(),
                        dbc.Row(
                            [
                                dbc.Col(
                                    [
                                        dbc.Label("Localidad"),
                                        dbc.Input(
                                            type="text",
                                            id="view-localidad",
                                            required=True,
                                        ),
                                    ],
                                    width=6,
                                ),
                                dbc.Col(
                                    [
                                        dbc.Label("Provincia"),
                                        dbc.Input(
                                            type="text",
                                            id="view-provincia",
                                            required=True,
                                        ),
                                    ],
                                    width=6,
                                ),
                            ]
                        ),
                        html.Br(),
                        dbc.Row(
                            [
                                dbc.Col(
                                    [
                                        dbc.Label("País"),
                                        dbc.Input(
                                            type="text", id="view-pais", required=True
                                        ),
                                    ],
                                    width=6,
                                ),
                            ]
                        ),
                    ],
                    className="mb-4",
                ),
                html.Br(),
                # Sección de FINANCIERO
                html.Div(
                    [
                        html.H4("Financiero", className="mt-3"),
                    ],
                    className="mb-4",
                ),
                html.Br(),
                # Sección de VALORACIÓN
                html.Div(
                    [
                        html.H4("Valoración", className="mt-3"),
                        dbc.Row(
                            [
                                dbc.Col(
                                    [
                                        dbc.Label("Tipo de tasación / valoración"),
                                        dcc.Dropdown(
                                            id="view-tipo-valoracion",
                                            options=[
                                                {"label": "ECO", "value": 1},
                                                {"label": "AMV", "value": 2},
                                                {"label": "Desktop", "value": 3},
                                                {"label": "Drive by", "value": 4},
                                                {"label": "Otro", "value": 5},
                                                {
                                                    "label": "Coste amortizado",
                                                    "value": 6,
                                                },
                                                {
                                                    "label": "Valor de mercado",
                                                    "value": 7,
                                                },
                                                {
                                                    "label": "Valor de mercado equivalente",
                                                    "value": 8,
                                                },
                                                {
                                                    "label": "Valor de modelo",
                                                    "value": 9,
                                                },
                                            ],
                                            placeholder="Selecciona el tipo de tasación o valoración",
                                        ),
                                    ],
                                    width=6,
                                ),
                                dbc.Col(
                                    [
                                        dbc.Label("Valor de tasación / valoración *"),
                                        dbc.Input(
                                            type="number",
                                            id="view-valor-tasacion",
                                            required=True,
                                        ),
                                    ],
                                    width=6,
                                ),
                            ]
                        ),
                        html.Br(),
                        dbc.Row(
                            [
                                dbc.Col(
                                    [
                                        dbc.Label("Fecha de tasación / valoración"),
                                        dbc.Input(type="date", id="view-fch-tasacion"),
                                    ],
                                    width=6,
                                ),
                            ]
                        ),
                    ],
                    className="mb-4",
                ),
                html.Br(),
            ]
        ),
        dbc.ModalFooter(
            [
                dbc.Button(
                    "Guardar",
                    id="view-btn-guardar-colateral",
                    color="secondary",
                    className="mr-2",
                ),
                dbc.Button(
                    "Cerrar", id="view-btn-cerrar-modal-colateral", color="secondary"
                ),
            ]
        ),
    ],
    id="modal-view-colateral",
    size="xl",
)


error_colateral_modal = dbc.Modal(
    dbc.ModalBody(
        "Error en la creación: faltan campos obligatorios",
        id="popup-fail-new-colateral",
    ),
    id="modal-fail-view-colateral",
    is_open=False,
)


def layout(**kwargs):


    # raw = str(kwargs["n_colateral"][0]).strip()

    # if not re.fullmatch(r"[A-Za-z0-9_-]{1,50}", raw):
    #     return dbc.Alert("Parámetro n_colateral inválido.", color="warning", className="m-3")
    # # 2) existencia real
    # with current_app.app_context():
    #     exists_collateral = (
    #         db.session.query(Collateral.id)
    #         .filter(Collateral.code == raw)
    #         .scalar()
    #     )

    # if not exists_collateral:
    #     # Opción A: no reflejar el input (más “purista”)
    #     return dbc.Alert("Colateral no encontrado.", color="warning", className="m-3")
    

    
    # current_app.logger.info(
    #     "Colateral encontrado, procesando detalles de '%s'.", kwargs["n_colateral"][0]
    # )
    # text_contrato = f"Colateral {kwargs['n_colateral'][0]}"

    # breadcrum_names = ["home", "Colaterales", kwargs["n_colateral"][0]]
    # breadcrum_urls = ["/inicio", "/gestion/colaterales", None]

    # content_info_lateral = 

    navbar = navbar_componente(url="/gestion/colaterales")
    content = html.Div(children = None,id="info-colateral", className="content")
    layout = html.Div(
        children=[navbar, content, html.Div(id="contenedor-modal-elim-colateral")]
    )
    return layout


@dash.callback(
    Output("info-colateral", "children"),
    Input("url", "pathname"),
    State("url", "search"),
    State("login-status", "data"),
)
def update_colateral_info(pathname, params, login_status):
    current_app.logger.info("Actualizando información del colateral a través de callback.")
    if not validate_login_status(login_status):
        current_app.logger.warning("Estado de inicio de sesión invalido. Prevent update.")
        return dash.no_update
    elif pathname != "/gestion/view-colateral" or params == "" or params is None:
        current_app.logger.info("Pathname o parámetros no válidos. Prevent update.")
        return dash.no_update

    params = get_url_params(params)
    if "n_colateral" not in params:
        current_app.logger.info("No se encontró el parámetro 'n_colateral'. Prevent update.")
        return dash.no_update
    
    raw = str(params["n_colateral"][0]).strip()
    # 1) allowlist estricta (ajusta si vuestro CODE admite otros chars)
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,50}", raw):
        return dbc.Alert("Parámetro n_colateral inválido.", color="warning", className="m-3")
    # 2) existencia real
    with current_app.app_context():
        exists_collateral = (
            db.session.query(Collateral.id)
            .filter(Collateral.code == raw)
            .scalar()
        )

    if not exists_collateral:
        # Opción A: no reflejar el input (más “purista”)
        return dbc.Alert("Colateral no encontrado.", color="warning", className="m-3")
    

    
    current_app.logger.info(
        "Colateral encontrado, procesando detalles de '%s'.", params["n_colateral"][0]
    )
    text_contrato = f"Colateral {params['n_colateral'][0]}"

    breadcrum_names = ["home", "Colaterales", params["n_colateral"][0]]
    breadcrum_urls = ["/inicio", "/gestion/colaterales", None]

    return [
        page_header(
            text_contrato,
            title_id="numero-colateral-seleccionado",
            breadcrumb=get_breadcrum(
                names_component=breadcrum_names,
                pathnames=breadcrum_urls,
                id_name="breadcrum-colateral",
            ),
            actions=[
                get_button(text="Volver a colaterales", id="btn-volver-colaterales", type="back"),
                html.Div(id="botones-view-colaterales", className="page-header__actions"),
            ],
        ),
        tabs(
            "colateral-tabs",
            "datos-colateral",
            [
                ("Datos del colateral", "datos-colateral"),
                ("Contratos", "contratos-colateral"),
                ("Clientes", "clientes-colateral"),
            ],
        ),
        html.Div(id="colaterales-content"),
        edit_colateral_modal,
        error_colateral_modal,
        dcc.Location(id="url-view-collateral"),
    ]


def datos_colateral_layout(
    datos_colateral, colateral_detallado, tipo_colateral, tipo_valuation, tipo_vivienda
): 

    if datos_colateral is None:
        return html.P("No hay datos de colateral para mostrar.")
    colateral = datos_colateral

    if colateral_detallado is not None and not colateral_detallado.empty:
        colateral_detallado = (
            colateral_detallado.drop_duplicates()
        )   
        valor_total_colateral = colateral_detallado["VALORACION"].fillna(0).sum() 
    else:
        valor_total_colateral = 0
    valor_total_garantias_str = (
        f"{valor_total_colateral:,.2f}".replace(",", "X")
        .replace(".", ",")
        .replace("X", ".")
    ) 

    identificacion = [
        field("Identificador del colateral", colateral.code),
        field("Tipo de colateral", tipo_colateral.name),
    ]
    if colateral.type_id == 6:
        identificacion.append(field("Comentario", colateral.comment))
    elif colateral.type_id == 7:
        identificacion.append(field("Haircut (%)", colateral.haircut * 100 if colateral.haircut is not None else None))
        identificacion.append(field("Comentario", colateral.comment))

    secciones = [("Identificación", identificacion)]
    posiciones = None

    if colateral.type_id == 1:
        secciones.append(("Inmobiliario", [
            field("Tipo de bien", tipo_vivienda.name if tipo_vivienda is not None else None),
            field("Tipo de garantía", tipo_colateral.name if tipo_colateral is not None else None),
            field("Referencia catastral", colateral.cadastral_reference if colateral.registration is not None else None),
            field("Registro", colateral.registration),
            field("Finca", colateral.finca),
            field("Tomo", colateral.tome),
            field("Libro", colateral.book),
            field("Folio", colateral.foil),
            field("Idufir", colateral.idufir),
            field("Latitud", colateral.latitude),
            field("Longitud", colateral.length),
            field("Tipo y nombre de vía", colateral.address),
            field("Número", colateral.number),
            field("Planta", colateral.floor),
            field("Puerta", colateral.door),
            field("Código postal", colateral.postal_code),
            field("Localidad", colateral.locality),
            field("Provincia", colateral.province),
            field("País", colateral.country),
        ]))
    elif colateral.type_id == 4 or colateral.type_id == 5:
        secciones.append(("Financiero", [
            field("Fecha de vencimiento de la promesa", colateral.expiry_date_of_the_pledge),
        ]))
    elif colateral.type_id != 6 and colateral.type_id != 7:
        secciones.append(("Financiero", [
            field("Número de cuenta", safe_value(colateral.current_account)),
            field("Valor total del colateral", f"{valor_total_garantias_str} €"),
        ]))
        posiciones = html.Div(
            dash_table.DataTable(
                columns=[
                    {"name": "ISIN", "id": "isin"},
                    {"name": "Descripción", "id": "descripcion"},
                    {"name": "Nº de títulos", "id": "num_titulos"},
                    {"name": "Nº de títulos pignorados", "id": "num_titulos_pignorados"},
                    {"name": "Nº de títulos disponibles", "id": "num_titulos_disponibles"},
                    {"name": "Valoración", "id": "valoracion"},
                ],
                data=[
                    {
                        "isin": row["ISIN"],
                        "descripcion": row["DESCRIPCION_ISIN"],
                        "num_titulos": formatear_numero_simple(row["NUMERO_TITULOS"], 4),
                        "num_titulos_pignorados": formatear_numero_simple(nan_a_cero(row["NUMERO_TITULO_PIGNORADOS"]), 4),
                        "num_titulos_disponibles": formatear_numero_simple(nan_a_cero(row["NUMERO_TITULOS_DISPONIBLES"]), 4),
                        "valoracion": f"{formatear_numero_simple(row['VALORACION'], 2)} €",
                    }
                    for index, row in colateral_detallado.iterrows()
                ]
                if colateral_detallado is not None
                and not colateral_detallado.empty
                else [],
                **table_props(
                    numeric_columns=["num_titulos", "num_titulos_pignorados", "num_titulos_disponibles", "valoracion"]
                ),
            ),
            className="table-card mb-3",
        )

    secciones.append(("Valoración", [
        field("Tipo de tasación / valoración", safe_value(tipo_valuation.name if tipo_valuation else None)),
        field("Valor de tasación / valoración", formatear_numero_simple(colateral.appraisal_value, 2)),
        field("Fecha de tasación / valoración", safe_value(colateral.appraisal_date)),
    ]))

    return html.Div([posiciones, sheet(secciones)])


def datos_colateral_contrato_layout(detalles_contratos): 

    if detalles_contratos is None or detalles_contratos.empty:
        return empty_state("No hay contratos para mostrar.", icon="fas fa-file-contract")

    priority_map = {"Titular": 0, "Cotitular": 1}
    detalles_contratos["priority"] = (
        detalles_contratos["TIPO_INTERVINIENTE"].map(priority_map).fillna(2)
    )
    detalles_contratos_sorted = detalles_contratos.sort_values(
        ["NUMERO_CONTRATO", "priority"]
    )
    registros_a_mostrar = detalles_contratos_sorted.drop_duplicates(
        subset=["NUMERO_CONTRATO"], keep="first"
    ).drop(columns=["priority"]) 

    contratos_acordeon = []

    for index, contrato in registros_a_mostrar.iterrows():
        botones_acciones = html.Div(
            [
                dcc.Link(
                    get_button(
                        text="Ir al detalle",
                        id={"type": "detalle-btn-colateral-contrato", "index": index},
                        type="see-more",
                        icon="see-more",
                    ),
                    href=f"/gestion/contratos/view-contract?id_contrato={contrato['id']}",
                )
            ],
            className="row-actions",
        )

        if contrato["TIPO_INTERVINIENTE"] == "--":
            titulo = titulo = f"{contrato['PRODUCTO']} - {contrato['NUMERO_CONTRATO']}"
        else:
            titulo = f"{contrato['TIPO_INTERVINIENTE']} - {contrato['PRODUCTO']} - {contrato['NUMERO_CONTRATO']}"

        importe_concedido = contrato["amount_granted_currency"]
        if importe_concedido is None or (
            isinstance(importe_concedido, float) and math.isnan(importe_concedido)
        ):
            importe_concedido = "N/A"
        else:
            importe_concedido = formatear_numero_simple(importe_concedido)

        contratos_acordeon.append(
            dbc.AccordionItem(
                title=html.Div(titulo),
                children=html.Div(
                    [
                        field_grid([
                            field("Número de contrato", contrato['NUMERO_CONTRATO']),
                            field("Tipo de garantía", contrato['TIPO_GARANTIA']),
                            field("Divisa de la operación", contrato['DIVISA']),
                            field("Importe concedido en divisa", importe_concedido),
                        ]),
                        botones_acciones,
                    ]
                ),
            )
        )

    return dbc.Accordion(contratos_acordeon, always_open=True, flush=True)


def datos_colateral_interviniente_layout(detalles_intervinientes): 
    if detalles_intervinientes is None or detalles_intervinientes.empty:
        return empty_state("No hay intervinientes para mostrar.", icon="fas fa-user-group")

    intervinientes_acordeon = []

    for index, interviniente in detalles_intervinientes.iterrows():
        botones_acciones = html.Div(
            [
                dcc.Link(
                    get_button(
                        text="Ir al detalle",
                        id={"type": "detalle-btn", "index": index},
                        type="see-more",
                        icon="see-more",
                    ),
                    href=f"/gestion/view-client?n_client={interviniente['ID_INTERNO']}",
                )
            ],
            className="row-actions",
        )

        intervinientes_acordeon.append(
            dbc.AccordionItem(
                title=html.Div(
                    f"{interviniente['TIPO_INTERVINIENTE']} - {interviniente['NOMBRE']} {interviniente['APELLIDO_1']}",
                ),
                children=html.Div(
                    [
                        field_grid([
                            field("Identificador del cliente", interviniente['ID_INTERVINIENTE']),
                            field("Tipo de documento", interviniente['TIPO_DOCUMENTO']),
                            field("Número del documento", interviniente['NUMERO_DOCUMENTO']),
                            field("País de residencia", interviniente['PAIS_RESIDENCIA']),
                            field("Sector contable", interviniente['SECTOR_CONTABLE']),
                            field("Sector de actividad", interviniente['SECTOR_ACTIVIDAD']),
                        ]),
                        botones_acciones,
                    ]
                ),
            )
        )

    return dbc.Accordion(intervinientes_acordeon, always_open=True, flush=True)


# Callback para cambiar el contenido al seleccionar pestañas
@dash.callback(
    Output("colaterales-content", "children"),
    Output("botones-view-colaterales", "children"),
    Input("colateral-tabs", "value"),
    State("url", "search"),
)
def mostrar_contenido_colaterales(tab_value, search):
    if (not search) or ("_colateral" not in search):
        return dash.no_update

    params = get_url_params(search)
    colateral_code = params["n_colateral"][0]
    resultado = obtener_colateral(colateral_code)
    if resultado is None:
        return html.P("No se encontró el colateral especificado."), []
    detalles_colateral, tipo_colateral, tipo_valuation, tipo_vivienda = resultado
    collateral_id = detalles_colateral.id

    if tab_value == "datos-colateral":
        colateral_detallado = obtener_colateral_detallado(colateral_code)

        botones = [
            dbc.Col(
                get_button(text="Eliminar", id="btn-delete-colateral", type="delete", disabled=True),
                width="auto",
            ),
            dbc.Col(
                get_button(text="Editar", id="btn-edit-colateral", type="edit", disabled=True),
                width="auto",
            ),
        ] 

        datos_colateral = datos_colateral_layout(
            detalles_colateral,
            colateral_detallado,
            tipo_colateral,
            tipo_valuation,
            tipo_vivienda,
        )

        return datos_colateral, botones

    elif tab_value == "contratos-colateral": 
        detalles_contrato = obtener_colateral_contrato(collateral_id) 
        botones = []
        return datos_colateral_contrato_layout(detalles_contrato), botones

    elif tab_value == "clientes-colateral": 
        detalles_cliente = obtener_colateral_cliente(collateral_id)
        botones = []
        return datos_colateral_interviniente_layout(detalles_cliente), botones

    return html.P("Seleccione una pestaña para ver detalles."), dash.no_update


@dash.callback(
    Output("url", "href", allow_duplicate=True),
    Input("btn-volver-colaterales", "n_clicks"),
    prevent_initial_call=True,
)
def volver_a_colaterales(n_clicks):
    if n_clicks:
        return "/gestion/colaterales"
    return dash.no_update


def get_modal_eliminar_colateral():
    return dbc.Modal(
        [
            dbc.ModalHeader(html.Strong("Eliminar colateral")),
            dbc.ModalBody(
                "¿Estás seguro que quieres eliminar este colateral? Al hacerlo, se eliminará también su relación con el cliente."
            ),
            dbc.ModalFooter(
                [
                    dbc.Button(
                        "No",
                        id="btn-cancelar-eliminar-colateral",
                        color="secondary",
                        className="me-2",
                    ),
                    dbc.Button(
                        "Sí",
                        id="btn-confirmar-eliminar-colateral",
                        color="secondary",
                    ),
                ]
            ),
        ],
        id="modal-delete-colateral",
        centered=True,
        is_open=True,
    )


# # Callback para mostrar el modela al hacer click en eliminar contrato
@dash.callback(
    Output("contenedor-modal-elim-colateral", "children", allow_duplicate=True),
    Input("btn-delete-colateral", "n_clicks"),
    prevent_initial_call=True,
)
def mostrar_modal_elim_colateral(n_clicks):
    if not can_edit():
        return dash.no_update
    if n_clicks:
        return get_modal_eliminar_colateral()
    return dash.no_update


@dash.callback(
    Output("contenedor-modal-elim-colateral", "children", allow_duplicate=True),
    Output("url", "href", allow_duplicate=True),
    Input("btn-cancelar-eliminar-colateral", "n_clicks"),
    Input("btn-confirmar-eliminar-colateral", "n_clicks"),
    State("url", "search"),
    prevent_initial_call=True,
)
def eliminar_o_cancelar_colateral(n_cancelar, n_confirmar, search):

    if n_cancelar:
        current_app.logger.info("Cancelación de eliminación de colateral activada.")
        return [], dash.no_update
    
    if n_confirmar and not can_edit():
        raise dash.exceptions.PreventUpdate
    
    if n_confirmar:
        current_app.logger.info("Confirmación de eliminación de colateral recibida")

        try:
            # Obtener el ID del cliente desde la URL de estado actual para eliminar
            params = get_url_params(search)
            colateral_id = int(params.get("n_colateral", [None])[0])

            with current_app.app_context():
                try:
                    session = db.session
                    repo = CollateralRepository(session)
                    colateral = repo.find_collateral_by_code_first(str(colateral_id))
                    if colateral: 
                        account_detail_ids = (
                            session.query(AccountDetail.id)
                            .filter(AccountDetail.collateral_id == colateral.id)
                            .all()
                        )
                        account_detail_ids = [
                            id[0] for id in account_detail_ids
                        ]   
                        # Eliminar registros de SecurityPrice asociados a estos AccountDetail
                        if account_detail_ids:
                            session.query(SecurityPrice).filter(
                                SecurityPrice.account_detail_id.in_(account_detail_ids)
                            ).delete(synchronize_session="fetch")

                        # Ahora eliminar los AccountDetail
                        session.query(AccountDetail).filter(
                            AccountDetail.collateral_id == colateral.id
                        ).delete(synchronize_session="fetch")
                        # Ahora los colateral_id de la tabla Guarantee
                        session.query(Guarantee).filter(
                            Guarantee.collateral_id == colateral.id
                        ).delete(synchronize_session="fetch")

                        repo.delete(colateral)
                        session.commit()

                        current_app.logger.info("Colateral eliminado exitosamente: %s", colateral_id)
                        return [], "/gestion/colaterales"
                    
                except Exception as e:
                    current_app.logger.exception("Error al eliminar el colateral: %s", str(e))
                    db.session.rollback()

        except Exception as e:
            current_app.logger.exception("Error al eliminar el colateral: %s", str(e))
            raise dash.exceptions.PreventUpdate

    raise dash.exceptions.PreventUpdate


@dash.callback(
    Output("view-tipo-colateral", "options"),
    Output("view-tipo-bien", "options"),
    Input("url-view-collateral", "search"),
)
def get_options(_):
    tipo_colateral_options = get_collateral_type_data(get_dropdown=True)
    tipo_bien_options = get_asset_type_data(get_dropdown=True)
    return tipo_colateral_options, tipo_bien_options


@dash.callback(
    Output("modal-view-colateral", "is_open"),
    Output("view-identificador-colateral", "value"),
    Output("view-tipo-colateral", "value"),
    Output("view-tipo-bien", "value"),
    Output("view-tipo-garantia-col", "value"),
    Output("view-ref-catastral", "value"),
    Output("view-registro", "value"),
    Output("view-finca", "value"),
    Output("view-tomo", "value"),
    Output("view-libro", "value"),
    Output("view-folio", "value"),
    Output("view-idufir", "value"),
    Output("view-latitud", "value"),
    Output("view-longitud", "value"),
    Output("view-via", "value"),
    Output("view-numero-via", "value"),
    Output("view-planta-via", "value"),
    Output("view-puerta-via", "value"),
    Output("view-ccpp", "value"),
    Output("view-localidad", "value"),
    Output("view-provincia", "value"),
    Output("view-pais", "value"),
    Output("view-tipo-valoracion", "value"),
    Output("view-valor-tasacion", "value"),
    Output("view-fch-tasacion", "value"),
    Input("btn-edit-colateral", "n_clicks"),
    State("modal-view-colateral", "is_open"),
    State("url", "search"),
    prevent_initial_call=True,
)
def open_edit_modal(n_clicks, is_open, search):

    if n_clicks and not can_edit():
        return dash.no_update, *([dash.no_update] * 24)

    ctx = dash.callback_context   
    triggered_id = ctx.triggered[0]["prop_id"].split(".")[0]

    if not triggered_id:
        return dash.no_update

    with current_app.app_context(): 
        if triggered_id == "btn-edit-colateral" and n_clicks:
            params = get_url_params(search)
            id_collateral = str(params["n_colateral"][0])
            collateral = (
                db.session.query(Collateral)
                .filter(Collateral.code == id_collateral)
                .one_or_none()
            )
            if collateral is None:
                return dash.no_update, *([dash.no_update] * 24)
            
            valor_iden_col = getattr(collateral, "code")
            valor_tipo_col = getattr(collateral, "type_id")
            valor_tipo_bien = getattr(collateral, "asset_type_id")
            valor_tipo_garantia_col = getattr(collateral, "guarantee_type_id")
            valor_ref_catas = getattr(collateral, "cadastral_reference")
            valor_regis = getattr(collateral, "registration")
            valor_finca = getattr(collateral, "finca")
            valor_tomo = getattr(collateral, "tome")
            valor_libro = getattr(collateral, "book")
            valor_folio = getattr(collateral, "foil")
            valor_idufir = getattr(collateral, "idufir")
            valor_latitud = getattr(collateral, "latitude")
            valor_longitud = getattr(collateral, "length")
            valor_via = getattr(collateral, "address")
            valor_numero_via = getattr(collateral, "number")
            valor_planta_via = getattr(collateral, "floor")
            valor_puerta_via = getattr(collateral, "door")
            valor_ccpp = getattr(collateral, "postal_code")
            valor_localidad = getattr(collateral, "locality")
            valor_provincia = getattr(collateral, "province")
            valor_pais = getattr(collateral, "country")
            valor_tipo_valoracion = getattr(collateral, "valuation_type_id")
            valor_valoracion = getattr(collateral, "appraisal_value")
            valor_fecha_tasacion = getattr(collateral, "appraisal_date")

            return (
                not is_open,
                valor_iden_col,
                valor_tipo_col,
                valor_tipo_bien,
                valor_tipo_garantia_col,
                valor_ref_catas,
                valor_regis,
                valor_finca,
                valor_tomo,
                valor_libro,
                valor_folio,
                valor_idufir,
                valor_latitud,
                valor_longitud,
                valor_via,
                valor_numero_via,
                valor_planta_via,
                valor_puerta_via,
                valor_ccpp,
                valor_localidad,
                valor_provincia,
                valor_pais,
                valor_tipo_valoracion,
                valor_valoracion,
                valor_fecha_tasacion,
            )
        num_fields = 24
    return is_open, *([dash.no_update] * num_fields)



# Callback para guardar el colateral
@dash.callback(
    Output('modal-fail-view-colateral', 'is_open', allow_duplicate=True),
    Output("modal-view-colateral", 'is_open', allow_duplicate=True),
    Output("url-view-collateral","href"),
    Input('view-btn-guardar-colateral', 'n_clicks'),
    State("url-view-collateral", "href"), 
    State("view-identificador-colateral", "value"),
    State("view-tipo-colateral", "value"),
    State("view-tipo-bien", "value"),
    State("view-tipo-garantia-col", "value"),
    State("view-ref-catastral", "value"),
    State("view-registro", "value"),
    State("view-finca", "value"),
    State("view-tomo", "value"),
    State("view-libro", "value"),
    State("view-folio", "value"),
    State("view-idufir", "value"),
    State("view-latitud", "value"),
    State("view-longitud", "value"),
    State("view-via", "value"),
    State("view-numero-via", "value"),
    State("view-planta-via", "value"),
    State("view-puerta-via", "value"),
    State("view-ccpp", "value"),
    State("view-localidad", "value"),
    State("view-provincia", "value"),
    State("view-pais", "value"),
    State("view-tipo-valoracion", "value"),
    State("view-valor-tasacion", "value"),
    State("view-fch-tasacion", "value"),
    prevent_initial_call=True
)
def guardar_colateral(n_clicks, current_href ,identificador_colateral, tipo_colateral, tipo_bien, tipo_garantia, ref_catastral, registro,
                      finca, tomo, libro, folio, idufir, latitud, longitud, via, numero_via, planta_via, puerta_via,
                      ccpp, localidad, provincia, pais, tipo_valoracion, valor_tasacion, fch_tasacion):
    if n_clicks and not can_edit():
        raise dash.exceptions.PreventUpdate
    
    if valor_tasacion is None:
            return True, True, current_href
    with current_app.app_context(): 
        try:
            collateral = (db.session.query(Collateral).filter(Collateral.code == identificador_colateral).first()) 
            setattr(collateral, "code", identificador_colateral)
            setattr(collateral, "type_id", tipo_colateral)
            setattr(collateral, "asset_type_id", tipo_bien)
            setattr(collateral, "guarantee_type_id", tipo_garantia)
            setattr(collateral, "cadastral_reference", ref_catastral)
            setattr(collateral, "registration", registro)
            setattr(collateral, "finca", finca)
            setattr(collateral, "tome", tomo)
            setattr(collateral, "book", libro)
            setattr(collateral, "foil", folio)
            setattr(collateral, "idufir", idufir)
            setattr(collateral, "latitude", latitud)
            setattr(collateral, "length", longitud)
            setattr(collateral, "address", via)
            setattr(collateral, "number", numero_via)
            setattr(collateral, "floor", planta_via)
            setattr(collateral, "door", puerta_via)
            setattr(collateral, "postal_code", ccpp)
            setattr(collateral, "locality", localidad)
            setattr(collateral, "province", provincia)
            setattr(collateral, "country", pais)
            setattr(collateral, "valuation_type_id", tipo_valoracion)
            setattr(collateral, "appraisal_value", valor_tasacion)
            setattr(collateral, "appraisal_date", fch_tasacion)

            db.session.commit()
        except Exception as e:
            db.session.rollback()
            current_app.logger.error("Error al guardar el colateral: %s", e)

    parsed_url = urlparse(current_href)
    query_params = parse_qs(parsed_url.query)
    query_params["_"] = int(time.time())  
    new_query = urlencode(query_params, doseq=True)
    forced_url = urlunparse(parsed_url._replace(query=new_query))


    return False, False, forced_url

