from dash import html, dash_table, dcc, callback, Input, Output, State
import dash_bootstrap_components as dbc
import pandas as pd
import os
from datetime import date, datetime
import re
import dash
from flask import Flask
from src.extensions import db
from src.components.Navbar.navbar import navbar_componente
from src.components.ui import format_date, format_number, page_header, table_props
from src.components.Input.input import get_input
from src.components.Breadcrum.breadcrum import get_breadcrum
from src.components.Button.button import get_button
from src.components.Paginator.paginator import get_paginator

from src.models.repository.client_repository import ClientRepository
from src.models.client_contract import ClientContract
from src.models.economic_group import EconomicGroup
from src.models.constants.currency import Currency
from src.models.constants.constant_utils import MEDIUM_PAGE_SIZE

from src.utils.utils import generate_url_params, modify_href  
from src.utils.get_dropdowns_data import get_tipo_documento_data, get_divisa_data, get_tipo_empresa_data, get_grupo_economico_data
from flask import current_app
from src.utils.permissions import can_edit
from sqlalchemy import text

def clean_numeric(value):
    if isinstance(value, str): 
        value = value.replace("€", "").replace(",", "").strip()
        if value == '':
            return None
        try:
            return float(value)
        except ValueError:
            return None
    return value

    
# Obtener detalles intervinientes
def obtener_intervinientes_paginados(offset = 0, page_size = MEDIUM_PAGE_SIZE, filter = None ):
    try:
        with current_app.app_context():
            session = db.session
            repository = ClientRepository(session)
            clients = repository.find_clients_paginated(page_size= page_size, offset= offset, filter= filter)
            resultado_formateado = [
                {
                    'ID_INTERVINIENTE': client.id,
                    'SOURCE_SYSTEM': client.source_system,
                    'TIPO_DOCUMENTO': client.document_type_id,
                    'NUMERO_DOCUMENTO': client.document_number,
                    'NOMBRE': client.client_name,
                    'APELLIDO_1': client.first_surname,
                    'APELLIDO_2': client.second_surname,
                    'ACTIVITY_SECTOR': client.activity_sector,
                    'ACCOUNTING_SECTOR': client.accounting_sector,
                    'COUNTRY_OF_RESIDENCE': client.country_of_residence,
                    'ANNUALFTEEEMPLOYMENT': client.annualfteeemployment,
                    'ACTIVOS': client.assets_in_euro if client.assets_in_euro is not None else 0,
                    'ACTIVOS_TXT': f"{format_number(client.assets_in_euro or 0)} €",
                    'TURNOVER_IN_EUROS': client.turnover_in_euros if client.turnover_in_euros is not None else 0,
                    'FCH_CUENTAS': client.date_of_annual_accounts, 
                    'FCH_CUENTAS_TXT': format_date(client.date_of_annual_accounts) if client.date_of_annual_accounts else None,
                    'EMPLOYEES_BAND': client.employees_band,

                    'DIVISA':client.currency_id,
                    'TIPO_COMPAÑIA':client.company_type_id,
                    'GRUPO_ECONOMICO':client.economic_group_id,
                    'LONG_TERM_RATING_AGENCY': client.long_term_rating_agency,
                    'SHORT_TERM_RATING_AGENCY': client.short_term_rating_agency,
                    'LIFE_INSURANCE_PREMIUM_AMOUNT': client.life_insurance_premium_amount if client.life_insurance_premium_amount is not None else 0,
                    'PENSION_FUNDS': client.pension_funds if client.pension_funds is not None else 0,
                    'INCOME_AMOUNT': client.income_amount if client.income_amount is not None else 0,
                    'START_DATE': client.start_date,
                    'END_DATE': client.end_date,
                    'TIPO_DOCUMENTO_NAME':document_type.name,
                    'CODIGO_CLIENTE': client.code
                }
                for client, document_type in clients
            ]
            return resultado_formateado
    except Exception as e:
        current_app.logger.error(f"Error fetching client details: {e}")
        return None
    

# Obtener detalles intervinientes
def obtener_paginas_clientes(page_size = MEDIUM_PAGE_SIZE, filter = None ):
    try:
        with current_app.app_context():
            session = db.session
            repository = ClientRepository(session)
            total_filtered = repository.get_npages_pagination_clients(page_size=page_size, filter=filter)
            return total_filtered
    except Exception as e:
        current_app.logger.error(f"Error fetching client filtered length details: {e}")
        return None
    

