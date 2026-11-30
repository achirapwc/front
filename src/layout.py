from dash import dcc, html, page_container

import os

# CONST
CONS_LOGO_LIGHT = html.Img(src="/assets/logo-light.png", alt="PwC · SGR")



def get_initial_layout(app):
    app._favicon = os.path.join(os.path.dirname(os.path.abspath(__file__)), "src", "assets", "favicon.ico")
    app.layout = html.Div([
        dcc.Location(id="url", refresh=True),
        dcc.Store(id="login-status", data={"authenticated": False}, storage_type="session"),
        dcc.Store(id="config", data={}, storage_type="session"),
        dcc.Store(id='store-colaterales-actualizados', storage_type='session'),
        dcc.Store(id='store-clientes', storage_type="session"),
        dcc.Store(id='cliente-actualizado', storage_type="session"), 
        dcc.Store(id='actualizar-tab-cliente', storage_type="session"),
        dcc.Store(id="modo-formulario", data="nuevo", storage_type="session"),
        dcc.Store(id="store-selected-rows-simulacion", data={"Fondos": [], "Bonos": [], "Acciones": []}, storage_type="session"),
        dcc.Store(id="data-dropdowns-options",data = {} ,storage_type='session'),
        dcc.Store(id="store-selection-initial-option", storage_type='session'),
        dcc.Store(id="modo-formulario-interviniente"),
        dcc.Store(id="modo-formulario-collateral"),
        dcc.Store(id="store-delete-intervinientes"), 
        dcc.Download(id="download-file"),
        # Historial y estado (abierto/cerrado) del asistente: sobrevive a la navegación entre páginas
        dcc.Store(id="chat-store", data={"open": False, "messages": []}, storage_type="session"),
        
        
        dcc.Interval(
            id="keepalive-interval",
            interval=2 * 60 * 1000,  
            n_intervals=0,
        ),
        html.Div(id="keepalive-dummy", style={"display": "none"}),

        page_container
    ])

    return