from dash import html
import dash
from dash import Input, Output

from src.components.Navbar.navbar import navbar_componente
from flask import current_app

from src.components.Breadcrum.breadcrum import get_breadcrum
from src.components.ui import empty_state, page_header, tabs

from src.services.tableau_service import (
    TableauServiceEndpoints,
    TableauService
)
from dotenv import load_dotenv
import os

load_dotenv()



TARGET_VIEW= "/informes"
dash.register_page(__name__, path=TARGET_VIEW)

breadcrum_names = ["home", "Informes"]
breadcrum_urls = ["/inicio", "/informes" ]

# breadcrum_names = ["home", "Informes", "Colaterales"]
# breadcrum_urls = ["/inicio", "/informes" , "/informes" ]



def layout(**kwargs):
    navbar = navbar_componente(url=TARGET_VIEW)
    content = html.Div(
        [
            page_header(
                "Informes",
                subtitle="Cuadros de mando de riesgos, finanzas y alertas.",
                breadcrumb=get_breadcrum(
                    names_component=breadcrum_names,
                    pathnames=breadcrum_urls,
                    id_name="breadcrum-informes",
                ),
            ),
            tabs(
                "informes-tabs",
                "riesgos-actual",
                [
                    ("Riesgos: actual", "riesgos-actual"),
                    ("Optimizador garantías", "optimizador-gar"),
                    ("Finanzas", "finanzas"),
                    ("Alertas", "alertas"),
                ],
            ),
            html.Div(id="informes-content"),
        ],
        className="content",
    )

    return html.Div(children=[navbar, content])

@dash.callback(
    Output("informes-content", "children"),
    # Output("btn-imprimir-informe", "href"),
    Input("informes-tabs", "value")

)
def update_content_(value_tab):

    pbi_urls = {
        "riesgos-actual": os.getenv("PBI_RIESGOS_URL"),
        "finanzas": os.getenv("PBI_FINANZAS_URL"),
        "optimizador-gar": os.getenv("PBI_OPT_GARANTIAS_URL"),
        "alertas": os.getenv("PBI_ALERTAS_URL"),
    }
    pbi_url = pbi_urls.get(value_tab)

    if not pbi_url:
        return empty_state(
            "No se ha podido cargar el informe. Inténtalo de nuevo en unos minutos.",
            icon="fas fa-triangle-exclamation",
        )
    
    return html.Div(
        html.Iframe(
            src=pbi_url,
            style={"width": "100%", "height": "900px", "border": "none"},
            sandbox="allow-scripts allow-same-origin allow-forms allow-popups"
        ),
        className="div-subpage-tabs"
    ),
# @dash.callback(
#     Output("informes-content", "children"),
#     Input("informes-tabs", "value")

# )
# def update_content_(value_tab):

#     target_endpoint = TableauServiceEndpoints.URL_RIESGOS_ACTUAL if value_tab == "riesgos-actual" else \
#         TableauServiceEndpoints.URL_RIESGOS_HISTORICO if value_tab == "riesgos-historicos" else \
#         TableauServiceEndpoints.URL_FINANZAS if value_tab == "finanzas" else TableauServiceEndpoints.URL_ALERTAS if value_tab == "alertas" else None
    
#     if(target_endpoint == None):
#         return dash.no_update
    
#     try:
#         content = TableauService().serve_layout(target_endpoint)
#     except Exception:
#         current_app.logger.exception("No se ha podido cargar el informe %s", value_tab)
#         return empty_state(
#             "No se ha podido cargar el informe. Inténtalo de nuevo en unos minutos.",
#             icon="fas fa-triangle-exclamation",
#         )

#     result = html.Div(content, className="div-subpage-tabs")

#     return result
    
