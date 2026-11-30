from dash import html, dcc, dash_table, callback, Input, Output
import dash
import dash_bootstrap_components as dbc
import json
from sqlalchemy import inspect
from flask import current_app

import dash_bootstrap_components as dbc
from src.components.Navbar.navbar import navbar_componente

from src.models.repository.client_repository import ClientRepository 

from src.extensions import db
from sqlalchemy import text
import pandas as pd

# Path for this page
TARGET_VIEW = "/auxiliar"
dash.register_page(__name__, path=TARGET_VIEW)

# Navbar

PAGE_SIZE = 10

def get_tables_by_schema():
    """Return JSON of all schemas and their tables."""
    with current_app.app_context():
        inspector = inspect(db.engine)

        schemas_tables = {}
        with db.engine.connect() as connection:
            result = connection.execute(
                text("SELECT schema_name FROM information_schema.schemata "
                     "WHERE schema_name NOT IN ('pg_catalog','information_schema');")
            )
            schemas = result.fetchall()

            for schema in schemas:
                schema_name = schema[0]
                tables = inspector.get_table_names(schema=schema_name)
                schemas_tables[schema_name] = tables

        formatted_json = json.dumps(schemas_tables, indent=4)
        return formatted_json
    

def make_paginator(component_id: str, total_pages: int = 1, current_page: int = 1):
    """
    Genera un componente paginador estilizado con Bootstrap.
    
    Args:
        component_id (str): prefijo único para los IDs de este paginador.
        total_pages (int): número total de páginas.
        current_page (int): página inicial seleccionada.
    
    Returns:
        dbc.Pagination: Componente de paginación listo para usar.
    """
    return html.Div(
        [
            dbc.Pagination(
                id=f"{component_id}",
                max_value=total_pages,
                fully_expanded=False,   
                active_page=current_page,
                size="md",              # sm | md | lg
                className="justify-content-center my-3 pagination-component"
            ),
        ],
        style={"width": "100%"}
    )

def layout():
    
    repo = ClientRepository(session=db.session)
    clients_page = repo.find_clients_paginated(page_size=PAGE_SIZE, offset=0)
    data = [
        {
            "id": client.id,
            "code": client.code,
            "name": client.client_name,
            "document_type": doc_type.name
        }
        for client, doc_type in clients_page
    ]
    df_clients = pd.DataFrame(data)

    return html.Div(
        children=[
            navbar_componente(url=TARGET_VIEW),
            html.Div([
                html.H3("Componente paginación"),
                
                dash_table.DataTable(
                    id="clients-table",
                    columns=[{"name": c, "id": c} for c in df_clients.columns],
                    data=df_clients.to_dict("records"),
                    page_action="none",  
                    style_table={"overflowX": "auto"},
                ),

                make_paginator(component_id="ejemplo-paginador", total_pages=20, current_page=1),
                
                html.H3("Database Schemas and Tables"),
                html.Pre(get_tables_by_schema(), style={"backgroundColor": "#f8f9fa", "padding": "10px"})
            ], className="content")
        ]
    )

