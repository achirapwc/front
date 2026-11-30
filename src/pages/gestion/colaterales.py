from dash import html, dcc, dash_table, Input, Output, State
import dash_bootstrap_components as dbc
from src.components.Navbar.navbar import navbar_componente
from src.components.ui import page_header, table_props
from src.components.Input.input import get_input
from src.components.Button.button import get_button
from src.components.Breadcrum.breadcrum import get_breadcrum 
from src.utils.utils import  modify_href
from src.extensions import db
from flask import current_app
from src.models.collateral import Collateral
from src.models.account_detail import AccountDetail
from src.models.security_price import SecurityPrice
from src.models.guarantee import Guarantee
from src.models.repository.collateral_repository import CollateralRepository
from flask import current_app
from src.models.constants.constant_utils import MEDIUM_PAGE_SIZE, STARTING_POINT_PAGINATION 
from src.components.Paginator.paginator import get_paginator 

from src.utils.get_dropdowns_data import get_asset_type_data
from src.utils.get_dropdowns_data import get_collateral_type_data
from src.utils.permissions import can_edit
import dash



TARGET_VIEW = "/gestion/colaterales"
dash.register_page(__name__, path=TARGET_VIEW)

breadcrum_names = ["home", "Gestión", "Colaterales"]
breadcrum_urls = ["/inicio", "/gestion/colaterales", "/gestion/colaterales"]

columnas_a_quitar = ['ID_USER_ALTA', 'ID_USER_MOD', 'FCH_ALTA', 'FCH_MOD']
    
# Obtener detalles intervinientes
def obtener_colaterales_paginados(offset = 0, page_size = MEDIUM_PAGE_SIZE, filter = None ):
    try:
        with current_app.app_context(): 
            session = db.session
            repository = CollateralRepository(session) 
            collaterals = repository.find_collaterals_paginated(page_size= page_size, offset= offset, filter= filter) 
            resultado_formateado = [
                {
                    'CODE': colateral.code,
                    'TYPE_ID': collateral_type.name if collateral_type else None,
                    'ASSET_TYPE_ID': asset_type.name if asset_type else None,
                    'COUNTRY': colateral.country,
                }
                for colateral, collateral_type, asset_type  in collaterals
            ]
            return resultado_formateado
    except Exception as e:
        current_app.logger.error(f"Error fetching collateral details: {e}")
        return None 

 
def obtener_paginas_colaterales(page_size = MEDIUM_PAGE_SIZE, filter = None ):
    try:
        with current_app.app_context():
            session = db.session
            repository = CollateralRepository(session)
            total_filtered = repository.get_npages_pagination_collaterals(page_size=page_size, filter=filter)
            return total_filtered
    except Exception as e:
        current_app.logger.error(f"Error fetching client filtered length details: {e}")
        return None
    



