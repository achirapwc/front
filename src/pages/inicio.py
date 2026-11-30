import base64
import datetime
import io
import os
import re
from datetime import date
from requests.exceptions import ConnectionError, Timeout, RequestException
import io
from flask import session, current_app
import traceback
import dash
import dash_bootstrap_components as dbc
import numpy as np
import pandas as pd
from dash import Input, Output, State, callback_context, dcc, html, dash_table
from sqlalchemy import text
from sqlalchemy.dialects.postgresql import insert
import zipfile
 
from src.components.Button.button import get_button
from src.components.Navbar.navbar import get_user_display, navbar_componente
from src.components.ui import format_compact_eur, format_date, format_number, page_header, panel, stat_tile
from src.services.dashboard_service import get_portfolio_summary
from src.utils.utils import validate_login_status
from src.components.Button.button import get_button
 
from src.extensions import db
 
from utils.s3client import S3Client
from utils.validaciones.validaciones_reprecios import (
    validate_reprecios,
    get_repricing_dates_by_reference,
    ErrorValidacionReprecios,
)
 
from utils.backend_call import trigger_process
from src.models.feature_flag import FeatureFlag
 
import io
import base64
 
from src.models.prmt_repricing import RepricingPrmtr
from src.utils.utils import validate_login_status
from utils.backend_call import trigger_process
from utils.s3client import S3Client
from src.utils.permissions import can_edit

from utils.validaciones.validaciones_garantias_externas import (
    ErrorValidacionGarantiasExternas,
    preprocess_external_guarantee_file, 
    load_dfs_from_master, 
    store_external_guarantee_csv)

from zipfile import ZipFile

from dotenv import load_dotenv

load_dotenv()

dash.register_page(__name__, path="/inicio")
 
 
##################################################
#########     CONSTANT DEFINITIONS      ##########
##################################################
 
CONS_FILES_ALLOWED = ["Colaterales", "Todos los ficheros (.zip)", "Archivo Haircut"]

CONS_WEEKDAYS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
CONS_MONTHS = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio",
               "agosto", "septiembre", "octubre", "noviembre", "diciembre"]

# Estado del contrato -> (texto en plural, variante de color)
CONS_STATUS_DISPLAY = {
    "Activo": ("Activos", "success"),
    "Simulacion": ("En simulación", "warning"),
    "Cerrado": ("Cerrados", "neutral"),
}
CONS_TEMP_FOLDER = r"temp\temp_sftp"
CONS_FOLDER_OUTPUT_EXTERNAL_GUARANTEES = "IN/PWC"

CLASS_ICON_HEADER = {
    "success":"fa-solid fa-circle-check me-2 text-success",
    "fail":"fa-solid fa-circle-xmark me-2 text-danger"
}

HEADERS_MSG = {
    "success": "¡Operación lanzada con éxito!",
    "fail": "¡Operación fallida!"
}


CONS_TEMP_FOLDER = r"temp\temp_sftp"

def clear_folder_temp_files():
    try:
        for filename in os.listdir(CONS_TEMP_FOLDER):
            file_path = os.path.join(CONS_TEMP_FOLDER, filename)
            if os.path.isfile(file_path):
                os.remove(file_path)
    except Exception as e:
        current_app.logger.error(f"Failed clean procedure: {e}")

##################################################
#########         AUDIT ACTIONS         ##########
##################################################
def _audit(action: str, **extra):
    """Log de auditoría para acciones en /inicio."""
    u = session.get("user") or {}
    email = u.get("email", "unknown")
    name = u.get("name", "unknown")
    roles = u.get("roles", [])
    current_app.logger.info(
        f"[AUDIT][inicio] {action} iniciado por: user={name} email={email} rol={roles} extra={extra}"
    )

##################################################
#########       LAYOUT DEFINITION       ##########
##################################################


modal_generico = dbc.Modal(
    [
        dbc.ModalHeader(
            dbc.ModalTitle(
                html.Div(
                    [
                        html.I(className=CLASS_ICON_HEADER["success"],
                               id = "icon-result-inicio-modal", 
                               style={"marginRight": "1rem"}),
                        html.Span(
                            "Resultado de la operación",
                            id="modal-resultado-operacion-inicio-titulo",
                        ),
                    ],
                    className="d-flex align-items-center fw-semibold fs-5",
                )
            ),
            close_button=True,
        ),

        dbc.ModalBody(
            html.Div(
                id="modal-resultado-operacion-inicio-body",
                children="",
                className="text-body fs-6 lh-lg",
                style={"maxWidth": "520px"},
            ),
            className="px-5 py-4"
        ),


    ],
    id="modal-resultado-operacion-inicio",
    is_open=False,
    centered=True,
    backdrop="static",
    size="md",
    fade=True,
)


modal_cartera = dbc.Modal(
                        [
                            dbc.ModalHeader("Instrumentos no vinculados", close_button=True),
                            dbc.ModalBody(id="modal-body-garantias-externas"),
                            dbc.ModalFooter(
                                [
                                    dbc.Button("Cerrar", id="close-modal-garantias-externas", n_clicks=0, color="secondary", className="me-2"),
                                    dbc.Button("Copiar", id="guardar-modal-garantias-extern as", n_clicks=0, color="primary"),
                                ]
                            ),
                        ],
                        id="modal-garantias-externas",
                        size="xl",
                        is_open=False,
                        centered=True,
                        backdrop="static",
                    )


 
