import traceback
import time
import pandas as pd
import dash
import dash_bootstrap_components as dbc
from dash import Input, Output, State, dcc, html
from flask import current_app
from src.components.Breadcrum.breadcrum import get_breadcrum
from src.components.Button.button import get_button
from src.controller.controller_contract import (
    get_modal_add_doc,
    get_modal_edit_contract,
    get_modal_new_aviso,
    get_modal_new_garantia,
    get_modal_new_interviniente
)
from src.extensions import db
from src.models._model_contract import (
    obtener_avisos,
    obtener_detalles_cartera,
    obtener_detalles_colateral,
    obtener_detalles_contrato,
    obtener_detalles_interviniente,
    obtener_documentos_contrato,
    obtener_detalles_colateral_100pignorado,
)
from src.models.constants.status import Status
from src.models.contract import Contract

from src.utils.utils import get_url_params, validate_login_status
from flask import current_app


from src.pages.gestion.contratos.gestion_contrato.avisos.view_avisos_tab import (
    avisos_contrato_layout, get_modal_delete_aviso
)

from src.pages.gestion.contratos.gestion_contrato.contratos.view_contratos_tab import (
    datos_contrato_layout
)

from src.pages.gestion.contratos.gestion_contrato.documentos.view_documentos_tab import (
    datos_documentos_layout,get_modal_delete_documento
)

from src.pages.gestion.contratos.gestion_contrato.garantias.view_garantias_tab import (
    datos_garantias_layout,get_modal_delete_garantia
)

from src.pages.gestion.contratos.gestion_contrato.intervinientes.view_intervinientes_tab import (
    datos_interviniente_layout,get_modal_delete_interviniente
) 
from src.utils.permissions import can_edit
from src.components.ui import page_header, tabs

divisa = "EUR"
fecha_valoracion = "2023-09-01"
 


def get_info_contrato(id_contrato:int, tab_value:str="datos")->html.Div:

    try:
        with current_app.app_context():
            contrato = (
                db.session.query(Contract.contract_number)
                .filter(Contract.id == id_contrato)
                .scalar()
            )
        if contrato is None:
            current_app.logger.warning("No se encontró el contrato con ID: %s", id_contrato)
            return dash.no_update

        detalles_avisos = obtener_avisos(id_contrato)
        n_avisos = 0 if detalles_avisos is None else len(detalles_avisos)

        return [
            page_header(
                f"Contrato N° {contrato}",
                title_id="numero-contrato-seleccionado",
                breadcrumb=get_breadcrum(
                    names_component=["home", "Contratos", contrato],
                    pathnames=["/inicio", "/gestion/contratos", None],
                    id_name="breadcrum-contratos",
                ),
                actions=[
                    get_button(text="Volver a contratos", id="btn-volver-contratos", type="back"),
                    html.Div(id="botones-view-contratos", className="page-header__actions"),
                ],
            ),
            tabs(
                "contratos-tabs",
                tab_value,
                [
                    ("Datos del contrato", "datos"),
                    ("Intervinientes", "intervinientes"),
                    ("Garantías", "garantias"),
                    ("Documentos", "documentos"),
                    (f"Avisos ({n_avisos})", "avisos"),
                ],
            ),
            html.Div(id="contratos-content"),
            dcc.Store(id="store-delete-garantia", data = {}),
            html.Div(id="modal-add-contract-content"),
        ]
    except Exception as e:
        current_app.logger.error("Error al actualizar la información del contrato: %s", e)
        return [html.P("Error al cargar la información del contrato.")]



@dash.callback(
    Output("info-contrato", "children"),
    Input("url", "pathname"),
    State("url", "search"),
    State("login-status", "data"),
    State("tabs-store", "data"),
)
def update_contract_info(pathname, params, login_status, tab_value):
    current_app.logger.info("Cargando datos al navegar a contratos")

    if not validate_login_status(login_status):
        return dash.no_update
    if pathname != "/gestion/contratos/view-contract" or params == "" or params is None:
        return dash.no_update

    params = get_url_params(params)
    if "id_contrato" not in params:
        return dash.no_update

    current_app.logger.info("Accediendo a la información del contrato")
    return get_info_contrato(int(params["id_contrato"][0]), tab_value or "datos")




# Callback para cambiar el contenido al seleccionar pestañas
@dash.callback(
    Output("contratos-content", "children"),
    Output("botones-view-contratos", "children"),
    Output("modal-add-contract-content", "children"),
    Input("contratos-tabs", "value"),
    State("url", "search")
            )
