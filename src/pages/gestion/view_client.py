from dash import html, dcc, Input, Output, State
import dash_bootstrap_components as dbc
import os
import re
from datetime import date, datetime
import dash
from flask import Flask
import traceback
from src.extensions import db
from src.components.Navbar.navbar import navbar_componente
from src.components.ui import empty_state, field, field_grid, format_number, page_header, sheet, tabs
from src.components.Button.button import get_button
from src.components.Breadcrum.breadcrum import get_breadcrum
from src.utils.utils import validate_login_status
from src.utils.utils import get_url_params
from src.models.repository.client_repository import ClientRepository
from src.models.client_contract import ClientContract
from src.models.repository.client_contract_repository import ClientContractRepository
from src.models.repository.client_collateral_repository import ClientCollateralRepository
from src.models.repository.document_type_repository import DocumentTypeRepository
from src.models.repository.economic_group_repository import EconomicGroupRepository
from src.models.repository.company_type_repository import CompanyTypeRepository
from src.models.economic_group import EconomicGroup
from src.models.constants.currency import Currency
from flask import current_app
from src.utils.get_dropdowns_data import get_tipo_documento_data, get_divisa_data, get_tipo_empresa_data, get_grupo_economico_data

from flask import current_app
from sqlalchemy import text
from src.utils.permissions import can_edit


TARGET_VIEW = "/gestion/view-client"
dash.register_page(__name__, path=TARGET_VIEW)

def formatear_numero_simple(valor):
    if valor is None:
        return "N/A"
    try:
        s = f"{float(valor):,.2f}"   
        s = s.replace(',', 'X').replace('.', ',').replace('X', '.')
        return s
    except:
        return "N/A"

def safe_format_number(value):
    try:
        return format(value, ',')
    except (TypeError, ValueError):
        return '0'
    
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
    

def obtener_intervinientes():
    try:
        current_app.logger.info("Obteniendo intervinientes.")
        with current_app.app_context():
            session = db.session
            repository = ClientRepository(session)
            clients = repository.find_all()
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
                    'ACTIVOS': client.assets_in_euro,
                    'TURNOVER_IN_EUROS': client.turnover_in_euros,
                    'FCH_CUENTAS': client.date_of_annual_accounts,
                    'LONG_TERM_RATING_AGENCY': client.long_term_rating_agency,
                    'SHORT_TERM_RATING_AGENCY': client.short_term_rating_agency,
                    'LIFE_INSURANCE_PREMIUM_AMOUNT': client.life_insurance_premium_amount,
                    'PENSION_FUNDS': client.pension_funds,
                    'INCOME_AMOUNT': client.income_amount,
                    'START_DATE': client.start_date,
                    'END_DATE': client.end_date,
                    'TIPO_DOCUMENTO_NAME':document_type.name
                }
                for client, document_type in clients
            ]
            current_app.logger.info("Se han encontrado %d intervinientes.", len(resultado_formateado))
            return resultado_formateado
    except Exception as e:
        current_app.logger.error("Error al obtener intervinientes: %s", e)
        return None 


def obtener_cliente(client_id):
    try:
        current_app.logger.info("Obteniendo cliente con ID: %d", client_id)
        with current_app.app_context():
            session = db.session
            repository = ClientRepository(session)
            client = repository.find_client_by_id(client_id)
            if client is None:
                current_app.logger.warning("No se encontró un cliente con ID: %d", client_id)
            return client
    except Exception as e:
        current_app.logger.error("Error al obtener el cliente con ID: %d: %s", client_id, e)
        return None
    
def obtener_divisa(client_id):
    try:
        current_app.logger.info("Obteniendo cliente con ID: %d", client_id)
        with current_app.app_context():
            session = db.session
            repository = ClientRepository(session)
            currency = repository.find_currency_clientid(client_id)
            if currency is None:
                current_app.logger.warning("No se encontró un cliente con ID: %d", client_id)
            return currency
    except Exception as e:
        current_app.logger.error("Error al obtener el cliente con ID: %d: %s", client_id, e)
        return None
     