def get_modal_upload_file():
    result = dbc.Modal(
        [
            html.Div(
                [
                    dbc.ModalHeader(html.H3("Importar archivos")),
                    dbc.ModalBody(
                        [
                            html.Div(
                                [
                                    html.Div(
                                        [
                                            html.Div(
                                                [
                                                    html.Span(
                                                        "1",
                                                        className="span-number-current-step",
                                                        id="modal-first-step-number",
                                                    ),
                                                    html.Span(
                                                        "Selecciona el tipo de archivo",
                                                        className="span-text-current-step",
                                                        id="modal-first-step-span",
                                                    ),
                                                ],
                                                className="div-row-step",
                                            ),
                                            html.Div(id = "xyz"),
                                            html.Div(
                                                [
                                                    html.Label(
                                                        "Tipo de archivo",
                                                        id="modal-first-step-label",
                                                        className="label-current-step",
                                                    ),
                                                    dcc.Dropdown(
                                                        options=CONS_FILES_ALLOWED,
                                                        value=None,
                                                        placeholder="Seleccione un tipo de contrato",
                                                        className="dropdown-base dropdown-current-step",
                                                        id="dropdown-type-file",
                                                    ),
                                                ]
                                            ),
                                        ],
                                        className="div-content-block",
                                    ),
                                    html.Div(
                                        [
                                            html.Div(
                                                [
                                                    html.Div(
                                                        [
                                                            html.Span(
                                                                "2",
                                                                className="span-number-current-step",
                                                                id="modal-second-step-number",
                                                            ),
                                                            html.Label(
                                                                "Adjuntar fichero:",
                                                                id="modal-second-step-label",
                                                                className="label-current-step",
                                                            ),
                                                        ],
                                                        className="div-row-step",
                                                    ),
                                                    html.Div(
                                                        [
                                                            html.Div(
                                                                id="div-status-file-preloaded",
                                                                className="upload-file-text",
                                                            )
                                                        ]
                                                    ),
                                                    html.Div(
                                                        dcc.Upload(
                                                            id="upload-file-sftp",
                                                            children=html.Div(
                                                                [
                                                                    "Arrastre o ",
                                                                    html.A(
                                                                        "adjunte un fichero"
                                                                    ),
                                                                ]
                                                            ),
                                                            className="upload-box div-row-step",
                                                            multiple=False,
                                                        ),
                                                    ),
                                                ],
                                                style={"display": "none"},
                                                id="div-second-step-upload-file",
                                            )
                                        ],
                                        className="div-content-block",
                                    ),
                                ]
                            ),
                            html.Div(
                                get_button(
                                    text="Subir fichero",
                                    id="button-upload-file",
                                    type="upload-cloud",
                                ),
                                style={"display": "none"},
                                id="div-button-upload-file",
                            ),
                        ]
                    ),
                ],
                style={},
            )
        ],
        id="modal-upload-file",
        size="lg",
        is_open=False,
    )
 
    result = dcc.Loading(result, type="default")
    return result
 
 
def get_modal_second_subsection():
    result = html.Div([
                html.Label("Tipo de archivo", id = "modal-second-step-label", className="label-current-step"),
                dcc.Dropdown(options = CONS_FILES_ALLOWED, value = None, placeholder= "Seleccione un tipo de contrato",
                    className="dropdown-base dropdown-current-step", id = "dropdown-first-step")
                ], className= "div-row-step"), 
    return result
 
 
def ultimo_dia_laborable_mes():
    today = datetime.date.today()
    # primer día del siguiente mes
    if today.month == 12:
        first_next_month = datetime.date(today.year + 1, 1, 1)
    else:
        first_next_month = datetime.date(today.year, today.month + 1, 1)
    # restar un día para obtener último día del mes actual
    last_day_month = first_next_month - datetime.timedelta(days=1)
    # usar numpy para buscar el último día hábil (lunes-viernes)
    offset = np.busday_offset(last_day_month, 0, roll='backward')
    return offset.astype(datetime.date)
 
 
ultimo_dia = ultimo_dia_laborable_mes()


def get_greeting() -> str:
    hour = datetime.datetime.now().hour
    if hour < 14:
        return "Buenos días"
    return "Buenas tardes" if hour < 21 else "Buenas noches"


def get_long_date(day: date) -> str:
    text = f"{CONS_WEEKDAYS[day.weekday()]}, {day.day} de {CONS_MONTHS[day.month - 1]} de {day.year}"
    return text[0].upper() + text[1:]


def get_status_split(by_status: list) -> html.Div:
    """Reparto de contratos por estado: barra fina y filas con las cifras."""
    total = sum(count for _, count in by_status)
    if total == 0:
        return html.P("Aún no hay contratos.", className="panel__empty")

    parts, rows = [], []
    order = {status: index for index, status in enumerate(CONS_STATUS_DISPLAY)}
    for status, count in sorted(by_status, key=lambda item: order.get(item[0], len(order))):
        label, variant = CONS_STATUS_DISPLAY.get(status, (status, "neutral"))
        share = format_number(count / total * 100)
        parts.append(
            html.Span(
                className=f"split__part split__part--{variant}",
                style={"flexGrow": count},
                title=f"{label}: {count} ({share} %)",
            )
        )
        rows.append(
            html.Div(
                [
                    html.Span(className=f"split__swatch split__swatch--{variant}"),
                    html.Span(label),
                    html.Span(format_number(count), className="split__count"),
                    html.Span(f"{share} %", className="split__share"),
                ],
                className="split__row",
            )
        )

    return html.Div([html.Div(parts, className="split"), *rows])


def get_product_ranking(by_product: list) -> html.Div:
    """Importe concedido por producto, de mayor a menor."""
    if not by_product:
        return html.P("Aún no hay contratos activos.", className="panel__empty")
    # Ordenar de mayor a menor importe
    by_product = sorted(by_product, key=lambda item: item[1], reverse=True)
    top = by_product[0][1] or 1
    return html.Div(
        [
            html.Div(
                [
                    html.Div(
                        [html.Span(name), html.Span(format_compact_eur(amount), className="rank__amount")],
                        className="rank__label",
                    ),
                    html.Div(
                        html.Span(className="rank__bar", style={"width": f"{amount / top * 100:.1f}%"}),
                        className="rank__track",
                    ),
                ],
                className="rank__row",
            )
            for name, amount in by_product
        ]
    )


def get_recent_notices(notices: list) -> html.Div:
    if not notices:
        return html.P("No hay avisos registrados.", className="panel__empty")

    return html.Div(
        [
            dcc.Link(
                [
                    html.Span(notice["name"], className="notice-row__name"),
                    html.Span(
                        format_date(notice["date"]) if notice["date"] else "",
                        className="notice-row__date",
                    ),
                    html.Span(f"Contrato {notice['contract_number']}", className="notice-row__contract"),
                ],
                href=f"/gestion/contratos/view-contract?id_contrato={notice['contract_id']}",
                className="notice-row",
            )
            for notice in notices
        ]
    )