def mostrar_contenido_contratos(tab_value, search):
    try:
        params = get_url_params(search)
        contrato_id = int(params["id_contrato"][0])
        current_app.logger.info(
            "Cambiando contenido a la pestaña: %s para el contrato ID: %d",
            tab_value,
            contrato_id,
        )

        if tab_value == "datos":
            detalles_contrato = obtener_detalles_contrato(contrato_id)
            with current_app.app_context():  
                contrato = (
                    db.session.query(Contract.id, Status.name)
                    .join(Status)
                    .filter(Contract.id == contrato_id)
                    .first()
                ) 
            botones = [
                dbc.Col(
                    [
                        dbc.ButtonGroup(
                            [
                                get_button(text=contrato[1], id="btn-estado-principal", type="active"),
                                dbc.DropdownMenu(
                                    label="",
                                    children=[
                                        dbc.DropdownMenuItem("Activo", id="estado-activo", disabled=(not can_edit())),
                                        dbc.DropdownMenuItem("Cerrado", id="estado-cerrado", disabled=(not can_edit())),
                                        dbc.DropdownMenuItem("Simulación", id="estado-simulacion", disabled=(not can_edit())),
                                    ],
                                    style={"marginTop": "2px"},
                                    color="light",
                                    disabled=(not can_edit())
                                ),
                            ],
                            className="ml-2",
                        )
                    ],
                    width="auto",
                ),
                dbc.Col(
                    get_button(text="Editar", id="btn-edit-contract", type="edit", disabled=(not can_edit())),
                    width="auto",
                ),
                dbc.Col(
                    get_button(
                        text="Eliminar", id="btn-delete-contract", type="delete", style={"display": "none"}
                    ),
                    width="auto",
                ),
            ]
            current_app.logger.info("Mostrando detalles del contrato con ID: %d", contrato_id)
            return (
                datos_contrato_layout(detalles_contrato),
                botones,
                [
                    get_modal_edit_contract(id_contract=contrato_id),
                    html.Div(id="modo-formulario-contrato"),
                ],
            )

        elif tab_value == "intervinientes":
            detalles_intervinientes = obtener_detalles_interviniente(contrato_id) 
            botones = [
                dbc.Col(
                    get_button(
                        text="Añadir interviniente",
                        id="btn-add-interviniente",
                        type="add",
                        disabled=(not can_edit())
                    ),
                    width="auto",
                ),
            ]
            modal = get_modal_new_interviniente(id_contract=contrato_id)
            current_app.logger.info(
                "Mostrando datos de intervinientes asociados contrato con ID: %d",
                contrato_id,
            )
            return (
                [
                    datos_interviniente_layout(detalles_intervinientes),
                    html.Div(get_modal_delete_interviniente()),
                ],
                botones,
                modal,
            )

        elif tab_value == "garantias":

            start_time = time.perf_counter()
            detalles_cartera = obtener_detalles_cartera(contrato_id)
            end_time = time.perf_counter() 

            start_time = time.perf_counter()
            detalles_colateral_no_pignorado = obtener_detalles_colateral(contrato_id)
            end_time = time.perf_counter() 
 
            detalles_colateral = detalles_colateral_no_pignorado 

            botones = [
                dbc.Col(
                    get_button(text="Añadir garantía", id="btn-add-garantia", type="add", disabled=(not can_edit())),
                    width="auto",),
            ]
            modal = get_modal_new_garantia(id_contract=contrato_id)
            current_app.logger.info("Mostrando datos de garantías asociadas contrato con ID: %d", contrato_id,)
            return (
                [
                    datos_garantias_layout(detalles_cartera, detalles_colateral),
                    html.Div(get_modal_delete_garantia()),
                    html.Div(id="modo-formulario-garantia"),
                    dcc.Store(id="store-titulos-disponibles")
                ],
                botones,
                modal,
            )

        elif tab_value == "documentos":
            detalles_documentos_contratos = obtener_documentos_contrato(contrato_id)
            botones = [
                dbc.Col(
                    get_button(text="Importar documento", id="btn-import-doc", type="upload", disabled=(not can_edit())), width="auto",
                )
            ]
            modal = get_modal_add_doc(id_contract=contrato_id)
            current_app.logger.info("Mostrando documentos asociados contrato con ID: %d", contrato_id)
            return (
                [
                    datos_documentos_layout(detalles_documentos_contratos),
                    html.Div(get_modal_delete_documento()),
                ],
                botones,
                modal,
            )

        elif tab_value == "avisos":
            detalles_avisos = obtener_avisos(contrato_id)
            botones = [
                dbc.Col(get_button(text="Añadir aviso", id="btn-add-aviso", type="add", disabled=(not can_edit())), width="auto",)
            ]
            modal = get_modal_new_aviso(id_contract=contrato_id)
            current_app.logger.info("Mostrando avisos asociados contrato con ID: %d", contrato_id)
            return (
                [
                    avisos_contrato_layout(detalles_avisos),
                    html.Div(get_modal_delete_aviso()),
                    html.Div(id="modo-formulario-aviso"),
                    dcc.Store(id="store-delete-avisos"),
                ],
                botones,
                modal,
            )

        current_app.logger.warning("Ninguna pestaña válida seleccionada, mostrando mensaje predeterminado.")
        return (
            html.P("Seleccione una pestaña para ver detalles."),
            dash.no_update,
            dash.no_update,
        )

    except Exception as e: 
        current_app.logger.error("Error al cambiar el contenido de los contratos: %s", e) 
        return (
            html.P("Error al cargar el contenido de contratos."),
            dash.no_update,
            dash.no_update,
        )