def colaterales_layout():
    
    # Inicializar la tabla de colaterales
    tabla_colaterales = dash_table.DataTable(
        id="tabla-colaterales",
        columns=[
            {"name": "Identificador del colateral", "id": "CODE"},
            {"name": "Tipo de colateral", "id": "TYPE_ID"},
            {"name": "Tipo de bien", "id": "ASSET_TYPE_ID"},
            {"name": "País", "id": "COUNTRY"},
        ],
        data=[],
        row_selectable="single",
        selected_rows=[],
        **table_props(),
    )

    return html.Div([
        dcc.Location(id="url-colaterales", refresh=True),
        page_header(
            "Colaterales",
            subtitle="Carteras de valores, efectivo e inmuebles en garantía.",
            breadcrumb=get_breadcrum(names_component=breadcrum_names, pathnames=breadcrum_urls, id_name="breadcrum-colaterales"),
            actions=get_button(id="button-add-colateral", type="add", text="Añadir colateral"),
        ),
        html.Div([
            get_input(placeholder="Buscar colaterales", id="busqueda-colaterales", type_var="text", type_style="search"),
            html.Div([
                get_button(text="Ver colateral", id="btn-ver-colateral", type="see-more", icon="see-more", style={"display": "none"}),
                get_button(text="Modificar", id="btn-editar-colateral", type="edit", disabled=False, style={"display": "none"}),
                get_button(text="Eliminar", id="btn-eliminar-colateral", type="delete", disabled=False, style={"display": "none"}),
            ], className="toolbar__actions"),
        ], className="toolbar"),
        html.Div(id='tabla-colaterales-general', className="table-card", children=[
            tabla_colaterales,
            html.Div(
                get_paginator(component_id="paginator-collateral-page", current_page=1, size="medium"),
                className="table-footer",
            ),
        ]),
        html.Div(id="contenedor-modal-eliminar-colateral_1"),
        dcc.Store(id='store-filtro-colateral', data=''), 
        dcc.Store(id='store-pagina-colateral', data=1),
        
        dbc.Modal([
            dbc.ModalHeader(html.H3("Añadir colateral")),
            dbc.ModalBody([

                # Sección de IDENTIFICACIÓN
                html.Div([
                    html.H4("Identificación", className="mt-3"),
                    dbc.Row([
                        dbc.Col([
                            dbc.Label("Identificador del colateral *"),
                            dbc.Input(type="text", id="identificador-colateral", required=True),
                        ], width=6),
                        dbc.Col([
                            dbc.Label("Tipo de colateral *"),
                            dcc.Dropdown(id="tipo-colateral",
                                         options=[],
                                         placeholder="Selecciona el tipo de colateral"),
                        ], width=6),
                    ]),
                ], className="mb-4"),
                html.Br(),

                # Sección de INMOBILIARIO
                html.Div([
                    html.H4("Inmobiliario", className="mt-3"),
                    dbc.Row([
                        dbc.Col([
                            dbc.Label("Tipo de bien"),
                            dcc.Dropdown(id="tipo-bien",
                                         options=[],
                                         placeholder="Selecciona el tipo de bien"),
                        ], width=6),
                        dbc.Col([
                            dbc.Label("Tipo de garantía"),
                            dcc.Dropdown(id="tipo-garantia-col",
                                         options=[
                                             {'label': 'Inmbueble', 'value': 1},
                                             {'label': 'Pignoración de derechos de cobro', 'value': 2},
                                         ],
                                         placeholder="Selecciona el tipo de garantía"),
                        ], width=6),
                    ]),
                    html.Br(),
                    dbc.Row([
                        dbc.Col([
                            dbc.Label("Referencia catastral"),
                            dbc.Input(type="text", id="ref-catastral", required=True),
                        ], width=6),
                        dbc.Col([
                            dbc.Label("Registro"),
                            dbc.Input(type="text", id="registro", required=True),
                        ], width=6),
                    ]),
                    html.Br(),
                    dbc.Row([
                        dbc.Col([
                            dbc.Label("Finca"),
                            dbc.Input(type="text", id="finca", required=True),
                        ], width=6),
                        dbc.Col([
                            dbc.Label("Tomo"),
                            dbc.Input(type="text", id="tomo", required=True),
                        ], width=6),
                    ]),
                    html.Br(),
                    dbc.Row([
                        dbc.Col([
                            dbc.Label("Libro"),
                            dbc.Input(type="text", id="libro", required=True),
                        ], width=6),
                        dbc.Col([
                            dbc.Label("Folio"),
                            dbc.Input(type="text", id="folio", required=True),
                        ], width=6),
                    ]),
                    html.Br(),
                    dbc.Row([
                        dbc.Col([
                            dbc.Label("Idufir"),
                            dbc.Input(type="text", id="idufir", required=True),
                        ], width=6),
                        dbc.Col([
                            dbc.Label("Latitud"),
                            dbc.Input(type="text", id="latitud", required=True),
                        ], width=6),
                    ]),
                    html.Br(),
                    dbc.Row([
                        dbc.Col([
                            dbc.Label("Longitud"),
                            dbc.Input(type="text", id="longitud", required=True),
                        ], width=6),
                        dbc.Col([
                            dbc.Label("Tipo y nombre de vía"),
                            dbc.Input(type="text", id="via", required=True),
                        ], width=6),
                    ]),
                    html.Br(),
                    dbc.Row([
                        dbc.Col([
                            dbc.Label("Número"),
                            dbc.Input(type="number", id="numero-via", step="1"),
                        ], width=6),
                        dbc.Col([
                            dbc.Label("Planta"),
                            dbc.Input(type="text", id="planta-via", required=True),
                        ], width=6),
                    ]),
                    html.Br(),
                    dbc.Row([
                        dbc.Col([
                            dbc.Label("Puerta"),
                            dbc.Input(type="text", id="puerta-via", required=True),
                        ], width=6),
                        dbc.Col([
                            dbc.Label("Código postal"),
                            dbc.Input(type="text", id="ccpp", required=True),
                        ], width=6),
                    ]),
                    html.Br(),
                    dbc.Row([
                        dbc.Col([
                            dbc.Label("Localidad"),
                            dbc.Input(type="text", id="localidad", required=True),
                        ], width=6),
                        dbc.Col([
                            dbc.Label("Provincia"),
                            dbc.Input(type="text", id="provincia", required=True),
                        ], width=6),
                    ]),
                    html.Br(),
                    dbc.Row([
                        dbc.Col([
                            dbc.Label("País"),
                            dbc.Input(type="text", id="pais", required=True),
                        ], width=6),
                    ]),
                ], className="mb-4"),
                html.Br(),

                # Sección de FINANCIERO
                html.Div([
                    html.H4("Financiero", className="mt-3"),
                ], className="mb-4"),
                html.Br(),

                # Sección de VALORACIÓN
                html.Div([
                    html.H4("Valoración", className="mt-3"),
                    dbc.Row([
                        dbc.Col([
                            dbc.Label("Tipo de tasación / valoración"), 
                            dcc.Dropdown(id="tipo-valoracion", 
                                        options=[
                                             {'label': 'ECO', 'value': 1}, 
                                             {'label': 'AMV', 'value': 2},
                                             {'label': 'Desktop', 'value': 3},
                                             {'label': 'Drive by', 'value': 4},
                                             {'label': 'Otro', 'value': 5},
                                             {'label': 'Coste amortizado', 'value': 6},
                                             {'label': 'Valor de mercado', 'value': 7},
                                             {'label': 'Valor de mercado equivalente', 'value': 8},
                                             {'label': 'Valor de modelo', 'value': 9},
                                         ],
                                         placeholder="Selecciona el tipo de tasación o valoración"),
                        ], width=6),
                        dbc.Col([
                            dbc.Label("Valor de tasación / valoración *"),
                            dbc.Input(type="number",
                                      id="valor-tasacion",
                                      required = True),
                        ], width=6),
                    ]),
                    html.Br(),
                    dbc.Row([
                        dbc.Col([
                            dbc.Label("Fecha de tasación / valoración"),
                            dbc.Input(type="date", id="fch-tasacion"),
                        ], width=6),
                    ]),

                ], className="mb-4"),
                html.Br(),
            ]),
            dbc.ModalFooter([
                dbc.Button("Guardar", id="btn-guardar-colateral", color="primary", className="mr-2"),
                dbc.Button("Cerrar", id="btn-cerrar-modal-colateral", color="secondary"),
            ]),
        ], id="modal-colateral", size="xl"),

        dbc.Modal(
            dbc.ModalBody("Error en la creación: faltan campos obligatorios", id="popup-fail-new-colateral"),
            id="modal-fail-colateral",
            is_open=False
        ), 
    ], className="content")