TARGET_VIEW  = "/gestion/clientes"
dash.register_page(__name__, path=TARGET_VIEW)
breadcrum_names = ["home", "Gestión", "Clientes"]
breadcrum_urls = ["/inicio", "/gestion/clientes" , "/gestion/clientes" ]
columnas_a_quitar = ['ID_USER_ALTA', 'ID_USER_MOD', 'FCH_ALTA', 'FCH_MOD']


def get_modal_client(id_client=None):
 return dbc.Modal([
    dbc.ModalHeader(html.H3("Editar cliente")),
    dbc.ModalBody([

        # Sección de IDENTIFICACIÓN
        html.Div([
            html.H4("Identificación", className="mt-3"),
            dbc.Row([ 
                dbc.Col([
                    dbc.Label("Sistema fuente"),
                    dbc.Input(type="text", id="sistema-fuente-cliente", required=True, disabled=True),
                ], width=6),
            ]), 
        ], className="mb-4", id="identificacion-div"),
        html.Br(),

        html.Div([
            html.Br(),
            html.H4("Documentación", className="mt-3"),
            dbc.Row([ 
                dbc.Col([
                    dbc.Label("Tipo de documento"),
                    dcc.Dropdown(id="tipo-doc-cliente", options=get_tipo_documento_data(get_dropdown=True), disabled=True),
                ], width=6),
                dbc.Col([
                    dbc.Label("Número del documento"),
                    dbc.Input(type="text", id="num-doc-cliente", required=True, disabled=True),
                ], width=6),
            ]), 
            html.Br(),
            dbc.Row([ 
                dbc.Col([
                    dbc.Label("Nombre"),
                    dbc.Input(type="text", id="nombre-cliente", required=True, disabled=True),
                ], width=6),
                dbc.Col([
                    dbc.Label("Primer apellido"),
                    dbc.Input(type="text", id="apellido1-cliente", required=True, disabled=True),
                ], width=6),
            ]), 
            html.Br(),
            dbc.Row([ 
                dbc.Col([
                    dbc.Label("Segundo apellido"),
                    dbc.Input(type="text", id="apellido2-cliente", required=True, disabled=True),
                ], width=6),
                dbc.Col([
                    dbc.Label("Sector de actividad"),
                    dbc.Input(type="text", id="sector-actividad-cliente", required=True, disabled=True),
                ], width=6),
            ]), 
            html.Br(),
            dbc.Row([ 
                dbc.Col([
                    dbc.Label("Sector contable"),
                    dbc.Input(type="text", id="sector-contable-cliente", required=True, disabled=True),
                ], width=6),
                dbc.Col([
                    dbc.Label("País de residencia"),
                    dbc.Input(type="text", id="pais-cliente", required=True, disabled=True),
                ], width=6),
            ]), 
        ], className="mb-4", id="documentacion-div"),

        # Sección de CUENTAS ANUALES
        html.Div([
            html.Br(),
            html.H4("Cuentas anuales", className="mt-3"),
            dbc.Row([ 
                dbc.Col([
                    dbc.Label("Empleo en FTEE anuales"),
                    dbc.Input(type="text", id="ftee-cliente", required=True, disabled=True),
                ], width=6),
                dbc.Col([
                    dbc.Label("Activos en euros"),
                    dbc.Input(type="number", id="activoseur-cliente", step="1", disabled=False),
                ], width=6),
            ]), 
            html.Br(),
            dbc.Row([  
                dbc.Col([
                    dbc.Label("Facturación en euros"),
                    dbc.Input(type="number", id="facturacioneur-cliente", step="1", disabled=False),
                ], width=6),
                dbc.Col([
                    dbc.Label("Fecha de las cuentas anuales"),
                    dbc.Input(type="date", id="fch-cuentasanuales-cliente", disabled=True),   
                ], width=6),
            ]), 
            html.Br(),
            dbc.Row([  
                dbc.Col([
                    dbc.Label("Número de empleados"),
                    dcc.Dropdown(id="input-numero-empleados", 
                                 options=
                                        [
                                            {"label": "< 250", "value": "<250"},
                                            {"label": ">= 250", "value": ">=250"},
                                        ],
                                 disabled=False, placeholder="Selecciona la banda"),
                ], width=6),
                dbc.Col([
                    dbc.Label("Divisa ingresos"),
                    dcc.Dropdown(id="divisa-ingresos", options=get_divisa_data(get_dropdown=True), disabled=False, placeholder="Divisa ingresos..."),
                ], width=6),
            ]), 
                    dbc.Row([   
                    dbc.Col([
                        dbc.Label("Otra divisa ingresos"),
                        dcc.Input(type="text", id="otra-divisa-ingresos"),
                    ], width=6, id="otra-divisa-ingresos-div", style={"display": "none", "marginTop": "10px"}),
                ]), 
        ], className="mb-4", id="cuentas-anuales-div"),
        # Sección de TIPO DE EMPRESA 
        html.Div([
            html.Br(),
            html.H4("Datos empresa", className="mt-3"),
            dbc.Row([ 
                dbc.Col([
                    dbc.Label("Tipo de empresa"),
                    dcc.Dropdown(id="tipo-empresa", options=get_tipo_empresa_data(get_dropdown=True), disabled=False),
                ], width=6),
                dbc.Col([
                    dbc.Label("Grupo Económico"),
                    dcc.Dropdown(id="grupo-economico", options=get_grupo_economico_data(get_dropdown=True), disabled=False),
                ], width=6)
            ]), 
            dbc.Row([ 
                dbc.Col([ 
                    dbc.Label("Otro grupo económico"),  # Label consistente
                    dcc.Input(
                        type="text",
                        id="grupo-economico-otro-input",
                        placeholder="Ingrese otro grupo económico",
                        style={"width": "100%"}  # Para que tome todo el ancho disponible
                    ),
                ], width=6, id="grupo-economico-otro-div", style={"display": "none", "marginTop": "10px"}) 
            ]), 
        ], className="mb-4", id="datos-empresa-div"),
        # Sección de VALORACIÓN 
        html.Div([
            html.Br(),
            html.H4("Valoración", className="mt-3"),
            dbc.Row([ 
                dbc.Col([
                    dbc.Label("Agencia de rating de largo plazo"),
                    dbc.Input(type="text", id="ag_rating_largo-cliente", required=True, disabled=True),
                ], width=6),
                dbc.Col([
                    dbc.Label("Agencia de rating de corto plazo"),
                    dbc.Input(type="text", id="ag_rating_corto-cliente", required=True, disabled=True),
                ], width=6),
            ]), 
        ], className="mb-4", id="valoracion-div"),
        html.Br(),

        # Sección de PRODUCTOS 
        html.Div([
            html.H4("Productos", className="mt-3"),
            dbc.Row([ 
                dbc.Col([
                    dbc.Label("Importe prima seguro de vida"),
                    dbc.Input(type="number", id="prima-cliente", step="1", disabled=True),
                ], width=6),
                dbc.Col([
                    dbc.Label("Saldo en productos de inversión o fondos de pensiones"),
                    dbc.Input(type="number", id="fondos-cliente", step="1", disabled=True),
                ], width=6),
            ]), 
            html.Br(),
            dbc.Row([  
                dbc.Col([
                    dbc.Label("Importe nómina o ingresos recurrentes"),
                    dbc.Input(type="number", id="nomina-cliente", step="1", disabled=True),
                ], width=6),
            ]), 
        ], className="mb-4", id="productos-div"),
        html.Br(),

        # Sección de ESTADO
        html.Div([
            html.H4("Estado", className="mt-3"), 
            dbc.Row([  
                dbc.Col([
                    dbc.Label("Fecha de alta"),
                    dbc.Input(type="date", id="fch-alta", disabled=True),   
                ], width=6),
                dbc.Col([
                    dbc.Label("Fecha de baja"),
                    dbc.Input(type="date", id="fch-baja", disabled=True),   
                ], width=6),
            ]), 
        ], className="mb-4", id="estado-div"),
        html.Br(),

        ]),
        html.Div(id="cliente-feedback", style={"margin": "0 16px"}),
    dbc.ModalFooter([
        dbc.Button("Guardar", id="btn-guardar-cliente", color="primary", className="mr-2"),
        dbc.Button("Cerrar", id="btn-cerrar-modal", color="secondary"),
    ]),
], id="modal-cliente", size="xl")


