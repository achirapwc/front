"""

File that contains callbacks that are shared among multiple views, like navbar ones


"""


from dash import html, Input, Output, State
import dash
from dash import callback_context
from src.utils.utils import modify_href
from src.services.api_refresh import api_refresh
from flask import current_app

import json

dash.register_page(__name__, path="/common_callbacks")
layout = html.Div(children=[])

#callback de hacer girar el botón y accionar la API del back
@dash.callback(
    [Output('loading-informes', 'children'),
     Output('loading-avisos', 'children')],
    [Input('refresh-informes', 'n_clicks'),
     Input('refresh-avisos', 'n_clicks')],
    prevent_initial_call=True
)
def handle_refresh_buttons(refresh_informes, refresh_avisos):
    ctx = dash.callback_context
    
    if not ctx.triggered:
        return dash.no_update, dash.no_update, ""
    
    button_id = ctx.triggered[0]['prop_id'].split('.')[0]
    
    # Recrear botón con tu theme
    def create_themed_refresh_button(name_lower, display_name):
        return html.Div([
            html.I(className="fas fa-sync-alt")
        ],
        id=f"refresh-{name_lower}",
        n_clicks=0,
        className="refresh-button",
        title=f"Refrescar {display_name}"
        )
    
    if button_id == 'refresh-informes':
        current_app.logger.info(" Usuario solicitó refresh de INFORMES") 
        try:
            result = api_refresh.refresh()
            current_app.logger.info(f" INFORMES - Refresh exitoso: {result}")     

        except Exception as e:
            current_app.logger.error(f"Error en callback informes: {str(e)}") 
            return create_themed_refresh_button('informes', 'Informes'), dash.no_update
    elif button_id == 'refresh-avisos':
        current_app.logger.info(" Usuario solicitó refresh de AVISOS")      
        try:
            # Llamada a la API
            result = api_refresh.refresh()
            current_app.logger.info(f" AVISOS - Refresh exitoso: {result}")
            return dash.no_update, create_themed_refresh_button('avisos', 'Avisos')
            
        except Exception as e:
            current_app.logger.error(f"Error en callback avisos: {str(e)}")         
            return dash.no_update, create_themed_refresh_button('avisos', 'Avisos')
    
    return dash.no_update, dash.no_update, ""    



#################################################
#########     BREADCRUM CALLBACKS      ##########
#################################################

@dash.callback(
    Output("url", "href", allow_duplicate=True),
    Input({"type": "breadcrum-contratos", "index": dash.ALL}, "n_clicks"),
    State({"type": "breadcrum-contratos", "index": dash.ALL}, "title"),
    State("url", "href"),
    prevent_initial_call=True
)
def update_usl_breadcrum_contracs_click(n_clicks,hrefs, url):
    if(all(elem == None for elem in n_clicks)):
        return dash.no_update
    
    ctx = callback_context
    triggered_id = ctx.triggered[0]["prop_id"].split(".")[0]
    triggered_index = json.loads(triggered_id).get("index", None)
    
    if(hrefs[triggered_index] == None): 
        return dash.no_update
     
    new_url = modify_href(url, hrefs[triggered_index], {})
     
    return new_url
    

@dash.callback(
    Output("url", "href", allow_duplicate=True),
    Input({"type": "breadcrum-clientes", "index": dash.ALL}, "n_clicks"),
    State({"type": "breadcrum-clientes", "index": dash.ALL}, "title"),
    State("url", "href"),
    prevent_initial_call=True
)
def update_usl_breadcrum_client_click(n_clicks,hrefs, url):
    if(all(elem == None for elem in n_clicks)):
        return dash.no_update
    
    ctx = callback_context
    triggered_id = ctx.triggered[0]["prop_id"].split(".")[0]
    triggered_index = json.loads(triggered_id).get("index", None)
    
    if(hrefs[triggered_index] == None): 
        return dash.no_update
     
    new_url = modify_href(url, hrefs[triggered_index], {})
     
    return new_url
    

@dash.callback(
    Output("url", "href", allow_duplicate=True),
    Input({"type": "breadcrum-colateral", "index": dash.ALL}, "n_clicks"),
    State({"type": "breadcrum-colateral", "index": dash.ALL}, "title"),
    State("url", "href"),
    prevent_initial_call=True
)
def update_usl_breadcrum_colateral_click(n_clicks,hrefs, url):
    if(all(elem == None for elem in n_clicks)):
        return dash.no_update
    
    ctx = callback_context
    triggered_id = ctx.triggered[0]["prop_id"].split(".")[0]
    triggered_index = json.loads(triggered_id).get("index", None)
    
    if(hrefs[triggered_index] == None): 
        return dash.no_update 
    new_url = modify_href(url, hrefs[triggered_index], {})
     
    return new_url
    