def layout(**kwargs):
    navbar = navbar_componente(url=TARGET_VIEW)
    content = colaterales_layout()
    layout = html.Div(children=[navbar,content])

    return layout

 

@dash.callback(
    Output('store-filtro-colateral', 'data'),
    Output('store-pagina-colateral', 'data', allow_duplicate=True),
    Input('busqueda-colaterales', 'value'),
    prevent_initial_call=True
)
def actualizar_filtro(filtro):
    if filtro is None:
        filtro = '' 
    return filtro, 1  

@dash.callback(
    Output("tabla-colaterales", "data", allow_duplicate=True),
    Output("paginator-collateral-page","max_value"),
    Output("tipo-colateral","options"),
    Output('tipo-bien',"options"),
    Input("url-colaterales", "pathname"),  
    Input("store-filtro-colateral","data"),
    Input("store-pagina-colateral","data"),
    prevent_initial_call=True
)
def update_table_paginator(pathname, filtro, pagina):

    if pathname == "/gestion/colaterales":
        if not pagina or pagina < 1:
            pagina = 1
        page_size = MEDIUM_PAGE_SIZE
        offset = (pagina - 1) * page_size

        data =  obtener_colaterales_paginados(offset=offset, page_size=page_size, filter=filtro)
        n_data = obtener_paginas_colaterales(page_size=page_size, filter=filtro)
        tipo_colateral_options = get_collateral_type_data(get_dropdown = True)
        tipo_bien_options = get_asset_type_data(get_dropdown = True)
        return data, n_data, tipo_colateral_options, tipo_bien_options
    return dash.no_update