def get_summary_section(summary) -> list:
    """Indicadores y gráficos de cartera. Sin datos, deja solo la operativa."""
    if summary is None:
        return []

    return [
        html.Div(
            [
                stat_tile(
                    "Contratos activos",
                    format_number(summary["active_contracts"]),
                    hint=f"de {format_number(summary['total_contracts'])} en cartera",
                ),
                stat_tile(
                    "Importe concedido",
                    format_compact_eur(summary["active_amount"]),
                    hint="en contratos activos",
                ),
                stat_tile("Clientes", format_number(summary["clients"])),
                stat_tile("Colaterales", format_number(summary["collaterals"])),
            ],
            className="grid grid--stats",
        ),
        html.Div(
            [
                panel(get_status_split(summary["by_status"]), title="Contratos por estado"),
                panel(get_product_ranking(summary["by_product"]), title="Importe por producto", hint="Contratos activos"),
                panel(get_recent_notices(summary["notices"]), title="Avisos recientes"),
            ],
            className="home-insights",
        ),
    ]


def action_row(title, hint, control, status=None):
    """Fila de operativa: qué hace la acción a la izquierda y su control a la derecha."""
    return html.Div(
        [
            html.Div(
                [
                    html.H3(title, className="action-row__title"),
                    html.P(hint, className="action-row__hint"),
                    html.Div(status, className="action-row__status") if status is not None else None,
                ],
                className="action-row__text",
            ),
            html.Div(control, className="action-row__control"),
        ],
        className="action-row",
    )


def layout(**kwargs):
    navbar = navbar_componente(url="/inicio")
    user = session.get('user', None)
    greeting = get_greeting()
    if user:
        greeting = f"{greeting}, {get_user_display()[0].split()[0]}"

    content = html.Div(
        html.Div(
        [
            page_header(
                greeting,
                eyebrow=get_long_date(date.today()),
                title_id="h2-welcome-text",
                actions=[
                    get_button(text="Consultar avisos", id="boton-consultar-avisos", type="see-more", icon="notifications"),
                    get_button(text="Ver contratos", id="boton-ver-contratos", type="contracts", icon="next"),
                ],
            ),
            *get_summary_section(get_portfolio_summary()),

            html.H2("Operativa", className="section-title"),
            html.Div(
                [
                    panel(
                        [
                            action_row(
                                "Garantías externas",
                                "Importa las posiciones de las garantías externas.",
                                dcc.Upload(
                                    id="upload-garantias-externas",
                                    children=get_button(text="Importar", id="btn-importar-externas", type="back", icon="upload"),
                                ),
                                status=dcc.Loading(html.Div(id="status-upload-garantias-externas"), type="circle"),
                            ),
                            action_row(
                                "Reprecios",
                                "Importa el fichero de reprecios de los contratos.",
                                dcc.Upload(
                                    id="upload-reprecios",
                                    children=get_button(text="Importar", id="btn-importar-reprecios", type="back", icon="upload"),
                                ),
                                status=dcc.Loading(html.Div(id="status-upload-reprecios"), type="circle"),
                            ),
                            action_row(
                                "Ficheros CIRBE",
                                "Descarga los ficheros para la CIRBE.",
                                get_button(text="Descargar", id="btn-descargar-cirbe", type="back", icon="download"),
                            ),
                        ],
                        title="Gestión de archivos",
                    ),
                    panel(
                        [
                            action_row(
                                "P&L histórica",
                                "Lanza el cálculo de la P&L histórica.",
                                get_button(text="Lanzar", id="btn-lanzar-pl-historica", type="back", icon="play"),
                                status=html.Div(id="contenedor-estado-pl-historica"),
                            ),
                            action_row(
                                "Historificación",
                                "Ejecuta el proceso de historificación.",
                                get_button(text="Ejecutar", id="btn-ejecucion-historificacion", type="back", icon="play"),
                                status=html.Div(id="status-ejecucion-historificacion"),
                            ),
                            action_row(
                                "Carga de ficheros",
                                "Lanza la carga de ficheros.",
                                get_button(text="Cargar", id="btn-file-load-sgr-pwc", type="back", icon="play"),
                                status=html.Div(id="status-file-load"),
                            ),
                        ],
                        title="Procesos y carga",
                    ),
                    panel(
                        html.Div(
                            [
                                html.Div(id="contenedor-estado-desdobles"),
                                html.Div(id="contenedor-detalle-desdobles"),
                            ],
                            className="status-block",
                        ),
                        title="Control de desdobles Morning",
                    ),
                    panel(
                        action_row(
                            "Refrescar informes y alertas",
                            "Actualiza los datos de los informes.",
                            get_button(text="Refrescar", id="btn-refrescar-informes", type="refresh"),
                            status=[
                                dcc.Loading(html.Div(id="contenedor-estado-refresco"), type="circle"),
                                html.Div(id="contenedor-fecha-ultimo-refresco"),
                            ],
                        ),
                        title="Informes y alertas",
                    ),
                ],
                className="grid grid--2",
            ),

            get_modal_upload_file(),
            html.Div(id="contenedor-modal-cargar-ficheros"),
            modal_generico,
        ],),
        className="content",
    )

    return html.Div(children=[navbar, content])

##################################################
#######       CALLBACKS DEFINITION        ########
##################################################
 
 
@dash.callback(
    Output("url", "pathname",allow_duplicate=True),
    Input("boton-ver-contratos", "n_clicks"),
    State("login-status", "data"),
    prevent_initial_call = True
)
def get_view_see_contract(n_clicks, login_status):
    
    if(not validate_login_status(login_status)):
        return "/"
 
    if n_clicks is None or n_clicks == 0:
        return dash.no_update
 
    return "/gestion/contratos"
 
 
@dash.callback(
    Output("url", "pathname",allow_duplicate=True),
    Input("boton-consultar-avisos", "n_clicks"),
    State("login-status", "data"),
    prevent_initial_call = True
)
def get_view_see_contract(n_clicks, login_status):
    
    if(not validate_login_status(login_status)):
        return "/"
 
    if n_clicks is None or n_clicks == 0:
        return dash.no_update
 
    return "/informes"
 
 

 
@dash.callback(
    Output("modal-first-step-number", "className", allow_duplicate= True),
    Output("modal-first-step-span", "className", allow_duplicate= True),
    Output("modal-first-step-label","className", allow_duplicate= True),
    Output("modal-second-step-label","className", allow_duplicate= True),
    Output("dropdown-type-file","className", allow_duplicate= True),
    Output("div-second-step-upload-file", "style", allow_duplicate= True),
    Output("div-button-upload-file", "style", allow_duplicate= True),
    Output("div-status-file-preloaded", "children", allow_duplicate= True),
    Output("div-status-file-preloaded", "className", allow_duplicate= True),
    Output("div-status-file-preloaded", "style", allow_duplicate= True),
    Input("dropdown-type-file", "value"),
    prevent_initial_call = True
)
def allow_second_step(value):
    
    if value == None:
        return dash.no_update
 
    return (
        "span-number-past-step",
        "span-text-past-step",
        "label-past-step",
        "span-text-current-step",
        "dropdown-base dropdown-past-step",
        {"display": "block"},
        {"display": "none"},
        [],
        "",
        {"display": "none"},
    )
 
 