def obtener_contrato_cliente(client_id):
    try:
        current_app.logger.info("Obteniendo contratos para el cliente con ID: %d", client_id)
        with current_app.app_context():
            session = db.session
            repository = ClientContractRepository(session)
            client = repository.find_contracts_by_id_client(client_id)
            return client
    except Exception as e:
        current_app.logger.error("Error al obtener contratos para el cliente con ID: %d: %s", client_id, e)
        return None
    

def obtener_detalles_colateral_cliente_v2(client_id):
    try:
        current_app.logger.info("Obteniendo detalles colaterales para el cliente con ID: %d", client_id)  
        with current_app.app_context():
            session = db.session
            repository = ClientCollateralRepository(session)
            client = repository.find_by_client_colateral_info(client_id)
            return client   
    except Exception as e:
        current_app.logger.error("Error al obtener detalles colaterales del cliente con ID: %d: %s", client_id, e)
        return None
    

def obtener_document_type(doc_id):
    try:
        current_app.logger.info("Obteniendo tipo de documento con ID: %d", doc_id)
        with current_app.app_context():
            session = db.session
            repository = DocumentTypeRepository(session)
            docu = repository.find_by_id(doc_id)
            return  docu 
    except Exception as e:
        current_app.logger.error("Error al obtener tipo de documento con ID: %d: %s", doc_id, e)
        return None
    

def obtener_company_type(comp_id):
    if comp_id is None:
        current_app.logger.warning("ID de tipo de empresa es None, no se puede obtener el tipo de empresa.")
        return None
    
    try:
        current_app.logger.info("Obteniendo tipo de empresa con ID: %d", comp_id)
        with current_app.app_context():
            session = db.session
            repository = CompanyTypeRepository(session)
            company = repository.find_by_id(comp_id)
            return  company 
    except Exception as e:
        current_app.logger.error("Error al obtener tipo de empresa con ID: %d: %s", comp_id, e)
        return None
    


def obtener_economic_group(ec_group_id): 
    if ec_group_id is None:
        current_app.logger.warning("ID de grupo económico es None, no se puede obtener grupo económico.")
        return None
    
    try:
        current_app.logger.info("Obteniendo grupo económico con ID: %d", ec_group_id)
        with current_app.app_context():
            session = db.session
            repository = EconomicGroupRepository(session)
            group = repository.find_by_id(ec_group_id)
            return  group 
    except Exception as e:
        current_app.logger.error("Error al obtener grupo económico con ID: %d: %s", ec_group_id, e)
        return None
          
 


def get_modal_client(id_client=None):
    with current_app.app_context():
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

                    # Sección de DOCUMENTACIÓN
                    html.Div([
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
                    ], className="mb-4",  id="documentacion-div"),
                    html.Br(),

                    # Sección de CUENTAS ANUALES
                    html.Div([
                        html.H4("Cuentas anuales", className="mt-3"),
                        dbc.Row([ 
                            dbc.Col([
                                dbc.Label("Empleo en FTEE anuales"),
                                dbc.Input(type="text", id="ftee-cliente", required=True, disabled=True),
                            ], width=6),
                            dbc.Col([
                                dbc.Label("Activos en euros"),
                                dbc.Input(type="number", id="activoseur-cliente", step="1", disabled=True),
                            ], width=6),
                        ]), 
                        html.Br(),
                        dbc.Row([  
                            dbc.Col([
                                dbc.Label("Facturación en euros"),
                                dbc.Input(type="number", id="facturacioneur-cliente", step="1", disabled=True),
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
                        dbc.Label("Otro grupo económico"),  
                        dcc.Input(
                            type="text",
                            id="grupo-economico-otro-input",
                            placeholder="Ingrese otro grupo económico",
                            style={"width": "100%"}   
                        ),
                    ], width=6, id="grupo-economico-otro-div", style={"display": "none", "marginTop": "10px"}) 
                ]),
            ], className="mb-4", id="datos-empresa-div"),
                    # Sección de VALORACIÓN 
                    html.Div([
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
                    ], className="mb-4"),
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
                    ], className="mb-4"),
                    html.Br(),

                    ]),
                html.Div(id="cliente-feedback-view", style={"margin": "0 16px"}),
                dbc.ModalFooter([
                    dbc.Button("Guardar", id="btn-guardar-cliente-view", color="primary", className="mr-2"),
                    dbc.Button("Cerrar", id="btn-cerrar-modal-view", color="secondary"),
                ]),
            ], id="modal-cliente_view", size="xl")