@dash.callback(
    Output("store-pagina-colateral", "data", allow_duplicate=True),
    Input("paginator-collateral-page", "active_page"),
    prevent_initial_call=True
)
def update_page(selected_page): 
    if selected_page is None:
        raise dash.exceptions.PreventUpdate
    return selected_page 


# Callback para guardar el colateral
@dash.callback(
    Output('modal-fail-colateral', 'is_open', allow_duplicate=True),
    Output("modal-colateral", 'is_open', allow_duplicate=True),
    Output("tabla-colaterales", "data", allow_duplicate=True),
    Output("paginator-collateral-page", "active_page", allow_duplicate= True),
    Input('btn-guardar-colateral', 'n_clicks'),
    State("modo-formulario-collateral","data"),
    State("identificador-colateral", "value"),
    State("tipo-colateral", "value"),
    State("tipo-bien", "value"),
    State("tipo-garantia-col", "value"),
    State("ref-catastral", "value"),
    State("registro", "value"),
    State("finca", "value"),
    State("tomo", "value"),
    State("libro", "value"),
    State("folio", "value"),
    State("idufir", "value"),
    State("latitud", "value"),
    State("longitud", "value"),
    State("via", "value"),
    State("numero-via", "value"),
    State("planta-via", "value"),
    State("puerta-via", "value"),
    State("ccpp", "value"),
    State("localidad", "value"),
    State("provincia", "value"),
    State("pais", "value"),
    State("tipo-valoracion", "value"),
    State("valor-tasacion", "value"),
    State("fch-tasacion", "value"),
    prevent_initial_call=True
)
def guardar_colateral(n_clicks, modo_formulario ,identificador_colateral, tipo_colateral, tipo_bien, tipo_garantia, ref_catastral, registro,
                      finca, tomo, libro, folio, idufir, latitud, longitud, via, numero_via, planta_via, puerta_via,
                      ccpp, localidad, provincia, pais, tipo_valoracion, valor_tasacion, fch_tasacion):
    if n_clicks and not can_edit():
        raise dash.exceptions.PreventUpdate    
    if n_clicks:
        current_app.logger.info("Intentando guardar colateral con identificador: %s", identificador_colateral)
        if not identificador_colateral or not tipo_colateral:
            current_app.logger.error("Guardado de colateral fallido: campos obligatorios faltantes.")
            return True, True, dash.no_update, dash.no_update 
 
        if valor_tasacion is None:
                datos_actualizados = obtener_colaterales_paginados(offset=0, page_size=MEDIUM_PAGE_SIZE)
                return True, True, dash.no_update, dash.no_update
        
        if modo_formulario == "nuevo":

            nuevo_colateral = Collateral(
                code=identificador_colateral,
                type_id=tipo_colateral,
                asset_type_id=tipo_bien,
                guarantee_type_id=tipo_garantia,
                cadastral_reference=ref_catastral,
                registration=registro,
                finca=finca,
                tome=tomo,
                book=libro,
                foil=folio,
                idufir=idufir,
                latitude=latitud,
                length=longitud,
                address=via,
                number=numero_via,
                floor=planta_via,
                door=puerta_via,
                postal_code=ccpp,
                locality=localidad,
                province=provincia,
                country=pais,
                valuation_type_id = tipo_valoracion,
                appraisal_value=valor_tasacion,
                appraisal_date=fch_tasacion
            ) 

            try:
                with current_app.app_context():   
                    db.session.add(nuevo_colateral)
                    db.session.commit()
                    current_app.logger.info("Colateral guardado correctamente con código: %s", nuevo_colateral.code)


            except Exception as e: 
                current_app.logger.exception("Error al guardar el colateral: %s", str(e))
                return True, False, dash.no_update, dash.no_update
            
        elif modo_formulario == "editar":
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


            try:
                db.session.commit()

            except Exception as e: 
                current_app.logger.exception("Error al guardar el colateral: %s", str(e))
                return True, False, dash.no_update, dash.no_update

        datos_actualizados = obtener_colaterales_paginados(offset=0, page_size=MEDIUM_PAGE_SIZE) 

        return False, False, datos_actualizados, STARTING_POINT_PAGINATION



    return dash.no_update, dash.no_update, dash.no_update, dash.no_update