@dash.callback(
    Output("div-button-upload-file", "style", allow_duplicate=True),
    Output("div-status-file-preloaded", "children", allow_duplicate=True),
    Output("div-status-file-preloaded", "className", allow_duplicate=True),
    Output("div-status-file-preloaded", "style", allow_duplicate=True),
    Input("upload-file-sftp", "contents"),
    Input("upload-file-sftp", "filename"),
    prevent_initial_call=True,
)
def store_file_load(contents, filename):
    if contents is None:
        return None
 
    try:
        clear_folder_temp_files()
        _, content_string = contents.split(',')
        decoded = base64.b64decode(content_string) 
        file_path = os.path.join(CONS_TEMP_FOLDER, filename)
 
        with open(file_path, "wb") as f:
            f.write(decoded)
 
    except Exception as e:
        current_app.logger.error("error:", e)
        return (
            {"display": "None"},
            "Error en la carga del fichero ",
            "",
            {"display": "none"},
        )
 
    message = f"Fichero {filename} cargado en memoria"
    return (
        {"display": "block"},
        message,
        "message-success-file-load upload-file-text",
        {"display": "block"},
    )
 
 
@dash.callback(
    Output("login-status", "data", allow_duplicate=True),
    Input("url", "search"), 
    prevent_initial_call=True
)
def update_login_status_after_sso(search):
    """Actualizar login-status después de SSO exitoso"""
 
    if search and "sso_success=true" in search:
        current_app.logger.info("SSO SUCCESS detectado, actualizando login-status")
 
        # Verificar con middleware Flask
        user = "User"
 
        if user:
            login_status = {
                "authenticated": True,
                "username": user.get("username"),
                "email": user.get("email"),
                "name": user.get("display_name"),
                "sso_success": True,
                "roles": user.get("roles", []),
            } 
 
            current_app.logger.info(f"Login-status actualizado: {user.get('username')}")
            return login_status
        else:
            current_app.logger.info("Middleware no encontró usuario después de SSO")
 
    return dash.no_update
 
 
@dash.callback(
    Output("download-file", "data"),
    Input("btn-descargar-cirbe", "n_clicks"),
    prevent_initial_call=True
)
def download(n_clicks):
    try:
        ctx = callback_context
        if not ctx.triggered:
            return dash.no_update
 
        triggered_id = ctx.triggered[0]["prop_id"].split(".")[0]
        _audit("boton descargar cirbe", n_clicks=n_clicks)
 
        if triggered_id != "btn-descargar-cirbe" or not n_clicks:
            current_app.logger.info("NO se cumplen condiciones para continuar")
            return dash.no_update
 
        current_app.logger.info("Inicia proceso de descarga desde S3")
        s3_object = S3Client()
        folder_name = "OUT/SGR"
        files = s3_object.list_files_in_folder(folder_name=folder_name)
        current_app.logger.info(f"Archivos encontrados: {files}")
 
        pattern_CIRBE = re.compile(r".*_CIRBE\.csv$")
        pattern_interveners = re.compile(r".*_INTERVINIENTES\.csv$")
        pattern_loans = re.compile(r".*_PRESTAMOS\.csv$")
 
       
        csvs_CIRBE = [f for f in files if pattern_CIRBE.match(f)]
        csvs_loans = [f for f in files if pattern_loans.match(f)]
        csvs_interveners = [f for f in files if pattern_interveners.match(f)]
 
        if (not csvs_CIRBE) or (not csvs_loans) or (not csvs_interveners):
            current_app.logger.info(f"No se encontraron archivos que coincidan con alguno de los patrones. Ficheros encontrados: {csvs_CIRBE +csvs_loans + csvs_interveners }")
            return dash.no_update
       
 
        # Keep the last foreach since has the newest date
        files_to_export = [csvs_CIRBE[-1],csvs_loans[-1], csvs_interveners[-1] ]
 
        current_app.logger.info(f"Archivos a exportar: {files_to_export}")
 
        zip_buffer = io.BytesIO()
 
        with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zf:
 
            for file_path in files_to_export:
                file_name = file_path.split("/")[-1]
 
                current_app.logger.info(f"Descargando archivo: {file_name}")
 
                buffer = s3_object.download_file_from_s3_into_memory(
                    folder_name=folder_name,
                    file_name=file_name
                )
 
                zf.writestr(file_name, buffer.getvalue())
 
        zip_buffer.seek(0)
 
        current_app.logger.info("ZIP con reportings generado correctamente")
 
        return dcc.send_bytes(
            zip_buffer.getvalue(),
            filename="reportings.zip"
        )
 
    except Exception as e:
        current_app.logger.error(
            f"Error en callback de descarga de reportings regulatorios: {str(e)}"
        )
        raise dash.no_update
 
 
 
 
@dash.callback(
    Output("modal-resultado-operacion-inicio", "is_open", allow_duplicate=True),
    Output("modal-resultado-operacion-inicio-titulo", "children", allow_duplicate=True),
    Output("modal-resultado-operacion-inicio-body", "children", allow_duplicate=True),
    Output("icon-result-inicio-modal", "className", allow_duplicate=True),
    Input("btn-refrescar-informes", "n_clicks"),
    prevent_initial_call=True,
)
def actualizar_alertas_e_informes(n_clicks_informes): 
    """Callback to refresh reports and show operation result in a modal."""

    ctx = callback_context  
    if not ctx.triggered:
        raise dash.exceptions.PreventUpdate 
    _audit("boton refrescar alertas e informes", n_clicks=n_clicks_informes)

    triggered_id = ctx.triggered[0]["prop_id"].split(".")[0]
    if triggered_id != "btn-refrescar-informes" or not n_clicks_informes:
        raise dash.exceptions.PreventUpdate
 
    endpoint_informes = "run-call-procedure-etl"
    name_method = "refrescar informes"

    try:
        result = trigger_process(endpoint=endpoint_informes)

        if result.get("success"):
            message = "¡Operación exitosa!"
            return True, HEADERS_MSG["success"], message, CLASS_ICON_HEADER["success"]

        message = f"Llamada a {name_method} fallida: {result.get('msg', 'Error desconocido')}"
        return True, HEADERS_MSG["fail"], message, CLASS_ICON_HEADER["fail"]

    except (ConnectionError, Timeout, RequestException) as e:
        error_type = type(e).__name__
        current_app.logger.error(f"Error en la petición del procedimiento almacenado: {error_type} - {str(e)}")
        message = f"Error en la petición del procedimiento almacenado: {str(e)}"
        return True, HEADERS_MSG["fail"], message, CLASS_ICON_HEADER["fail"]

    except Exception as e:
        current_app.logger.error(f"Error inesperado en la petición: {str(e)}")
        message = "Otro error en la petición del procedimiento almacenado"
        return True, HEADERS_MSG["fail"], message, CLASS_ICON_HEADER["fail"]
    


 