def clientes_layout(clients_data:pd.DataFrame, n_pages_pagination_clients:int):
    return html.Div([
        page_header(
            "Clientes",
            subtitle="Titulares e intervinientes de la cartera.",
            breadcrumb=get_breadcrum(names_component=breadcrum_names, pathnames=breadcrum_urls, id_name="breadcrum-clientes"),
        ),
        html.Div([
            get_input(placeholder="Buscar clientes", id="busqueda-clientes", type_var="text", type_style="search"),
            html.Div([
                get_button(text="Ver cliente", id="btn-ver-cliente", type="see-more", icon="see-more", style={"display": "none"}),
                get_button(text="Modificar", id="btn-modificar-cliente", type="edit", style={"display": "none"}),
                get_button(text="Eliminar", id="btn-eliminar-cliente", type="delete", disabled=True, style={"display": "none"}),
            ], className="toolbar__actions"),
        ], className="toolbar"),

        # Tabla de clientes
        html.Div(id='tabla-clientes-general', className="table-card", children=[
            dash_table.DataTable(
                id="tabla-clientes",
                columns=[
                    {"name": "Identificador interno", "id": "CODIGO_CLIENTE"},
                    {"name": "Tipo de documento", "id": "TIPO_DOCUMENTO_NAME"},
                    {"name": "Número de documento", "id": "NUMERO_DOCUMENTO"},
                    {"name": "Nombre", "id": "NOMBRE"},
                    {"name": "Primer apellido", "id": "APELLIDO_1"},
                    {"name": "Segundo apellido", "id": "APELLIDO_2"},
                    {"name": "Cuentas anuales", "id": "FCH_CUENTAS_TXT"},
                    {"name": "Activos en euros", "id": "ACTIVOS_TXT"},
                ],
                data=clients_data,
                row_selectable="single",
                selected_rows=[],
                **table_props(numeric_columns=["ACTIVOS_TXT"]),
            ),
            html.Div(
                get_paginator(component_id="paginator-client-page", total_pages=n_pages_pagination_clients, current_page=1, size="medium"),
                className="table-footer",
            ),
        ]),
        html.Div(id="contenedor-modal-eliminar-cliente"),
        html.Div(get_modal_client()),
        dcc.Store(id='store-filtro', data=''),
        dcc.Store(id='store-pagina', data=1)
    ], className="content")


