from dash import html
from typing import Literal
from dash import html, dcc, dash_table, Input, Output, State
import dash_bootstrap_components as dbc

def get_paginator(component_id: str, total_pages: int = 1, current_page: int = 1, size: Literal["small","medium","large"] = "medium"):

    return html.Div(
        [
            dbc.Pagination(
                id=f"{component_id}",
                max_value=total_pages,
                fully_expanded=False,   
                active_page=current_page,
                size="md" if size == "medium" else "lg" if size =="large" else "sm",              # sm | md | lg
                className="justify-content-center my-3 pagination-component"
            ),
        ],
        style={"width": "100%"}
    )