@dash.callback(
    Output("modal-resultado-operacion-inicio", "is_open", allow_duplicate=True),
    Output("modal-resultado-operacion-inicio-titulo", "children", allow_duplicate=True),
    Output("modal-resultado-operacion-inicio-body", "children", allow_duplicate=True),
    Output("icon-result-inicio-modal", "className", allow_duplicate=True),
    Input("btn-lanzar-pl-historica", "n_clicks"),
    prevent_initial_call=True,
)
def actualizar_informes_históricos(n_clicks_informes_his): 
    """Callback to refresh reports and show operation result in a modal."""

    ctx = callback_context  
    if not ctx.triggered:
        raise dash.exceptions.PreventUpdate 
    _audit("boton refrescar alertas e informes historicos", n_clicks=n_clicks_informes_his)

    triggered_id = ctx.triggered[0]["prop_id"].split(".")[0]
    if triggered_id != "btn-lanzar-pl-historica" or not n_clicks_informes_his:
        raise dash.exceptions.PreventUpdate
 
    endpoint_informes = "run-historical-procedure"
    name_method = "refrescar informes históricos"

    try:
        result = trigger_process(endpoint=endpoint_informes)

        if result.get("success"):
            message = "¡Operación exitosa!"
            return True, HEADERS_MSG["success"], message, CLASS_ICON_HEADER["success"]

        message = f"Llamada a {name_method} fallida: {result.get('msg', 'Error desconocido')}"
        return True, HEADERS_MSG["fail"], message, CLASS_ICON_HEADER["fail"]

    except (ConnectionError, Timeout, RequestException) as e:
        error_type = type(e).__name__
        current_app.logger.error(f"Error en la petición del procedimiento histórico almacenado: {error_type} - {str(e)}")
        message = f"Error en la petición del procedimiento histórico almacenado: {str(e)}"
        return True, HEADERS_MSG["fail"], message, CLASS_ICON_HEADER["fail"]

    except Exception as e:
        current_app.logger.error(f"Error inesperado en la petición de la PL histórica: {str(e)}")
        message = "Otro error en la petición del procedimiento histórico almacenado"
        return True, HEADERS_MSG["fail"], message, CLASS_ICON_HEADER["fail"]

def get_modal_cargar_ficheros():
    return dbc.Modal([
        dbc.ModalHeader(html.Strong("Confirmar carga")),
        dbc.ModalBody("¿Estás seguro de que quieres cargar ficheros?"),
        dbc.ModalFooter([
            dbc.Button("No", id="btn-cancelar-carga-ficheros", color="secondary", className="me-2"),
            dbc.Button("Sí", id="btn-confirmar-carga-ficheros", color="primary"),
        ])
    ], id="modal-confirmar-carga-ficheros", centered=True, is_open=True)
 

@dash.callback(
    Output("contenedor-modal-cargar-ficheros", "children"),
    Input("btn-file-load-sgr-pwc", "n_clicks"), 
    prevent_initial_call=True,
)
def pedir_confirmacion_carga_ficheros(n_clicks):
    if not can_edit():
        return dash.no_update
    if n_clicks:
        return get_modal_cargar_ficheros()
    return dash.no_update
# Callback para cerrar el modal de cargar ficheros
@dash.callback(
    Output("contenedor-modal-cargar-ficheros", "children", allow_duplicate=True),
    Input("btn-cancelar-carga-ficheros", "n_clicks"),
    Input("btn-confirmar-carga-ficheros", "n_clicks"),
    prevent_initial_call=True
)
def cerrar_modal_carga_ficheros(n_cancelar, n_confirmar):
    if n_cancelar or n_confirmar:
        return []
    raise dash.exceptions.PreventUpdate

  
@dash.callback(
    Output("modal-resultado-operacion-inicio", "is_open", allow_duplicate=True),
    Output("modal-resultado-operacion-inicio-titulo", "children", allow_duplicate=True),
    Output("modal-resultado-operacion-inicio-body", "children", allow_duplicate=True),
    Output("icon-result-inicio-modal", "className", allow_duplicate=True), 
    Input("btn-confirmar-carga-ficheros", "n_clicks"),
    prevent_initial_call=True
)
def cargar_ficheros(n_fichero):

    ctx = callback_context 
 
    if not ctx.triggered or n_fichero is None or n_fichero == 0 :
        raise dash.exceptions.PreventUpdate
    
    _audit("boton cargar ficheros", n_clicks=n_fichero)
    if not can_edit():
        return True, HEADERS_MSG["fail"], "No tienes permisos para cargar ficheros.", CLASS_ICON_HEADER["fail"] 
    
    try:
        endpoint_carga_sgr = "run-file-extraction-sgr"
        endpoint_carga_pwc = "run-file-extraction-pwc"
        result = trigger_process(endpoint = endpoint_carga_sgr)
 
        if("success" in result and result["success"]):

            result = trigger_process(endpoint = endpoint_carga_pwc)
            message = "Procesos de carga PWC y SGR inicializados"
            return True, HEADERS_MSG["success"], message, CLASS_ICON_HEADER["success"] 
 
        else:
            message = f"Error en procedimeinto de carga SGR: {result['msg']}"
            return True, HEADERS_MSG["fail"], message, CLASS_ICON_HEADER["fail"] 
  
    except Exception as e :
        message = f"Error en la llamada al procedimiento de carga manual: {e}"
        return True, HEADERS_MSG["fail"], message, CLASS_ICON_HEADER["fail"] 
    