# Callback para activar/desactivar botones de ver/modificar/eliminar
@dash.callback(
    Output("btn-ver-colateral", "style"),
    Output("btn-editar-colateral", "style"),
    Output("btn-eliminar-colateral", "style"),
    Input("tabla-colaterales", "selected_rows")
)
def activar_botones_colateral(selected_rows):
    estilo = {"display": "inline-flex"} if selected_rows else {"display": "none"}
    return estilo, estilo, estilo

# Callback para editar colaterales
@dash.callback(
    Output("modal-colateral", "is_open"),
    Output("modo-formulario-collateral","data"),
    Input("button-add-colateral", "n_clicks"),
    Input("btn-editar-colateral","n_clicks"),
    Input("btn-cerrar-modal-colateral", "n_clicks"),
    State("modal-colateral", "is_open"),
    prevent_initial_call = True
)
def toggle_modal_colateral(n_add, n_modificar, n_cerrar, is_open):

    ctx = dash.callback_context
    trigger_id = ctx.triggered[0]["prop_id"].split(".")[0]

    if not ctx.triggered or not any([n_add, n_modificar, n_cerrar, is_open]):
        return dash.no_update, dash.no_update
    
    current_app.logger.info("Accessing callback add collateral | edit collateral | close modal")

    if n_add and trigger_id == "button-add-colateral": 
        current_app.logger.info("User clicked add collateral button")
        return not is_open, "nuevo"
    
    elif n_modificar and trigger_id == "btn-editar-colateral":
        return not is_open, "editar"
    
    elif n_cerrar and trigger_id ==  "btn-cerrar-modal-colateral":
        return not is_open, dash.no_update
    return is_open,  dash.no_update

# Callback para manejar vista de colaterales
@dash.callback(
    Output("url", "href", allow_duplicate=True),
    Input("btn-ver-colateral", "n_clicks"),
    State("tabla-colaterales", "selected_rows"),
    State("tabla-colaterales", "data"),
    State("url", "href"),
    prevent_initial_call=True
)
def manejar_vista_colaterales(ver_clicks, selected_rows, current_page_data, url):
    if not ver_clicks or not selected_rows:
        return dash.no_update
    if not current_page_data:
        return dash.no_update
    
    selected = current_page_data[selected_rows[0]]
    colateral_code = selected.get("CODE")
    new_params = {"n_colateral":colateral_code} 
    new_href = modify_href(url, "/gestion/view-colateral", new_params)
    return new_href  

