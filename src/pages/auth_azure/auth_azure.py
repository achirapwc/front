import dash_bootstrap_components as dbc
import dash
from dash import html, Input, Output, callback, State
from flask import session, current_app

from src.layout import CONS_LOGO_LIGHT


TARGET_VIEW = "/"
 
dash.register_page(__name__, path=TARGET_VIEW)



# ==================== CALLBACKS ====================
 

@callback(
    Output("url", "href", allow_duplicate=True),
    Input("azure-login-btn", "n_clicks"),
    State("url", "href"),
    prevent_initial_call=True
)
def handle_azure_login(n_clicks, url):
    """Manejar clic en botón de login"""

    current_app.logger.info("Accessing handle azure login endpoint")
    if not n_clicks or n_clicks == 0 :
        return  dash.no_update
    
    session["base_url"] = url
    current_app.logger.info(f"Clicked login in url {url}")
    current_app.logger.info(f"Current session is {session}")
    return "/login" if not(current_app.config.get("SKIP_SSO",False)) else "/inicio"


# Se resuelve en el navegador: antes de iniciar sesión el servidor rechaza los callbacks no públicos
dash.clientside_callback(
    "function(nClicks, isOpen) { return nClicks ? !isOpen : isOpen; }",
    Output("help-collapse", "is_open"),
    Input("help-toggle", "n_clicks"),
    State("help-collapse", "is_open"),
    prevent_initial_call=True,
)


def layout():

    layout = html.Main(
        [
            html.Aside(
                [
                    html.Div(CONS_LOGO_LIGHT, className="login__logo"),
                    html.H1("Gestión de préstamos colateralizados", className="login__claim"),
                    html.Ul(
                        [
                            html.Li("Contratos y clientes"),
                            html.Li("Colaterales y garantías"),
                            html.Li("Simulación de carteras"),
                        ],
                        className="login__facts",
                    ),
                ],
                className="login__brand",
            ),
            html.Section(
                html.Div(
                    [
                        html.Div(id="current-url", style={"display": "none"}),
                        html.H2("Te damos la bienvenida", className="login__title"),
                        html.P(
                            "Accede con tu cuenta corporativa de Microsoft.",
                            className="login__lead",
                        ),
                        dbc.Button(
                            [html.I(className="fab fa-microsoft"), "Iniciar sesión"],
                            id="azure-login-btn",
                            color="primary",
                        ),
                        html.Div(id="azure-login-message", className="text-center"),
                        html.Div(
                            [
                                dbc.Button(
                                    "¿Necesitas ayuda?",
                                    id="help-toggle",
                                    color="link",
                                    size="sm",
                                ),
                                dbc.Collapse(
                                    html.Ul(
                                        [
                                            html.Li("Usa tus credenciales corporativas."),
                                            html.Li("El acceso se gestiona con Azure AD."),
                                            html.Li("Si tienes problemas, contacta con IT."),
                                        ]
                                    ),
                                    id="help-collapse",
                                    is_open=False,
                                ),
                            ],
                            className="login__help",
                        ),
                    ],
                    className="login__form",
                ),
                className="login__panel",
            ),
            dbc.Modal(
                [
                    dbc.ModalHeader(dbc.ModalTitle("Error de autenticación")),
                    dbc.ModalBody(id="error-modal-body"),
                    dbc.ModalFooter(
                        [
                            dbc.Button("Cerrar", id="close-error-modal", color="secondary"),
                            dbc.Button("Intentar de nuevo", id="retry-login", color="primary"),
                        ]
                    ),
                ],
                id="azure-error-modal",
                is_open=False,
            ),
        ],
        className="login",
    )

    return layout