def get_modal_eliminar_cliente():
    return dbc.Modal([
        dbc.ModalHeader(html.Strong("Eliminar cliente")),
        dbc.ModalBody("¿Estás seguro que quieres eliminar este cliente?"),
        dbc.ModalFooter([
            dbc.Button("No", id="btn-cancelar-eliminar-client-view", color="secondary", className="me-2"),
            dbc.Button("Sí", id="btn-confirmar-eliminar-client-view", color="danger"),
        ])
    ], id="modal-delete-client", centered=True, is_open=True)

def layout(**kwargs):


    navbar = navbar_componente(url = "/gestion/clientes")

    divisa = 'EUR'
    fecha_valoracion = '2023-09-01'
    columnas_a_quitar = ['ID_USER_ALTA', 'ID_USER_MOD', 'FCH_ALTA', 'FCH_MOD'] 
    content = html.Div(id = "info-cliente", className= "content")
    layout = html.Div(children=[navbar,
                                content, 
                                html.Div(id="contenedor-modal-elim-client"),
                                html.Div(get_modal_client())]) 

    return layout


# Callback para actualizar la info del cliente en la vista de cliente
@dash.callback(
    Output("info-cliente", "children"),
    Input("url", "pathname"),
    State("url", "search"),
    State("login-status", "data"),
)
def update_client_info(pathname, params, login_status): 
    try:    
        current_app.logger.info("Cargando datos al navegar a la vista de clientes")

        if(not validate_login_status(login_status)):
            current_app.logger.warning("Estado de inicio de sesión no válido. No se cargan datos.")
            return  dash.no_update  
        
        if(pathname != "/gestion/view-client" or params == "" or params == None):
            current_app.logger.info("Ruta %s no válida o sin parámetros, no actualizando información del cliente.", pathname)
            return dash.no_update
        
        params = get_url_params(params) 
        if("n_client" not in params): 
            current_app.logger.warning("Parámetro 'n_client' no encontrado en los parámetros de la URL.")
            return  dash.no_update
        
        cliente = obtener_cliente(int(params['n_client'][0]))
        if cliente is None:
            current_app.logger.warning("No se encontró cliente con ID: %s", params['n_client'][0])
            return dash.no_update
        
        cliente_code = cliente.code
        text_contrato = f"Cliente {cliente_code}" 
        breadcrum_names = ["home", "Clientes", str(cliente_code) ]
        breadcrum_urls = ["/inicio", "/gestion/clientes", None ] 
        
        return [
            page_header(
                text_contrato,
                title_id="numero-cliente-seleccionado",
                breadcrumb=get_breadcrum(names_component=breadcrum_names, pathnames=breadcrum_urls, id_name="breadcrum-clientes"),
                actions=[
                    get_button(text="Volver a clientes", id="btn-volver-clientes-view", type="back"),
                    html.Div(id="botones-view-clientes", className="page-header__actions"),
                ],
            ),
            tabs(
                "client-tabs",
                "datos-cliente",
                [
                    ("Datos del cliente", "datos-cliente"),
                    ("Contratos", "contratos-cliente"),
                    ("Colaterales", "colaterales-cliente"),
                ],
            ),
            html.Div(id="clientes-content")
        ]

    except Exception as e:
        current_app.logger.error("Error al actualizar la información del cliente: %s", e)
        return dash.no_update


