from dash import dcc, html
from flask import has_request_context, session

from src.layout import CONS_LOGO_LIGHT
from src.components.Chatbot.chatbot import chatbot_widget


# (título de sección, [(nombre, enlace, icono), ...])
CONS_NAV_SECTIONS = [
    (None, [("Inicio", "/inicio", "fas fa-house")]),
    (
        "Gestión",
        [
            ("Contratos", "/gestion/contratos", "fas fa-file-contract"),
            ("Clientes", "/gestion/clientes", "fas fa-user-group"),
            ("Colaterales", "/gestion/colaterales", "fas fa-shield-halved"),
        ],
    ),
    (
        "Admisión",
        [
            ("Solicitudes y admisiones", "/admisiones", "fas fa-clipboard-check"),
            ("Optimizador de Elegibilidad", "/optimizador", "fas fa-wand-magic-sparkles"),
        ],
    ),
    (
        "Análisis",
        [
            ("Informes", "/informes", "fas fa-chart-column"),
            ("Simulador", "/simulador", "fas fa-sliders"),
        ],
    ),
    (
        "Desarrollo de Negocio",
        [
            ("Preconcedido", "/preconcedido", "fa-hand-holding-usd"),
        ],
    ),
]

CONS_ROLE_LABELS = {
    "APP_SGR_ADMIN": "Administración",
    "APP_SGR_FINANZAS": "Finanzas",
    "APP_SGR_RIESGOS": "Riesgos",
}


def get_user_display() -> tuple:
    """Nombre y rol legibles del usuario en sesión."""
    user = session.get("user") if has_request_context() else None
    if not user:
        return "Usuario", "Sin rol asignado"

    roles = user.get("roles") or []
    role = CONS_ROLE_LABELS.get(roles[0], roles[0]) if roles else "Sin rol asignado"
    return user.get("name") or "Usuario", role


def get_initials(name: str) -> str:
    return "".join(word[0] for word in name.split()[:2]).upper() or "?"


def navbar_componente(url=""):
    """Barra lateral y asistente flotante. Lee la sesión, por lo que debe construirse dentro de layout()."""
    return html.Div([_sidebar(url), chatbot_widget()])


def _sidebar(url=""):
    username, role = get_user_display()

    return html.Nav(
        [
            dcc.Link(
                CONS_LOGO_LIGHT,
                href="/inicio",
                className="sidebar__logo",
                title="Ir a inicio",
            ),
            html.Div(get_navbar_links(url), className="sidebar__nav"),
            html.Div(
                [
                    html.Span(get_initials(username), className="sidebar__avatar"),
                    html.Div(
                        [
                            html.Div(username, className="sidebar__name", title=username),
                            html.Div(role, className="sidebar__role"),
                        ],
                        className="sidebar__who",
                    ),
                    html.A(
                        html.I(className="fas fa-right-from-bracket"),
                        href="/logout",
                        className="sidebar__logout",
                        title="Cerrar sesión",
                        **{"aria-label": "Cerrar sesión"},
                    ),
                ],
                className="sidebar__user",
            ),
        ],
        id="navbar",
        className="sidebar",
        **{"aria-label": "Navegación principal"},
    )


def crear_boton_refresh_loading(name):
    name_id = name.lower().replace(" ", "-")

    return dcc.Loading(
        id=f"loading-{name_id}",
        type="dot",
        color="#a3a3a3",
        children=[
            html.Div(
                html.I(className="fas fa-sync-alt"),
                id=f"refresh-{name_id}",
                n_clicks=0,
                className="refresh-button",
                title=f"Refrescar {name}",
            )
        ],
    )


def get_navbar_links(url) -> list:
    """Genera las secciones y enlaces de la barra lateral."""
    elem_navbar = []

    for section, links in CONS_NAV_SECTIONS:
        if section:
            elem_navbar.append(html.Div(section, className="sidebar__section"))

        for name, href, icon in links:
            row = [
                dcc.Link(
                    [html.I(className=icon), html.Span(name)],
                    href=href,
                    className="sidebar__link is-current" if url == href else "sidebar__link",
                )
            ]

            # El refresco va fuera del enlace para que pulsarlo no provoque navegación
            if name == "Informes":
                row.append(html.Div(crear_boton_refresh_loading(name), className="sidebar__action"))

            elem_navbar.append(html.Div(row, className="sidebar__row"))

    return elem_navbar