def layout(**kwargs):
    navbar = navbar_componente(url = TARGET_VIEW)
    with current_app.app_context():
        repository = ClientRepository(db.session)
        clients_data = obtener_intervinientes_paginados(offset=0, page_size= MEDIUM_PAGE_SIZE)
        n_pages_pagination_clients = repository.get_npages_pagination_clients(page_size= MEDIUM_PAGE_SIZE)
    content = clientes_layout(clients_data= clients_data, n_pages_pagination_clients= n_pages_pagination_clients)
    content_layout = html.Div(children=[navbar,content])
    return content_layout


# Callback para activar/desactivar botones de ver/modificar/eliminar
@dash.callback(
    Output("btn-ver-cliente", "style"),
    Output("btn-modificar-cliente", "style"),
    Output("btn-eliminar-cliente", "style"),
    Input("tabla-clientes", "selected_rows")
)
def activar_botones_cliente(selected_rows):
    estilo = {"display": "inline-flex"} if selected_rows else {"display": "none"}
    return estilo, estilo, estilo


@dash.callback(
    Output("url", "href", allow_duplicate=True), 
    Input("btn-ver-cliente", "n_clicks"), 
    State("tabla-clientes", "selected_rows"),
    State("url", "href"),
    State("tabla-clientes", "data"), 
    prevent_initial_call=True
)
def manejar_vista_clientes(ver_clicks, selected_rows, url, clients_data):
    ctx = dash.callback_context
    if not ctx.triggered:
        return dash.no_update
    
    if(ver_clicks == None or ver_clicks == 0):
        return dash.no_update
    
    if(not(selected_rows)):
        return dash.no_update
        
    client_id = clients_data[selected_rows[0]]["ID_INTERVINIENTE"]
    client_id = int(client_id)   
    new_params = {"n_client":client_id}
    new_href = modify_href(url, "/gestion/view-client", new_params)
    
    return new_href 


# Callback para editar cliente
@dash.callback(
    Output("modal-cliente", "is_open", allow_duplicate=True),
    Input("btn-modificar-cliente", "n_clicks"), 
    Input("btn-cerrar-modal", "n_clicks"),
    State("modal-cliente", "is_open"),
    prevent_initial_call=True
)
def toggle_modal(n_modificar, n_cerrar, is_open):
    if n_modificar and not can_edit():
        return is_open
    if n_modificar or n_cerrar:
        return not is_open
    return is_open