def datos_cliente_layout(datos_cliente, currency):  
    try:
        if datos_cliente is None:
            current_app.logger.warning("No hay datos de cliente para mostrar.")
            return html.P("No hay datos de cliente para mostrar.") 
        
        cliente = datos_cliente 
        doc_type = obtener_document_type(cliente.document_type_id)
        comp_type = obtener_company_type(cliente.company_type_id)
        ec_group = obtener_economic_group(cliente.economic_group_id)
        if doc_type is None:
            current_app.logger.warning("Tipo de documento no encontrado para el cliente con ID: %d", cliente.id)
    
        def importe(valor):
            return None if valor is None else format_number(valor, 2)

        acordeon = sheet([
            ("Identificación", [
                field("Identificador interno del cliente", cliente.code),
                field("Sistema fuente", cliente.source_system),
            ]),
            ("Documentación", [
                field("Tipo de documento", doc_type.name),
                field("Número del documento", cliente.document_number),
                field("Nombre", cliente.client_name),
                field("Primer apellido", cliente.first_surname),
                field("Segundo apellido", cliente.second_surname),
                field("Sector de actividad", cliente.activity_sector),
                field("Sector contable", cliente.accounting_sector),
                field("País de residencia", cliente.country_of_residence),
            ]),
            ("Cuentas anuales", [
                field("Empleo en FTEE anuales", cliente.annualfteeemployment),
                field("Activos en euros", importe(cliente.assets_in_euro), suffix=" €"),
                field("Facturación en euros", importe(cliente.turnover_in_euros), suffix=" €"),
                field("Fecha de las cuentas anuales", cliente.date_of_annual_accounts),
                field("Número de empleados", cliente.employees_band),
                field("Divisa ingresos", currency.description if currency else None),
            ]),
            ("Datos empresa", [
                field("Tipo de empresa", comp_type.description if comp_type is not None else None),
                field("Grupo económico", ec_group.description if ec_group is not None else None),
            ]),
            ("Valoración", [
                field("Agencia de rating de largo plazo", cliente.long_term_rating_agency),
                field("Rating de largo plazo", cliente.long_term_rating),
                field("Fecha de rating de largo plazo", cliente.date_of_the_long_term_rating),
                field("Agencia de rating de corto plazo", cliente.short_term_rating_agency),
                field("Rating de corto plazo", cliente.short_term_rating),
                field("Fecha de rating de corto plazo", cliente.date_of_the_short_term_rating),
            ]),
            ("Productos", [
                field("Importe prima de seguro de vida", importe(cliente.life_insurance_premium_amount), suffix=" €"),
                field("Saldo en productos de inversión o fondos de pensiones", importe(cliente.pension_funds), suffix=" €"),
                field("Importe nómina o ingresos recurrentes", importe(cliente.income_amount), suffix=" €"),
            ]),
            ("Estado", [
                field("Fecha de alta", cliente.start_date),
                field("Fecha de baja", cliente.end_date),
            ]),
        ])
        return acordeon 

    except Exception as e: 
        current_app.logger.error("Error al generar el layout de datos del cliente: %s", e)
        return html.P("Error al cargar los datos del cliente.") 


def datos_cliente_contrato_layout(detalles_contratos): 
    try:
        if detalles_contratos is None or detalles_contratos.empty:
            current_app.logger.warning("No hay contratos para mostrar.")
            return empty_state("No hay contratos para mostrar.", icon="fas fa-file-contract")

        dic_rename = {'intervention_type_name':'TIPO_INTERVINIENTE',
                    'contract_number':'NUMERO_CONTRATO'}
        detalles_contratos.rename(columns=dic_rename, inplace=True)
        contratos_acordeon = []
        
        for index, contrato in detalles_contratos.iterrows(): 
            botones_acciones = html.Div([
                dcc.Link(
                    get_button(text="Ir al detalle", id={"type": "detalle-btn-cliente_contrato", "index": index},
                            type="see-more", icon="see-more"),
                            href =f"/gestion/contratos/view-contract?id_contrato={contrato['id']}")
                ], className="row-actions")
            contratos_acordeon.append(
                dbc.AccordionItem(
                    title=html.Div(f"{contrato['TIPO_INTERVINIENTE']} - {contrato['product']} - {contrato['NUMERO_CONTRATO']}"),
                    children=html.Div([
                        field_grid([
                            field("Número de contrato", contrato['NUMERO_CONTRATO']),
                            field("Tipo de garantía", contrato['guarantee_type_name']),
                            field("Divisa de la operación", contrato['operation_currency']),
                            field("Importe concedido en divisa", formatear_numero_simple(contrato['amount_granted_currency'])),
                        ]),
                        botones_acciones
                    ]),
                )
            )

        current_app.logger.info("Se ha creado el desplegable de contratos con %d contratos.", len(contratos_acordeon))
        return dbc.Accordion(contratos_acordeon, always_open=True, flush=True) 

    except Exception as e:
        current_app.logger.error("Error al generar el layout de contratos del cliente: %s", e)
        return html.P("Error al cargar los detalles de los contratos.")
    