@dash.callback(
    Output("status-file-load", "children"),
    Input("url", "pathname"),
    prevent_initial_call=False,
)
def mostrar_fecha_ultima_carga(_):

    feature_flag_name = "is_file_load_executing_sgr"

    try:
        flag = (
            db.session.query(FeatureFlag)
            .filter(FeatureFlag.name == feature_flag_name)
            .one_or_none()
        )

        if not flag:
            return ""

        flag_updated_date = flag.updated_at.strftime("%d/%m/%Y %H:%M:%S")
        flag_value = flag.value

        if flag_value == "TRUE":
            return f"Carga en ejecución desde el {flag_updated_date}"

        elif flag_value == "FALSE":
            return f"Última carga ejecutada el {flag_updated_date}"

        return ""
    
    except Exception as e:
        current_app.logger.error(
            "Error mostrando fecha de última carga: %s\n%s", 
            e, traceback.format_exc()
        )
        db.session.rollback()
        return "No se pudo obtener el estado de la carga"
    
@dash.callback(
    Output("status-ejecucion-historificacion", "children"),
    Input("url", "pathname"),
    prevent_initial_call=False,
)
def mostrar_fecha_ultima_historificacion(_):

    feature_flag_name = "is_historify_executing"

    try:
        flag = (
            db.session.query(FeatureFlag)
            .filter(FeatureFlag.name == feature_flag_name)
            .one_or_none()
        )

        if not flag:
            return ""

        flag_updated_date = flag.updated_at.strftime("%d/%m/%Y %H:%M:%S")
        flag_value = flag.value

        if flag_value == "TRUE":
            return f"Historificación en ejecución (desde {flag_updated_date})"

        elif flag_value == "FALSE":
            return f"Última historificación el {flag_updated_date}"

        return ""
    
    except Exception as e:
        current_app.logger.error(
            "Error mostrando fecha de última historificación: %s\n%s", 
            e, traceback.format_exc()
        )
        db.session.rollback()
        return "No se pudo obtener el estado de la historificación"
    
 
@dash.callback(
    Output("contenedor-fecha-ultimo-refresco", "children"),
    Input("url", "pathname"),
    prevent_initial_call=False,
)
def mostrar_fechas_ultima_actualizacion(_):

    try:
        feature_flag_name = "is_pl_executing"
        flag = (db.session.query(FeatureFlag)
                        .filter(FeatureFlag.name == feature_flag_name).one_or_none())
        flag_updated_date = flag.updated_at.strftime("%d/%m/%Y %H:%M")
        flag_value = flag.value

        return_string = "" 
        if flag_value == "TRUE":
            return_string = "Actualizando informes"
        elif flag_value == "FALSE":
            return_string = f"Última actualización el {flag_updated_date}"

        return return_string
    
    except Exception as e:
        current_app.logger.error(
            "Error cargando fecha de actualizacion: %s\n%s", 
            e, traceback.format_exc()
        )
        db.session.rollback()
        return ""

@dash.callback(
    Output("status-upload-reprecios", "children"),
    Input("upload-reprecios", "contents"),
    State("upload-reprecios", "filename"),
    prevent_initial_call=False,
)
def importar_reprecios(input_content, filename):
    ctx = callback_context  
    if not ctx.triggered:
        raise dash.exceptions.PreventUpdate
 
    triggered_id = ctx.triggered[0]["prop_id"].split(".")[0]

    if triggered_id == "upload-reprecios":
        _audit("importar reprecios")

        if not can_edit():
            return html.P("No tienes permisos para importar reprecios.", className="text-danger")

        _, content_string = input_content.split(",")
        decoded = base64.b64decode(content_string)

        df = pd.read_excel(io.BytesIO(decoded))
        rename_map = {
            "Fecha de referencia": "reference_date",
            "Curva de referencia": "reference_index",
            "Tipo de interes": "value_of_interest_rate",
        }

        df = df.rename(columns=rename_map)

        ##### Validación
        try:
            validate_reprecios(df)

            datos_repricing_contratos = get_repricing_dates_by_reference()
   
            pares_en_contratos = {(d["next_repricing_date"], d["reference_index"]) for d in datos_repricing_contratos}
            pares_en_df = set(zip(df["reference_date"], df["reference_index"]))

            set_contractos_normalizado = pares_en_contratos
            set_df_normalizado = {(ts.date(), ref) for ts, ref in pares_en_df}

            datos_faltantes = set_contractos_normalizado - set_df_normalizado
            
            hoy = date.today()
            datos_faltantes = {(fecha, ref) for fecha, ref in datos_faltantes if fecha <= hoy}

            if datos_faltantes:
                lista_faltantes = [
                    {"Fecha de referencia": fecha.strftime("%Y-%m-%d"), "Curva de referencia": indice}
                    for fecha, indice in sorted(datos_faltantes)
                ]

                tabla_faltantes = dash_table.DataTable(
                    data=lista_faltantes,
                    columns=[
                        {"name": "Fecha de referencia", "id": "Fecha de referencia"},
                        {"name": "Curva de referencia", "id": "Curva de referencia"}
                    ],
                    style_cell={"textAlign": "left", "padding": "5px", "minWidth": "150px", "width": "200px"},
                    style_header={"fontWeight": 600, "backgroundColor": "var(--surface-sunken)"},
                    style_table={"overflowX": "auto", "maxHeight": "400px", "overflowY": "auto"},
                    page_action="none",
                )

                return dbc.Modal(
                    [
                        dbc.ModalHeader("Datos faltantes en la plantilla"),
                        dbc.ModalBody(tabla_faltantes),
                        dbc.ModalFooter(
                        ),
                    ],
                    id="modal-faltantes",
                    is_open=True, 
                    size="xl",    
                )
            
        except ErrorValidacionReprecios as e:
            return html.P(e.message, className="text-danger")
        
        ###### Carga reprecios en BBDD

        existing = db.session.query(
            RepricingPrmtr.reference_date,
            RepricingPrmtr.reference_index
        ).all()
        existing_set = set((d, idx) for d, idx in existing)

        # Convertir la columna reference_date a date si viene como Timestamp de pandas
        insert_dict = [
            row for row in df.to_dict(orient="records")
            if (pd.to_datetime(row["reference_date"]).date(), row["reference_index"]) not in existing_set
        ]
        
        mensaje = ""
        import_ok = False

        try:
            if insert_dict:
                stmt = insert(RepricingPrmtr).values(insert_dict)
                db.session.execute(stmt)
                db.session.commit()
                mensaje = "Datos importados correctamente"
            else:
                mensaje = "Datos actualizados"
            import_ok = True
        except Exception as e:
            db.session.rollback()
            current_app.logger.error("Error guardando en base de datos:", e)
            mensaje = "Error al guardar los datos"

        if import_ok:
            try:

                db.session.execute(text(f"CALL {os.getenv('DB_SCHEMA')}.run_closing_process();"))
                db.session.execute(text(f"CALL {os.getenv('DB_SCHEMA')}.update_contract_dates();"))
                db.session.commit()

                mensaje = "Fechas de reprcio y tipos actualizados"

            except Exception as e:
                
                db.session.rollback()
                mensaje = "Actualización de reprecios no realizada"
                current_app.logger.error("Error ejecutando procedimiento almacenado:", e)
                
        return html.P(mensaje, className="text-success" if import_ok else "text-danger")
 
    else:
        try:
            db.session.rollback()
        except Exception as e:
            raise dash.exceptions.PreventUpdate
        raise dash.exceptions.PreventUpdate