# Modal para eliminar colateral
def get_modal_delete_colateral():
    return dbc.Modal([
        dbc.ModalHeader(html.Strong("Eliminar colateral")),
        dbc.ModalBody("¿Estás seguro que quieres eliminar este colateral?"),
        dbc.ModalFooter([
            dbc.Button("No", id="btn-cancelar-eliminar-colateral_1", color="secondary", className="me-2"),
            dbc.Button("Sí", id="btn-confirmar-eliminar-colateral_1", color="danger"),
        ])
    ], id="modal-confirmar-eliminacion-colateral", centered=True, is_open=True)

# Callback para mostrar el modal al hacer click en eliminar colateral
@dash.callback(
    Output("contenedor-modal-eliminar-colateral_1", "children"),
    Input("btn-eliminar-colateral", "n_clicks"),
    prevent_initial_call=True
)
def mostrar_modal_eliminar_colateral(n_clicks):
    if not can_edit(): 
        return dash.no_update
    
    if n_clicks:
        current_app.logger.info("Mostrando modal para eliminar colateral.")
        return get_modal_delete_colateral() 
    
    current_app.logger.info("No hay clicks para eliminar colateral.")
    return dash.no_update

@dash.callback(
        Output('tabla-colaterales','data',allow_duplicate=True),
        Output('modal-confirmar-eliminacion-colateral','is_open',allow_duplicate=True),
        Output('tabla-colaterales','selected_rows',allow_duplicate=True),
        Output('url','href', allow_duplicate=True),
        Output("paginator-collateral-page", "active_page", allow_duplicate=True),
        Input('btn-confirmar-eliminar-colateral_1','n_clicks'),
        State("tabla-colaterales","selected_rows"),
        State('url','href'),
        State("tabla-colaterales", "data"),    
        prevent_initial_call=True
)
def eliminar_colateral(n_clicks, selected_rows, current_href, collateral_data):
    current_app.logger.info("Intentando eliminar colateral.")
    if n_clicks and not can_edit():
        raise dash.exceptions.PreventUpdate
    
    ctx = dash.callback_context

    if not n_clicks or not selected_rows:
        current_app.logger.info("No hay clicks o colaterales seleccionados para eliminar.")
        raise dash.exceptions.PreventUpdate

    colateral_id = collateral_data[selected_rows[0]]["CODE"]
    try:
        session = db.session
        repository = CollateralRepository(session) 
        colateral = repository.find_collateral_by_code_first(colateral_id)
        if colateral:
            current_app.logger.info("Colateral encontratdo para eliminar: %s", colateral_id)
            account_detail_ids = session.query(AccountDetail.id).filter(AccountDetail.collateral_id == colateral.id).all()
            account_detail_ids = [id[0] for id in account_detail_ids]   
            # Eliminar registros de SecurityPrice asociados a estos AccountDetail
            if account_detail_ids:
                session.query(SecurityPrice).filter(SecurityPrice.account_detail_id.in_(account_detail_ids)).delete(synchronize_session='fetch')
            # Ahora eliminar los AccountDetail
            session.query(AccountDetail).filter(AccountDetail.collateral_id == colateral.id).delete(synchronize_session='fetch')
            #Ahora los colateral_id de la tabla Guarantee
            session.query(Guarantee).filter(Guarantee.collateral_id == colateral.id).delete(synchronize_session='fetch')
            repository.delete(colateral)
            session.commit()
            current_app.logger.info("Colateral eliminado: %s", colateral_id)
            datos_actualizados = obtener_colaterales_paginados(offset=0, page_size=MEDIUM_PAGE_SIZE)
            return datos_actualizados, False, [], current_href, STARTING_POINT_PAGINATION
        else:
            current_app.logger.info("No se encontró colateral con el ID: %s", colateral_id)
            dash.no_update, False, [], dash.no_update, dash.no_update

    except Exception as e: 
        current_app.logger.exception("Error al eliminar colateral: %s", str(e))
        return dash.no_update, False, [], dash.no_update, dash.no_update
  