def datos_garantias_client_layout_v2(detalle_colateral):
    try: 
        if detalle_colateral is None or detalle_colateral.empty: 
            current_app.logger.warning("No hay carteras asignadas para este cliente.")
            return empty_state("No hay carteras asignadas para este cliente.", icon="fas fa-shield-halved")

        garantias_acordeon = []    
        for index, colateral in detalle_colateral.iterrows(): 
            botones_acciones = html.Div([
                dcc.Link(
                    get_button(text="Ir al detalle", id={"type": "detalle-btn-cliente_contrato", "index": index},
                            type="see-more", icon="see-more"),
                            href =f"/gestion/view-colateral?n_colateral={colateral['collat_code']}")
                ], className="row-actions")
            garantias_acordeon.append(
                dbc.AccordionItem(
                    title=html.Div(f"{colateral['intervention_type_name']} - {colateral['tipo_colateral']} - {colateral['collat_code']}"),
                    children=html.Div([
                        field_grid([
                            field("Número de colateral", colateral['collat_code']),
                            field("Garantía externa", 'Sí' if colateral['external'] else 'No'),
                        ]),
                        botones_acciones
                    ]),
                )
            )
        current_app.logger.info("Se han creado %d desplegables de garantías para el cliente.", len(garantias_acordeon))
        return dbc.Accordion(garantias_acordeon, always_open=True, flush=True) 
    
    except Exception as e:
        current_app.logger.error("Error al generar el layout de garantías del cliente: %s", e)
        return html.P("Error al cargar los detalles de las garantías.")
    
 

# Callback para cambiar el contenido al seleccionar pestañas
@dash.callback(
    Output("clientes-content", "children"),
    Output("botones-view-clientes", "children"), 
    Input("client-tabs", "value"),
    State("url", "search"),
)
def mostrar_contenido_clientes(tab_value, search):
    try:
        if ((not search) or ("_client" not in search)):
            current_app.logger.warning("La búsqueda no contiene el parámetro '_client' o está vacía.")
            return dash.no_update
        
        params = get_url_params(search) 
        client_id = int(params["n_client"][0])   
    
        if tab_value == "datos-cliente":
            current_app.logger.info("Cargando los detalles del cliente para ID: %d", client_id)
            detalles_cliente = obtener_cliente(client_id) 
            currency = obtener_divisa(client_id)
            botones = [ 
                dbc.Col(get_button(text = "Editar", id="btn-edit-client-view", type = "edit"),width="auto"), 
                ]
            return datos_cliente_layout(detalles_cliente, currency), botones

        elif tab_value == "contratos-cliente":
            current_app.logger.info("Cargando los contratos del cliente con ID: %d", client_id)
            detalles_contrato_cliente = obtener_contrato_cliente(client_id) 
            botones = []
            return datos_cliente_contrato_layout(detalles_contrato_cliente), botones
        
        elif tab_value == "colaterales-cliente":
            current_app.logger.info("Cargando los colaterales del cliente con ID: %d", client_id)
            detalle_colateral = obtener_detalles_colateral_cliente_v2(client_id)
            botones = []
            return datos_garantias_client_layout_v2(detalle_colateral), botones
        
        current_app.logger.info("Ninguna pestaña válida seleccionada, mostrando mensaje predeterminado.")
        return html.P("Seleccione una pestaña para ver detalles."), dash.no_update

    except Exception as e:
        current_app.logger.error("Error al mostrar el contenido del cliente: %s", e)
        return html.P("Error al cargar el contenido del cliente."), dash.no_update


