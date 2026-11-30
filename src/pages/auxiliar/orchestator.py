from dash import html, dcc, dash_table, callback, Input, Output
import dash
import dash_bootstrap_components as dbc
import json
from sqlalchemy import inspect
from flask import current_app
import requests

import dash_bootstrap_components as dbc
from src.components.Navbar.navbar import navbar_componente


from src.extensions import db
from sqlalchemy import text
import pandas as pd

# Path for this page
TARGET_VIEW = "/orchestator"
dash.register_page(__name__, path=TARGET_VIEW)

# Navbar




def layout(**kwargs):

    backend_base = current_app.config.get("BACKEND_API_URL", None)
    backend_url = f"{backend_base}/run-file-extraction"

    result_orchestrator = None

    try:
        current_app.logger.info(f"Sending GET request to backend: {backend_url}")
        response = requests.get(backend_url, timeout=10)
        response.raise_for_status()

        result_orchestrator = response.json()
        current_app.logger.info("Received response from backend")
        current_app.logger.debug(f"Backend response JSON: {result_orchestrator}")

    except requests.RequestException as e:
        current_app.current_app.logger.error(f"Backend request failed: {e}")
        result_orchestrator = {"error": str(e)}

    return html.Div(
        children=[
            navbar_componente(url=TARGET_VIEW),
            html.Div([
                html.H3("Resultado lanzamiento del orquestador"),
                html.Pre(
                    json.dumps(result_orchestrator, indent=2),  
                    style={"whiteSpace": "pre-wrap", "wordBreak": "break-word"}
                )
            ], className="content")
        ]
    )