# Callback para cerrar el modal de eliminar colateral
@dash.callback(
    Output("contenedor-modal-eliminar-colateral_1", "children", allow_duplicate=True),
    Input("btn-cancelar-eliminar-colateral_1", "n_clicks"),
    Input("btn-confirmar-eliminar-colateral_1", "n_clicks"),
    prevent_initial_call=True
)
def cerrar_modal_eliminar_colateral(n_cancelar, n_confirmar):
    current_app.logger.info("Intentando cerrar el modal de eliminación.")
    if n_cancelar or n_confirmar:
        current_app.logger.info("Modal de eliminación cerrado.")
        return []
    current_app.logger.info("Prevent update: nada disparó el cierre del modal.")
    raise dash.exceptions.PreventUpdate



@dash.callback(
    Output("identificador-colateral", "value"),
    Output("tipo-colateral", "value"),
    Output("tipo-bien", "value"),
    Output("tipo-garantia-col", "value"),
    Output("ref-catastral", "value"),
    Output("registro", "value"),
    Output("finca", "value"),
    Output("tomo", "value"),
    Output("libro", "value"),
    Output("folio", "value"),
    Output("idufir", "value"),
    Output("latitud", "value"),
    Output("longitud", "value"),
    Output("via", "value"),
    Output("numero-via", "value"),
    Output("planta-via", "value"),
    Output("puerta-via", "value"),
    Output("ccpp", "value"),
    Output("localidad", "value"),
    Output("provincia", "value"),
    Output("pais", "value"),
    Output("tipo-valoracion", "value"),
    Output("valor-tasacion", "value"),
    Output("fch-tasacion", "value"),
    Input("modo-formulario-collateral", "data"),
    State("tabla-colaterales", "selected_rows"),
    State("tabla-colaterales", "data"),
    prevent_initial_call=True,
)
def rellenar_campos_al_modificar(modo, selected_rows, data_tabla):
    """Rellenar campos del formulario al editar"""
    current_app.logger.info("Iniciando proceso de rellenado de campos para edición de contrato.")  

    num_fields = 24

    if not can_edit():
        return [None] * num_fields
    
    if modo != "editar" or not selected_rows:
        current_app.logger.info("Prevent update: Modo no es 'editar' o no hay filas seleccionadas.")
        return [None] * num_fields
    

    fila = data_tabla[selected_rows[0]]
    id_collateral = fila.get("CODE")
    current_app.logger.info("Rellenando campos para contrato con ID: %s", id_collateral)

    with current_app.app_context(): 
        collateral = (db.session.query(Collateral).filter(Collateral.code == id_collateral).one_or_none())

    
    if collateral is None:
        current_app.logger.warning("No se encontró ningún contrato con ID: %s", id_collateral)
        return [None] * num_fields
    
    valor_iden_col               = getattr(collateral, "code")
    valor_tipo_col              = getattr(collateral, "type_id")
    valor_tipo_bien             = getattr(collateral, "asset_type_id")
    valor_tipo_garantia_col     = getattr(collateral, "guarantee_type_id")
    valor_ref_catas             = getattr(collateral, "cadastral_reference")
    valor_regis                 = getattr(collateral, "registration")
    valor_finca                 = getattr(collateral, "finca")
    valor_tomo                  = getattr(collateral, "tome")
    valor_libro                 = getattr(collateral, "book")
    valor_folio                 = getattr(collateral, "foil")
    valor_idufir                = getattr(collateral, "idufir")
    valor_latitud               = getattr(collateral, "latitude")
    valor_longitud              = getattr(collateral, "length")
    valor_via            = getattr(collateral, "address")
    valor_numero_via            = getattr(collateral, "number")
    valor_planta_via            = getattr(collateral, "floor")
    valor_puerta_via            = getattr(collateral, "door")
    valor_ccpp                  = getattr(collateral, "postal_code")
    valor_localidad             = getattr(collateral, "locality")
    valor_provincia             = getattr(collateral, "province")
    valor_pais                  = getattr(collateral, "country")
    valor_tipo_valoracion       = getattr(collateral, "valuation_type_id")
    valor_valoracion       = getattr(collateral, "appraisal_value")
    valor_fecha_tasacion        = getattr(collateral, "appraisal_date")



    return (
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
        valor_fecha_tasacion
    )