# Callback para editar cliente
@dash.callback(
    Output("modal-cliente_view", "is_open", allow_duplicate=True),
    Input("btn-edit-client-view", "n_clicks"),
    Input("btn-cerrar-modal-view", "n_clicks"),    
    State("modal-cliente_view", "is_open"),
    prevent_initial_call=True
)
def toggle_modal_client(n_modificar, n_cerrar, is_open):
    try: 
        if n_modificar and not can_edit():
            return is_open
        if n_modificar:
            current_app.logger.info("Abriendo el modal de edición para el cliente.")
            return not is_open
        if n_cerrar:
            current_app.logger.info("Cerrando el modal de edición de cliente.")
            return not is_open
        return is_open
    except Exception as e:
        current_app.logger.error("Error al intentar abrir/cerrar el modal de edición de cliente: %s", e)
        return is_open
    
@dash.callback(
    Output("otra-divisa-ingresos-div", "style"),
    Input("divisa-ingresos", "value")
)
def mostrar_input_otra_divisa(selected_value):
    if selected_value == "otro": 
        return {"display": "block", "marginTop": "10px"}
    else: 
        return {"display": "none"}
    
# Callback para volver a la pantalla de clientes
@dash.callback(
    Output("url", "href", allow_duplicate=True),
    Input("btn-volver-clientes-view", "n_clicks"),
    prevent_initial_call=True
)
def volver_a_clientes(n_clicks):
    try:
        if n_clicks:
            current_app.logger.info("Volviendo a la página de gestión de clientes.")
            return "/gestion/clientes"
        return dash.no_update
    except Exception as e:
        current_app.logger.error("Error al intentar volver a la página de gestión de clientes: %s", e)
        return dash.no_update  
    

# Callback para cerrar el modal o confirmar eliminación
@dash.callback(
    Output("contenedor-modal-elim-client", "children", allow_duplicate=True),
    Output("store-clientes", "data", allow_duplicate=True),
    Output("url", "href", allow_duplicate=True),
    Input("btn-cancelar-eliminar-client-view", "n_clicks"),
    Input("btn-confirmar-eliminar-client-view", "n_clicks"),
    State("url", "search"),
    prevent_initial_call=True
)
def eliminar_o_cancelar_cliente(n_cancelar, n_confirmar, search):
    if n_cancelar:
        current_app.logger.info("Cancelando la eliminación del cliente.")
        return [], dash.no_update, dash.no_update

    if not n_confirmar:
        raise dash.exceptions.PreventUpdate

    try:
        current_app.logger.info("Confirmando la eliminación del cliente.")

        # Validar y obtener el cliente_id
        params = get_url_params(search)
        try:
            cliente_id = int(params.get("n_client", [None])[0])
        except (ValueError, TypeError):
            current_app.logger.warning("ID de cliente inválido en la URL.")
            raise dash.exceptions.PreventUpdate

        # Usar context manager para asegurar rollback en caso de error
        with current_app.app_context():
            session = db.session

            try:
                repository = ClientRepository(session)

                # Borrar contratos asociados
                session.query(ClientContract).filter(
                    ClientContract.client_id == cliente_id
                ).delete(synchronize_session=False)

                # Obtener y borrar cliente
                cliente = repository.find_client_by_id(cliente_id)
                if not cliente:
                    current_app.logger.warning(
                        "No se encontró cliente con ID: %d.", cliente_id
                    )
                    raise dash.exceptions.PreventUpdate

                repository.delete(cliente)

                # Commit seguro
                session.commit()
                current_app.logger.info(
                    "Cliente con ID: %d eliminado correctamente.", cliente_id
                )

            except Exception as db_error:
                session.rollback()
                current_app.logger.exception(
                    f"Error durante la operación de eliminación de cliente: {db_error}"
                )
                raise dash.exceptions.PreventUpdate

        datos_actualizados = obtener_intervinientes()
        return [], datos_actualizados, "/gestion/clientes"

    except Exception:
        raise dash.exceptions.PreventUpdate


