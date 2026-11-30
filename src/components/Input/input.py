from typing import Literal

from dash import dcc, html

CONS_ICONS_TYPE = {
    "search": "fas fa-magnifying-glass",
}


def get_input(placeholder: str, id: str, type_var: Literal["text", "number"], type_style: Literal["search"]):
    return html.Div(
        children=[
            dcc.Input(id=id, type=type_var, placeholder=placeholder, debounce=True),
            html.Span(html.I(className=CONS_ICONS_TYPE[type_style]), className="search-button"),
        ],
        className="search-container",
    )