def get_modal_delete_client():
    return dbc.Modal([
        dbc.ModalHeader(html.Strong("Eliminar cliente")),
        dbc.ModalBody("¿Estás seguro de que quieres eliminar este cliente?"),
        dbc.ModalFooter([
            dbc.Button("No", id="btn-cancelar-eliminar-cliente", color="secondary", className="me-2"),
            dbc.Button("Sí", id="btn-confirmar-eliminar-cliente", color="danger"),
        ])
    ], id="modal-confirmar-eliminacion-cliente", centered=True, is_open=True)


# Callback para mostrar el modela al hacer click en eliminar contrato
@dash.callback(
    Output("contenedor-modal-eliminar-cliente", "children"),
    Input("btn-eliminar-cliente", "n_clicks"),
    prevent_initial_call=True
)
def mostrar_modal_eliminar_cliente(n_clicks):
    if not can_edit():
        return dash.no_update
    if n_clicks:
        return get_modal_delete_client()
    return dash.no_update


# Callback para cerrar el modal de eliminar contrato
@dash.callback(
    Output("contenedor-modal-eliminar-cliente", "children", allow_duplicate=True),
    Input("btn-cancelar-eliminar-cliente", "n_clicks"),
    Input("btn-confirmar-eliminar-cliente", "n_clicks"),
    prevent_initial_call=True
)
def cerrar_modal_eliminar_cliente(n_cancelar, n_confirmar):
    if n_cancelar or n_confirmar:
        return []
    raise dash.exceptions.PreventUpdate


@dash.callback(
    Output("contenedor-modal-eliminar-cliente", "children", allow_duplicate=True),
    Output("tabla-clientes", "data", allow_duplicate=True),
    Output("tabla-clientes", "selected_rows", allow_duplicate=True), 
    Output('url','href', allow_duplicate=True),
    Output("paginator-client-page", "active_page", allow_duplicate=True),
    Input("btn-confirmar-eliminar-cliente", "n_clicks"),
    State("tabla-clientes", "selected_rows"),
    State("tabla-clientes", "data"),
    State('url','href'),
    State("store-filtro", "data"),
    State("store-pagina", "data"),   
    prevent_initial_call=True
)
def eliminar_cliente(n_confirmar, selected_rows, clients_data, current_href, filtro, pagina):
    if not n_confirmar or not selected_rows:
        raise dash.exceptions.PreventUpdate

    if n_confirmar and not can_edit():
        raise dash.exceptions.PreventUpdate
          
    cliente_id = clients_data[selected_rows[0]]["ID_INTERVINIENTE"] 

    with current_app.app_context():
        session = db.session
        repository = ClientRepository(session)

        #se eliminan manualmente los registros asociados en ClientContract
        session.query(ClientContract).filter(ClientContract.client_id == cliente_id).delete()
        cliente = repository.find_client_by_id(cliente_id) 

        if cliente:
            repository.delete(cliente)
            session.commit()
 
            page_size = MEDIUM_PAGE_SIZE
            offset = (pagina - 1) * page_size
            datos_actualizados =  obtener_intervinientes_paginados(offset=offset, page_size=page_size, filter=filtro) 

            return [], datos_actualizados, [], current_href, pagina

    return dash.no_update, dash.no_update, dash.no_update, dash.no_update, dash.no_update