# Callback para rellenar el modal en caso de querer editar sus datos
@dash.callback(
    Output("sistema-fuente-cliente", "value",allow_duplicate=True),
    Output("tipo-doc-cliente", "value",allow_duplicate=True),
    Output("num-doc-cliente", "value",allow_duplicate=True),
    Output("nombre-cliente", "value",allow_duplicate=True),
    Output("apellido1-cliente", "value",allow_duplicate=True),
    Output("apellido2-cliente", "value",allow_duplicate=True),
    Output("sector-actividad-cliente", "value",allow_duplicate=True),
    Output("sector-contable-cliente", "value",allow_duplicate=True),
    Output("pais-cliente", "value",allow_duplicate=True),
    Output("ftee-cliente", "value",allow_duplicate=True),
    Output("activoseur-cliente", "value",allow_duplicate=True),
    Output("facturacioneur-cliente", "value",allow_duplicate=True),
    Output("fch-cuentasanuales-cliente", "value",allow_duplicate=True),
    Output("input-numero-empleados","value",allow_duplicate=True),
    Output("divisa-ingresos","value",allow_duplicate=True),
    Output("tipo-empresa","value", allow_duplicate=True),
    Output("grupo-economico","value",allow_duplicate=True),
    Output("ag_rating_largo-cliente", "value",allow_duplicate=True),
    Output("ag_rating_corto-cliente", "value",allow_duplicate=True),
    Output("prima-cliente", "value",allow_duplicate=True),
    Output("fondos-cliente", "value",allow_duplicate=True),
    Output("nomina-cliente", "value",allow_duplicate=True),
    Output("fch-alta", "value",allow_duplicate=True),
    Output("fch-baja", "value",allow_duplicate=True),
    Input("btn-edit-client-view", "n_clicks"),
    State("url", "search"),
    prevent_initial_call=True
)
def rellenar_modal_cliente(n_clicks, url):
    try:
        if n_clicks is None:
            raise dash.exceptions.PreventUpdate

        cliente = get_url_params(url)['n_client'][0]
        with current_app.app_context():
                session = db.session
                repository = ClientRepository(session)
                current_app.logger.info("Buscando el cliente con ID: {cliente}")
                clients = repository.find_all_by_client_no_int(cliente)
                if not clients:
                    current_app.logger.warning("No se encontraron datos para el cliente con ID: {cliente}")
                    raise dash.exceptions.PreventUpdate
                cliente = [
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
                        'ACTIVOS': client.assets_in_euro,
                        'TURNOVER_IN_EUROS': client.turnover_in_euros,
                        'FCH_CUENTAS': client.date_of_annual_accounts,
                        'EMPLOYEES_BAND': client.employees_band,
                        'DIVISA': client.currency_id,
                        'TIPO_COMPAÑIA': client.company_type_id,
                        'GRUPO_ECONOMICO': client.economic_group_id,
                        'LONG_TERM_RATING_AGENCY': client.long_term_rating_agency,
                        'SHORT_TERM_RATING_AGENCY': client.short_term_rating_agency,
                        'LIFE_INSURANCE_PREMIUM_AMOUNT': client.life_insurance_premium_amount,
                        'PENSION_FUNDS': client.pension_funds,
                        'INCOME_AMOUNT': client.income_amount,
                        'START_DATE': client.start_date,
                        'END_DATE': client.end_date,
                        'TIPO_DOCUMENTO_NAME':document_type.name
                    }
                    for client, document_type in clients
                ]
                cliente = cliente[0]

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
    
    except Exception as e:
        current_app.logger.error("Error al rellenar los datos del cliente: %s", e)
        raise dash.exceptions.PreventUpdate 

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
     