@dash.callback(
    Output("modal-resultado-operacion-inicio", "is_open", allow_duplicate=True),
    Output("modal-resultado-operacion-inicio-titulo", "children", allow_duplicate=True),
    Output("modal-resultado-operacion-inicio-body", "children", allow_duplicate=True),
    Output("icon-result-inicio-modal", "className", allow_duplicate=True),
    Input("upload-garantias-externas", "contents"),
    State("upload-garantias-externas", "filename"),
    State("upload-garantias-externas", "last_modified"),
    prevent_initial_call=True
)
def upload_garantias_externas(input_content, x, y): 

    ctx = callback_context 
    if not ctx.triggered:
        raise dash.exceptions.PreventUpdate

    triggered_id = ctx.triggered[0]["prop_id"].split(".")[0]

    if triggered_id == "upload-garantias-externas":

        _audit("cargar garantías externas", filename=x, last_modified=y)
        if not can_edit():
            return True, HEADERS_MSG["fail"], "No tienes permisos para importar garantías externas.", CLASS_ICON_HEADER["fail"]
        
        current_app.logger.info("Executing upload guaranteees procedure")
        _, content_string = input_content.split(",")
        decoded = base64.b64decode(content_string)
        zip_str = io.BytesIO(decoded)
        
        zipfile = ZipFile(zip_str, 'r')

        file_list = zipfile.namelist()

        master_pattern = re.compile(r'^.+[\\/]\d{8}_\s*master.+\.xlsx$')

        lux_pattern = re.compile(r'^(?:.*/)?K\d{5}[^/]+\.XLS$')

        master_file = [f for f in file_list if master_pattern.search(f)]
        lux_file = [f for f in file_list if lux_pattern.match(f)]

        current_app.logger.info(f"File master found: {master_file}" )
        current_app.logger.info(f"Lux files found::{lux_file}")

        if(len(master_file) >  1):
            message = "Error: más de 1 excel maestro encontrado"
            return True, HEADERS_MSG["fail"], message , CLASS_ICON_HEADER["fail"]
        elif(len(master_file) ==  0):
            message = "Error: ningún maestro encontrado"
            return True, HEADERS_MSG["fail"], message , CLASS_ICON_HEADER["fail"]   
        if(len(lux_file) <  1):
            message = "Error: ninguna garantía externa encontrada"
            return True, HEADERS_MSG["fail"], message , CLASS_ICON_HEADER["fail"]

        current_app.logger.info(f"Processing master file for external guarantees {master_file[0]}")
        file = zipfile.read(master_file[0])
        io_file: io.BytesIO = io.BytesIO(file)

        try:
            df_externals ,df_mapping_ficticias, df_relacion_portfolio = load_dfs_from_master(io_file)
                
        except ErrorValidacionGarantiasExternas as e:
            message =  f"Error en el proceso de validación del excel maestro: {e}"
            return True, HEADERS_MSG["fail"], message , CLASS_ICON_HEADER["fail"]

        df_lux = pd.DataFrame()
        filename_pattern = re.compile(r'([^/]+?)\.[^.]+$')

        for f in lux_file:

            try:
                current_app.logger.info(f"Processing external guarantee {f}")
                file = zipfile.read(f)
                io_file = io.BytesIO(file)
                df_lux_aux = pd.read_excel(io_file,sheet_name= "Positions",skiprows= 8)
                fecha_valoracion = pd.read_excel(io_file,sheet_name= "Positions",  header=None).iloc[4, 1]

                df_lux_aux = df_lux_aux.dropna(how="all")
                dtype_map = {
                    "Balance": "float64",
                    "Description": "string",
                    "Currency": "string",
                    "Price\r\n(QC)": "float64",
                    "Valuation + accr.\r\ninterest (EUR) ": "float64",
                    "MCR  (BC)\r\n(holding per.)": "float64",
                    "MCR (QC)\r\n(holding per.)": "float64",
                    "Unrealized P / L\r\nTotal  (BC) (holding per.) ": "float64",
                    "Weight (%)": "float64",
                    "ISIN code": "string",
                    "Security type": "string",
                    "MiFID II": "string",
                }

                df_lux_aux = df_lux_aux.astype(
                    {col: dtype for col, dtype in dtype_map.items() if col in df_lux_aux.columns}
                )
                df_lux_aux.apply(lambda s: s.str.strip() if s.dtype == "string" else s)
                df_lux_aux["Description"] = df_lux_aux["Description"].str.upper()

                filename_without_ext = filename_pattern.search(f).group(1)
                split_filename = filename_without_ext.split("_")[0]
                df_lux_aux["Portfolio"] =  split_filename
                df_lux_aux['Fecha de valoración'] =  fecha_valoracion.strftime('%Y/%m/%d')
                df_lux_aux = df_lux_aux[[df_lux_aux.columns[12],df_lux_aux.columns[9],df_lux_aux.columns[3], df_lux_aux.columns[1],df_lux_aux.columns[0],df_lux_aux.columns[4],df_lux_aux.columns[13]]]
                df_lux = pd.concat([df_lux,df_lux_aux], axis = 0, ignore_index= True)
    
        
            except ErrorValidacionGarantiasExternas as e:
               message = f"Error en el proceso de validación del en la garantia {f}: {e}"
               return True, HEADERS_MSG["fail"], message , CLASS_ICON_HEADER["fail"]
            
        current_app.logger.info("All external files has been preprocessed. Starting final file processing")
        
        try:
            error, df_result = preprocess_external_guarantee_file(df_master = df_externals, 
                                                                  df_externals = df_lux, 
                                                                  df_mapping_ficticias= df_mapping_ficticias,
                                                                  df_relacion_portfolio = df_relacion_portfolio )
            if error:
                current_app.logger.error(f"Error generating external guarantee file: {error}")
                return True, HEADERS_MSG["fail"], error , CLASS_ICON_HEADER["fail"]

            current_app.logger.info(f"Final external collateral file. Total amount of lines = {df_result.shape[0]}")
        
        except Exception as e:
            current_app.logger.error(f"Error processing final external collateral file: {str(e)}")
            message = f"Error en el proceso de proprocesamiento: {e}"
            return True, HEADERS_MSG["fail"], message, CLASS_ICON_HEADER["fail"]

        current_app.logger.info("Storing external guarantee in s3 bucket")

        key = store_external_guarantee_csv(df_result)
        if(key == None):
            current_app.logger.info("Storing of external guarantee in the S3 failed")
            message = f"Error en el almacenamiento del fichero"
            return True, HEADERS_MSG["fail"], message, CLASS_ICON_HEADER["fail"]

        message =  f"Fichero almancenado correctamente"
        return True, HEADERS_MSG["success"], message, CLASS_ICON_HEADER["success"]


 