@dash.callback(
    Output("sistema-fuente-cliente", "value"),
    Output("tipo-doc-cliente", "value"),
    Output("num-doc-cliente", "value"),
    Output("nombre-cliente", "value"),
    Output("apellido1-cliente", "value"),
    Output("apellido2-cliente", "value"),
    Output("sector-actividad-cliente", "value"),
    Output("sector-contable-cliente", "value"),
    Output("pais-cliente", "value"),
    Output("ftee-cliente", "value"),
    Output("activoseur-cliente", "value"),
    Output("facturacioneur-cliente", "value"),
    Output("fch-cuentasanuales-cliente", "value"),
    Output("input-numero-empleados","value"),
    Output("divisa-ingresos","value"),
    Output("tipo-empresa","value", allow_duplicate=True),
    Output("grupo-economico","value"),
    Output("ag_rating_largo-cliente", "value"),
    Output("ag_rating_corto-cliente", "value"),
    Output("prima-cliente", "value"),
    Output("fondos-cliente", "value"),
    Output("nomina-cliente", "value"),
    Output("fch-alta", "value"),
    Output("fch-baja", "value"),
    Input("btn-modificar-cliente", "n_clicks"),
    State("tabla-clientes", "selected_rows"),
    State("tabla-clientes", "data"), 
    prevent_initial_call=True
)
def rellenar_modal_cliente(n_clicks, selected_rows, clients_data):
    if n_clicks is None:
        raise dash.exceptions.PreventUpdate    
    if not selected_rows:
        raise dash.exceptions.PreventUpdate

    cliente = clients_data[selected_rows[0]] 

    return (
        cliente.get("SOURCE_SYSTEM", None),
        cliente.get("TIPO_DOCUMENTO", None),
        cliente.get("NUMERO_DOCUMENTO", None),
        cliente.get("NOMBRE", None),
        cliente.get("APELLIDO_1", None),
        cliente.get("APELLIDO_2", None),
        cliente.get("ACTIVITY_SECTOR", None),
        cliente.get("ACCOUNTING_SECTOR", None),
        cliente.get("COUNTRY_OF_RESIDENCE", None),
        cliente.get("ANNUALFTEEEMPLOYMENT", None),
        cliente.get("ACTIVOS", None),
        cliente.get("TURNOVER_IN_EUROS", None),
        cliente.get("FCH_CUENTAS", None),
        cliente.get("EMPLOYEES_BAND",None),
        cliente.get("DIVISA",None),
        cliente.get("TIPO_COMPAÑIA",None),
        cliente.get("GRUPO_ECONOMICO",None),
        cliente.get("LONG_TERM_RATING_AGENCY", None),
        cliente.get("SHORT_TERM_RATING_AGENCY", None),
        cliente.get("LIFE_INSURANCE_PREMIUM_AMOUNT", None),
        cliente.get("PENSION_FUNDS", None),
        cliente.get("INCOME_AMOUNT", None),
        cliente.get("START_DATE", None),
        cliente.get("END_DATE", None),
    )

BAD_CHARS_RE = re.compile(r"[<>\"'\\/]")

STRICT_TEXT_FIELDS = {
    "document_number": 30,
    "employees_band": 10,
    "long_term_rating_agency": 80,
    "short_term_rating_agency": 80,
    "economic_group_other": 100,
    "income_currency_other": 20,
}

FIELD_PATTERNS = {
    "document_number": re.compile(r"^[A-Za-z0-9 _.-]+$"),
    "employees_band": re.compile(r"^(<250|>=250)$"),
    "long_term_rating_agency": re.compile(r"^[A-Za-z0-9 ÁÉÍÓÚÜÑáéíóúüñ().,_-]+$"),
    "short_term_rating_agency": re.compile(r"^[A-Za-z0-9 ÁÉÍÓÚÜÑáéíóúüñ().,_-]+$"),
    "economic_group_other": re.compile(r"^[A-Za-z0-9 ÁÉÍÓÚÜÑáéíóúüñ().,_-]+$"),
    "income_currency_other": re.compile(r"^[A-Za-z]{3,20}$"),
}


FIELD_LABELS_ES = {
    "document_number": "Número del documento",
    "employees_band": "Número de empleados (banda)",
    "long_term_rating_agency": "Agencia de rating de largo plazo",
    "short_term_rating_agency": "Agencia de rating de corto plazo",
    "economic_group_other": "Otro grupo económico",
    "income_currency_other": "Otra divisa ingresos",  
}


def _clean_str(v):
    if v is None or v is dash.no_update:
        return v
    if isinstance(v, str):
        v = v.strip()
        return v if v != "" else None
    return v

def _validate_text_field(field: str, val: str):
    label = FIELD_LABELS_ES.get(field, field)
    max_len = STRICT_TEXT_FIELDS.get(field)
    if max_len and len(val) > max_len:
        return f"El campo '{label}' excede {max_len} caracteres."

    if BAD_CHARS_RE.search(val):
        return f"El campo '{label}' contiene caracteres no permitidos."

    pat = FIELD_PATTERNS.get(field)
    if pat and not pat.fullmatch(val):
        return f"El campo '{label}' tiene un formato inválido."

    return None

def _normalize_and_validate_text(field, value):
    value = _clean_str(value)
    if isinstance(value, str) and field in STRICT_TEXT_FIELDS:
        err = _validate_text_field(field, value)
        if err:
            return None, err
    return value, None

def _parse_date_safe(value, field_name):
    value = _clean_str(value)
    if value is None:
        return None, None
    try:
        return datetime.strptime(value, "%Y-%m-%d").date(), None
    except Exception:
        return None, f"El campo '{field_name}' debe tener formato YYYY-MM-DD."