# Callcak para guardar el cliente tras su edición
@dash.callback(
    Output("modal-cliente_view", "is_open", allow_duplicate=True),
    Output("cliente-actualizado", "data", allow_duplicate=True),
    Output("actualizar-tab-cliente", "data", allow_duplicate=True),
    Output("cliente-feedback-view", "children", allow_duplicate=True),
    Input("btn-guardar-cliente-view", "n_clicks"),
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
    State("url", "search"),
    prevent_initial_call=True
)
def guardar_cliente(n_clicks, sistema, tipo_doc, num_doc, nombre, apellido1, apellido2,
                    sector_actividad, sector_contable, pais, ftee, activos, facturacion, fch_cuentas,
                    employees_band, divisa_ingresos, 
                    otra_divisa_ingresos, 
                    tipo_empresa, grupo_economico, grupo_economico_otro,
                    rating_largo, rating_corto, prima, fondos, nomina, fch_alta, fch_baja,
                    url): 
    try:
        ctx = dash.callback_context
        if not ctx.triggered:
            return dash.no_update, dash.no_update, dash.no_update, dash.no_update
        
        if n_clicks is None:
            return dash.no_update, dash.no_update, dash.no_update, dash.no_update

        if n_clicks and not can_edit():
            raise dash.exceptions.PreventUpdate

        cliente_id = get_url_params(url)['n_client'][0]
        current_app.logger.info("Guardando los datos del cliente con ID: %s", cliente_id)

        with current_app.app_context():
            session = db.session
            repository = ClientRepository(session)
            cliente = repository.find_client_by_id(cliente_id)
            if cliente is None:
                current_app.logger.warning("No se encontró un cliente con ID: %s", cliente_id)
                raise dash.exceptions.PreventUpdate 

            # Normalización y validación de textos libres
            num_doc, err = _normalize_and_validate_text("document_number", num_doc)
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

            # Validación numérica
            activos_num, err = _validate_numeric(activos, "activos")
            if err:
                raise ValueError(err)

            facturacion_num, err = _validate_numeric(facturacion, "facturación")
            if err:
                raise ValueError(err) 

            # Validación de fechas
            fch_cuentas_date, err = _parse_date_safe(fch_cuentas, "fecha de cuentas anuales")
            if err:
                raise ValueError(err) 
            
            # Actualización
            cliente.source_system = sistema
            cliente.document_type_id = tipo_doc 
            cliente.activity_sector = sector_actividad
            cliente.accounting_sector = sector_contable
            cliente.country_of_residence = pais
            cliente.annualfteeemployment = ftee
            cliente.assets_in_euro = activos_num
            cliente.turnover_in_euros = facturacion_num
            cliente.date_of_annual_accounts = fch_cuentas_date

            if tipo_doc == 3:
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
            elif grupo_economico == "no" or grupo_economico in (None, ""):
                cliente.economic_group_id = None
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
            current_app.logger.info("Cliente con ID: %s actualizado exitosamente.", cliente_id)
         
        return False, {'actualizado': True}, {'client_id': cliente_id, 'actualizado': True}, False
    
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
    

# Callback que actualiza el estado de los clientes en caso de que haya algún cambio
@dash.callback(
    Output("store-clientes", "data", allow_duplicate=True),
    Input("cliente-actualizado", "data"),
    prevent_initial_call=True
)
def actualizar_store(actualizado):
    try:
        if actualizado is dash.no_update:
            return dash.no_update
        if actualizado and actualizado.get('actualizado'):
            current_app.logger.info("Actualizando el store de clientes.")
            return obtener_intervinientes()
        current_app.logger.info("No se requiere actualización en el store de clientes.")
        return dash.no_update
    except Exception as e:
        current_app.logger.error("Error al actualizar el store de clientes: %s", e)
        return dash.no_update
    

# Callback que actualiza los datos de los clientes en caso de que haya algún cambio
@dash.callback(
    Output("clientes-content", "children", allow_duplicate=True),
    Input("actualizar-tab-cliente", "data"),
    State("client-tabs", "value"),
    prevent_initial_call=True
)
def actualizar_tab_cliente(data, tab_value):
    try:
        if data and data.get('actualizado') and tab_value == "datos-cliente":
            client_id = data['client_id']
            current_app.logger.info("Actualizando la pestaña de cliente con ID: %s", client_id)
            detalles_cliente = obtener_cliente(client_id)
            currency = obtener_divisa(client_id)
            return datos_cliente_layout(detalles_cliente, currency)
        current_app.logger.info("No es necesario actualizar la pestaña del cliente.")
        return dash.no_updateç
    except Exception as e:
        current_app.logger.error("Error al actualizar la pestaña cliente: %s", e)
        return dash.no_update