@dash.callback(
    Output("modal-resultado-operacion-inicio", "is_open", allow_duplicate=True),
    Output("modal-resultado-operacion-inicio-titulo", "children", allow_duplicate=True),
    Output("modal-resultado-operacion-inicio-body", "children", allow_duplicate=True),
    Output("icon-result-inicio-modal", "className", allow_duplicate=True),
    Input("btn-ejecucion-historificacion", "n_clicks"),
    prevent_initial_call=True
)
def ejecutar_historificacion(n_clicks): 

    if(n_clicks is None or n_clicks == 0 ):
        return dash.no_update
    
    if not callback_context.triggered:
        raise dash.exceptions.PreventUpdate
    
    _audit("btn-ejecucion-historificacion", n_clicks=n_clicks)
    if not can_edit():
        return True, HEADERS_MSG["fail"], "No tienes permisos para ejecutar la historificación.", CLASS_ICON_HEADER["fail"]
        
    try:

        trigger_output = trigger_process(endpoint='run-historify-endpoint')

        if trigger_output["success"] == True:
            
            message = f"Petición de historificación realizada correctamente"
            return True, HEADERS_MSG["success"], message, CLASS_ICON_HEADER["success"] 
        
        else:
            message = f"Error en la petición historificación: {trigger_output['msg']}"
            return True, HEADERS_MSG["fail"], message, CLASS_ICON_HEADER["fail"] 
        

    except ConnectionError as e:
        current_app.logger.error(f"Error en la petición de historificación: Connection error while calling historification endpoint: {str(e)}")
        message = f"Error en la petición historificación: error en la conexión"
        return True, HEADERS_MSG["fail"], message, CLASS_ICON_HEADER["fail"]

    except Timeout as e:
        current_app.logger.error(f"Error en la petición de historificación: Timeout while calling historification endpoint. {str(e)}")
        message =f"Error en la petición historificación: timeout en la llamada al backend"
        return True, HEADERS_MSG["fail"], message, CLASS_ICON_HEADER["fail"]

    except RequestException as e:
        current_app.logger.error(f"Error en la petición de historificación: Unexpected HTTP error: {str(e)}")
        message =f"Error en la petición historificación: error en la petición HTTP"
        return True, HEADERS_MSG["fail"], message, CLASS_ICON_HEADER["fail"]

    except Exception as e:
        current_app.logger.error(f"Error en la petición historificación: {e}")
        message =f"Otro error en la petición historificación"
        return True, HEADERS_MSG["fail"], message, CLASS_ICON_HEADER["fail"]  
 

@dash.callback(
    Output("contenedor-estado-desdobles", "children"),
    Output("contenedor-detalle-desdobles", "children"),
    Input("url", "pathname"),
    prevent_initial_call=False
)
def mostrar_estado_desdobles(_): 
    try: 
        q_last_date = text("""
            SELECT MAX(fecha) AS last_fecha
            FROM vm_isin_comparison
            WHERE estado_comparacion IN ('DIFERENTE', 'MATCH')
        """)
        last_fecha = db.session.execute(q_last_date).scalar()

        if not last_fecha: 
            return (
                html.Span(
                    [html.I(className="fa-solid fa-triangle-exclamation text-warning me-2"), "Sin datos de comparación todavía"],
                    className="pill pill--warning",
                ),
                html.Div("No hay registros en vm_isin_comparison para MATCH/DIFERENTE.", className="panel__hint")
            )

        q_status = text("""
            SELECT
                COALESCE(SUM(total_isin_extract), 0) AS total_input,
                COALESCE(SUM(total_extract_agg), 0)  AS total_ms,
                COALESCE(SUM(diferencia), 0)         AS total_diferencia
            FROM vm_isin_comparison
            WHERE fecha = :f
            AND estado_comparacion IN ('DIFERENTE', 'SOLO_REGISTRY', 'MATCH')
        """)
        row = db.session.execute(q_status, {"f": last_fecha}).mappings().first() or {}
        total_input = int(row.get("total_input") or 0)
        total_ms = int(row.get("total_ms") or 0)
        total_diferencia = int(row.get("total_diferencia") or 0)
 
        if isinstance(last_fecha, (datetime.datetime, datetime.date)):
            last_fecha_str = last_fecha.strftime("%d/%m/%Y %H:%M") if isinstance(last_fecha, datetime.datetime) else last_fecha.strftime("%d/%m/%Y")
        else:
            last_fecha_str = str(last_fecha)

        if total_diferencia > 0:
            return (
                html.Span(
                    [html.I(className="fa-solid fa-circle-xmark me-2"), f"Diferencias: {total_diferencia}"],
                    className="pill pill--danger",
                ),
                html.Div(
                    [
                        html.Div(f"Fondos de input: {total_input}"),
                        html.Div(f"Fondos padres (MS): {total_ms}"),
                        html.Div(f"Última comprobación: {last_fecha_str}"),
                    ],
                    className="panel__hint",
                ),
            )
 
        return (
            html.Span(
                [html.I(className="fa-solid fa-circle-check me-2"), "No hay diferencias"],
                className="pill pill--success",
            ),
            html.Div(f"Última comprobación: {last_fecha_str}", className="panel__hint")
        )

    except Exception as e:
        
        current_app.logger.exception("Error leyendo vm_isin_comparison para desdobles: %s", str(e))

        return "", ""