def _validate_numeric(value, field_name, allow_negative=False):
    if value in (None, "", dash.no_update):
        return None, None
    try:
        num = clean_numeric(value)
        if num is None:
            return None, f"El campo '{field_name}' debe ser numérico."
        if not allow_negative and num < 0:
            return None, f"El campo '{field_name}' no puede ser negativo."
        return num, None
    except Exception:
        return None, f"El campo '{field_name}' debe ser numérico."
    
@dash.callback( 
    Output('tabla-clientes','data', allow_duplicate=True),
    Output("modal-cliente", "is_open", allow_duplicate=True),
    Output("paginator-client-page", "active_page", allow_duplicate= True), 
    Output("cliente-feedback", "children", allow_duplicate=True),
    Input("btn-guardar-cliente", "n_clicks"),
    State("sistema-fuente-cliente", "value"),
    State("tipo-doc-cliente", "value"),
    State("num-doc-cliente", "value"),
    State("nombre-cliente", "value"),
    State("apellido1-cliente", "value"),
    State("apellido2-cliente", "value"),
    State("sector-actividad-cliente", "value"),
    State("sector-contable-cliente", "value"),
    State("pais-cliente", "value"),
    State("ftee-cliente", "value"),
    State("activoseur-cliente", "value"),
    State("facturacioneur-cliente", "value"),
    State("fch-cuentasanuales-cliente", "value"),
    State("input-numero-empleados","value"),
    State("divisa-ingresos","value"),
    State("otra-divisa-ingresos","value"),
    State("tipo-empresa","value"),
    State("grupo-economico","value"),
    State("grupo-economico-otro-input", "value"),
    State("ag_rating_largo-cliente", "value"),
    State("ag_rating_corto-cliente", "value"),
    State("prima-cliente", "value"),
    State("fondos-cliente", "value"),
    State("nomina-cliente", "value"),
    State("fch-alta", "value"),
    State("fch-baja", "value"),
    State("tabla-clientes", "selected_rows"),
    State("tabla-clientes", "data"),  
    State("store-filtro", "data"),
    State("store-pagina", "data"), 
    prevent_initial_call=True
)
def guardar_cliente(n_clicks, sistema, tipo_doc, num_doc, nombre, apellido1, apellido2,
                    sector_actividad, sector_contable, pais, ftee, activos, facturacion, fch_cuentas,
                    employees_band, divisa_ingresos, otra_divisa_ingresos, tipo_empresa, grupo_economico, grupo_economico_otro,
                    rating_largo, rating_corto, prima, fondos, nomina, fch_alta, fch_baja,
                    selected_rows, clients_data, filtro, pagina):

    if not n_clicks or not selected_rows:
        raise dash.exceptions.PreventUpdate

    if n_clicks and not can_edit():
        raise dash.exceptions.PreventUpdate
    
    try:
        cliente_id = clients_data[selected_rows[0]]["ID_INTERVINIENTE"]
        with current_app.app_context():
            session = db.session
            repository = ClientRepository(session)
            cliente = repository.find_client_by_id(cliente_id)

            activos_num, err = _validate_numeric(activos, "activos")
            if err:
                raise ValueError(err) 

            rating_largo, err = _normalize_and_validate_text("long_term_rating_agency", rating_largo)
            if err:
                raise ValueError(err)

            rating_corto, err = _normalize_and_validate_text("short_term_rating_agency", rating_corto)
            if err:
                raise ValueError(err)

            otra_divisa_ingresos, err = _normalize_and_validate_text("income_currency_other", otra_divisa_ingresos)
            if err:
                raise ValueError(err)
 
            facturacion_num, err = _validate_numeric(facturacion, "facturación")
            if err:
                raise ValueError(err) 
            fch_cuentas_date, err = _parse_date_safe(fch_cuentas, "fecha de cuentas anuales")
            if err:
                raise ValueError(err) 
            

            # Actualización
            cliente.source_system = sistema 
            cliente.activity_sector = sector_actividad
            cliente.accounting_sector = sector_contable
            cliente.country_of_residence = pais
            cliente.annualfteeemployment = ftee 
            cliente.assets_in_euro = activos_num
            cliente.turnover_in_euros = facturacion_num
            cliente.date_of_annual_accounts = fch_cuentas_date
            cliente.employees_band = employees_band 
            cliente.company_type_id = tipo_empresa 
            if divisa_ingresos == "otro" and otra_divisa_ingresos and otra_divisa_ingresos.strip() != "":
                nueva_divisa_enum = otra_divisa_ingresos.strip() 
                session.execute(text(f"ALTER TYPE currency_types ADD VALUE IF NOT EXISTS '{nueva_divisa_enum}';"))
                session.commit()

                nueva_divisa = Currency(description=nueva_divisa_enum)
                session.add(nueva_divisa)
                session.flush() 
                cliente.currency_id = nueva_divisa.id
            else:
                cliente.currency_id = divisa_ingresos
            if grupo_economico == "otro" and grupo_economico_otro and grupo_economico_otro.strip() != "":
                nuevo_grupo = EconomicGroup(description=grupo_economico_otro.strip())
                session.add(nuevo_grupo)
                session.flush()
                cliente.economic_group_id = nuevo_grupo.id
            else: 
                cliente.economic_group_id = grupo_economico
            cliente.long_term_rating_agency = rating_largo
            cliente.short_term_rating_agency = rating_corto
            cliente.life_insurance_premium_amount = prima
            cliente.pension_funds = fondos
            cliente.income_amount = nomina
            cliente.start_date = fch_alta
            cliente.end_date = fch_baja

            session.commit()

            page_size = MEDIUM_PAGE_SIZE
            offset = (pagina - 1) * page_size
            datos_actualizados =  obtener_intervinientes_paginados(offset=offset, page_size=page_size, filter=filtro)  

        return datos_actualizados, False, pagina, False
    except Exception as e:
        current_app.logger.error("Error al guardar el cliente: %s", e)
        db.session.rollback()

        alerta = dbc.Alert(
            f"Formato no válido: {str(e)}",
            color="danger",
            dismissable=True,  # permite cerrarlo
            is_open=True
        )

        return dash.no_update, dash.no_update, dash.no_update, alerta

