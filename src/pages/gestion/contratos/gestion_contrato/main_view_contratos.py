import dash
from dash import Input, Output, dcc, html, State
from src.components.modals.modal_contract import get_modal_contract
from src.components.Navbar.navbar import navbar_componente
from src.pages.gestion.clientes import get_modal_client
from flask import current_app
from src.pages.gestion.contratos.gestion_contrato.contratos import view_contratos_callbacks
from src.pages.gestion.contratos.seleccion_contrato.callback_contratos import *
from src.components.modals.modal_contract import *
from src.pages.gestion.contratos.gestion_contrato.callbacks_main_tabs import get_info_contrato



TARGET_VIEW = "/gestion/contratos/view-contract"
dash.register_page(__name__, path=TARGET_VIEW)

columnas_a_quitar = ["ID_USER_ALTA", "ID_USER_MOD", "FCH_ALTA", "FCH_MOD"]

def layout(**kwargs):
    current_app.logger.info(f"Accessing layout contratos. Params are : {kwargs}")
    navbar = navbar_componente(url="/gestion/contratos")

    data_contrato = get_info_contrato(id_contrato = int(kwargs["id_contrato"]))
    content = html.Div(children = data_contrato, id="info-contrato")
    current_app.logger.info(f"Generating /gestion/contratos/view-contract layout with params {kwargs} ")

    contenido =  html.Div(
        children=[
            content,
            html.Div(id="contenedor-modal-elim-contract"),
            html.Div(id="contenedor-modal-elim-interviniente"),
            html.Div(id="contenedor-modal-editar-view-contrato"),
            html.Div(get_modal_contract(view_contract=True, id_modal="modal-view-contrato", prefix='vista-')), 
            html.Div(get_modal_client()),
            dcc.Store(id="tabs-store", storage_type="session"),
        ], className= "content"
    )

    content = html.Div(contenido, id="content")
    layout = html.Div(children=[navbar, content])

    return layout


# Callback para volver a la vista de todos los contratos
@dash.callback(
    Output("url", "href", allow_duplicate=True),
    Input("btn-volver-contratos", "n_clicks"),
    prevent_initial_call=True,
)
def volver_a_contratos(n_clicks):
    try:
        if n_clicks:
            current_app.logger.info("Volviendo a la página de gestión de contratos.")
            return "/gestion/contratos"
        return dash.no_update
    except Exception as e:
        current_app.logger.error("Error al intentar volver a la página de gestión de contratos: %s", e)
        return dash.no_update


# Callback para activar/desactivar botón de "Ver contrato"
@dash.callback(
    Output("btn-ver-contrato", "style"),
    Output("btn-modificar-contrato", "style"),
    Output("btn-eliminar-contrato", "style"),
    Input("tabla-listado-contratos", "selected_rows"),
)
def activar_botones_contrato(selected_rows):
    try:
        estilo = {"display": "inline-flex"} if selected_rows else {"display": "none"}
        return estilo, estilo, estilo
    except Exception as e:
        current_app.logger.error("Error al activar/desactivar botones de contrato: %s", e)
        return dash.no_update, dash.no_update, dash.no_update



@dash.callback(
    Output("url", "href", allow_duplicate=True),
    Input("btn-ver-contrato", "n_clicks"),
    State("tabla-listado-contratos", "selected_rows"),
    State("tabla-listado-contratos", "data"),
    State("url", "href"),
    prevent_initial_call=True,
)
def manejar_vista_contratos(ver_clicks, selected_rows, data_tabla, url): 
    """Navegar a la vista detallada del contrato"""
    if not ver_clicks or not selected_rows:
        current_app.logger.info("Prevent update: Sin clics válidos o filas seleccionadas.")
        return dash.no_update 
    try:
        fila = data_tabla[selected_rows[0]]
        num_contrato = fila.get("Número de contrato") 
        current_app.logger.info("Accediendo a detalles del contrato: %s", num_contrato) 
        with current_app.app_context():
            id_contrato = (db.session.query(Contract.id).filter(Contract.contract_number == num_contrato).first())
        new_params = {"id_contrato": id_contrato}
        new_href = modify_href(url, "/gestion/contratos/view-contract", new_params)
        current_app.logger.info("Nueva URL generada para el contrato: %s", new_href)
        return new_href
    except Exception as e:
        current_app.logger.exception("Error al manejar vista de contratos: %s", str(e))
        return no_update