@dash.callback(
    Output('store-filtro', 'data'),
    Output('store-pagina', 'data', allow_duplicate=True),
    Input('busqueda-clientes', 'value'),
    prevent_initial_call=True
)
def actualizar_filtro(filtro):
    if filtro is None:
        filtro = '' 
    return filtro, 1  # filtro nuevo, página reseteada a 1 


@dash.callback(
    Output("tabla-clientes", "data", allow_duplicate=True),
    Output("paginator-client-page","max_value"),
    Input("url", "pathname"),  
    Input("store-filtro","data"),
    Input("store-pagina","data"),
    prevent_initial_call=True
)
def update_table_paginator(pathname, filtro, pagina):
    if pathname == "/gestion/clientes":
        if not pagina or pagina < 1:
            pagina = 1
        page_size = MEDIUM_PAGE_SIZE
        offset = (pagina - 1) * page_size

        data =  obtener_intervinientes_paginados(offset=offset, page_size=page_size, filter=filtro)
        n_data = obtener_paginas_clientes(page_size=page_size, filter=filtro)
        
        return data, n_data
    return dash.no_update


@dash.callback(
    Output("store-pagina", "data", allow_duplicate=True),
    Input("paginator-client-page", "active_page"),
    prevent_initial_call=True
)
def update_page(selected_page): 
    if selected_page is None:
        raise dash.exceptions.PreventUpdate
    return selected_page


@dash.callback(
    Output('valoracion-div', 'style'),
    Output('cuentas-anuales-div', 'style'),
    Output('datos-empresa-div', 'style'),
    Input('tipo-doc-cliente', 'value')
)
def toggle_sections(tipo_cliente):
    if tipo_cliente in [1,2,4,5,6,7,8]:  
        return {'display': 'block'}, {'display': 'block'},  {'display': 'block'}
    elif tipo_cliente in [3]: # Persona Juridica
        return {'display': 'block'}, {'display': 'block'}, {'display': 'block'}
    else:
        return {'display': 'block'}, {'display': 'block'}, {'display': 'block'}


@dash.callback(
    Output('input-numero-empleados', 'disabled'), 
    Output('tipo-empresa', 'disabled'),  
    Input('tipo-doc-cliente', 'value')
)
def toggle_sections(tipo_cliente):
    if tipo_cliente in [1,2,4,5,6,7,8]: # Persona fisica 
        return True, True
    else:
        return False, False


@dash.callback(
    Output("grupo-economico-otro-div", "style"),
    Input("grupo-economico", "value")
)
def mostrar_input_otro_grupo(selected_value):
    if selected_value == "otro": 
        return {"display": "block", "marginTop": "10px"}
    else: 
        return {"display": "none"} 