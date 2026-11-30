import dash
import dash_bootstrap_components as dbc
import numpy as np
import pandas as pd
from datetime import datetime
import traceback

from dash import Input, Output, State, dcc, html
from urllib.parse import parse_qs, urlencode, urlparse, urlunparse

from src.components.Breadcrum.breadcrum import get_breadcrum
from src.components.Button.button import get_button
from src.components.Navbar.navbar import navbar_componente
from src.components.ui import SIMULATOR_STEPS, page_header, panel, stepper
from src.utils.get_dropdowns_data import (
    get_collateral_from_contract,
    get_contracts_from_dni,
    get_dni_data,
    get_simulaciones,
    get_contract_data,
    get_dni_from_contract,
    get_all_simulations,
    obtener_clientes_por_simulacion

)
from src.utils.get_inputs_simulador import descarga_ltv_fondos_function
from flask import current_app

##################################################
#########     CONSTANTS DEFINITION      ##########
##################################################

TARGET_VIEW = "/simulador"
CONST_PATH_NEXT = "/simulador/instrumentos"

breadcrum_names = ["home", "Simulador"]
breadcrum_urls = ["/inicio", "/simulador"]

dash.register_page(__name__, path=TARGET_VIEW)

CONS_START_OPTIONS = [
    ("ficticia", "Cartera ficticia", "Compón una cartera desde cero."),
    ("existente", "Cartera existente", "Parte de un cliente y un contrato."),
    ("previa", "Simulación previa", "Retoma una simulación guardada."),
]


##################################################
#########       LAYOUT DEFINITION       ##########
##################################################




def layout(**kwargs):
    navbar = navbar_componente(url=TARGET_VIEW)

    bloque_tipo_cartera = panel(
        [
            dcc.RadioItems(
                id="selection-initial-option",
                options=[
                    {
                        "label": html.Span(
                            [
                                html.Span(title, className="choice-card__title"),
                                html.Span(hint, className="choice-card__hint"),
                            ]
                        ),
                        "value": value,
                    }
                    for value, title, hint in CONS_START_OPTIONS
                ],
                value="ficticia",
                className="choice-cards",
                labelClassName="choice-card",
            ),
            html.Div(
                [
                    html.Div(id="container-dropdown-options-dni"),
                    html.Div(id="container-dropdown-options-contract"),
                    html.Div(id="container-dropdown-options-portfolio"),
                ],
                className="div-row-step",
                id="container-dropdowns-options-simulator",
            ),
            html.Div(
                get_button(text="Siguiente", id="button-next-simulation", type="add", icon="next"),
                className="wizard-actions",
            ),
        ],
        title="¿Desde dónde quieres partir?",
    )

    bloque_ltv_fondos = panel(
        get_button(
            text="Descargar Excel",
            id="descarga_ltv_fondos",
            type="see-more",
            icon="download",
            style={"width": "100%"},
        ),
        title="Loan to Value de fondos",
        hint="Volatilidad, elegibilidad y haircuts de los fondos.",
    )

    content = html.Div(
        [
            page_header(
                "Simulador",
                subtitle="Calcula el importe prestable y la rentabilidad de una cartera.",
                breadcrumb=get_breadcrum(
                    names_component=breadcrum_names,
                    pathnames=breadcrum_urls,
                    id_name="breadcrum-simulador",
                ),
            ),
            stepper(SIMULATOR_STEPS, 0),
            html.Div([bloque_tipo_cartera, bloque_ltv_fondos], className="sim-start"),

            # Toast para errores
            dbc.Toast(
                id="toast-error",
                header="Error",
                is_open=False,
                duration=4000,
                icon="danger",
                dismissable=True,
                style={"position": "fixed", "top": 20, "right": 20, "width": 300},
            ),

            dcc.Download(id="download-ltv-fondos"),
        ],
        className="content",
    )

    return html.Div(children=[navbar, content])


##################################################
#########         FUNCTIONALITY         ##########
##################################################

@dash.callback(
    Output("download-ltv-fondos", "data"),
    Input("descarga_ltv_fondos", "n_clicks"),
    prevent_initial_call=True
)
def descarga_loan_to_value(n_clicks):
    try: 

        fondos_lista = descarga_ltv_fondos_function() 
        columnas = ["isin", "nombre_activo", "volatilidad", "elegibilidad", "haircut_vol", "haircut_div"]
        dataframe_ltv = pd.DataFrame(fondos_lista, columns=columnas) 

        fecha_actual = datetime.today().strftime("%Y%m%d")
        nombre_archivo = f"{fecha_actual}_loan_to_value_fondos.xlsx"

        if dataframe_ltv.empty: 
            return dcc.send_data_frame(dataframe_ltv.to_excel, nombre_archivo, index=False)

        mask_elegibilidad_negativa = (dataframe_ltv['elegibilidad'] <= 0)
        mask_no_vol = (dataframe_ltv['volatilidad'].isna()) & (dataframe_ltv['elegibilidad'] > 0)
        mask_hc_volatilidad = (dataframe_ltv['volatilidad'].notna()) & (dataframe_ltv['elegibilidad'] > 0)

        dataframe_ltv.loc[mask_hc_volatilidad, '1-hc_volatilidad'] = 1 / (1 + 4 * dataframe_ltv.loc[mask_hc_volatilidad, 'volatilidad'])
        dataframe_ltv['1-hc_regulatorio'] = (dataframe_ltv['elegibilidad'] - (dataframe_ltv['haircut_vol'] + dataframe_ltv['haircut_div']).clip(upper=1)).clip(lower=0)



        dataframe_ltv['LtV'] = np.nan
        dataframe_ltv.loc[mask_elegibilidad_negativa, 'LtV'] = 0
        dataframe_ltv.loc[mask_no_vol, 'LtV'] = dataframe_ltv.loc[mask_no_vol, '1-hc_regulatorio'] * 0.97

        cond_1 = dataframe_ltv.loc[mask_hc_volatilidad, '1-hc_regulatorio'] < dataframe_ltv.loc[mask_hc_volatilidad, '1-hc_volatilidad']
        cond_2 = dataframe_ltv.loc[mask_hc_volatilidad, '1-hc_volatilidad'] > 0.95

        LtV_values = np.where(
            cond_1,
            dataframe_ltv.loc[mask_hc_volatilidad, '1-hc_regulatorio'] * 0.97,
            np.where(cond_2, 0.95, dataframe_ltv.loc[mask_hc_volatilidad, '1-hc_volatilidad'])
            )

        dataframe_ltv.loc[mask_hc_volatilidad, 'LtV'] = LtV_values 
 
        return dcc.send_data_frame(dataframe_ltv.to_excel, nombre_archivo, index=False)
    
    except Exception as e:
        current_app.logger.error("Error en callback descarga_loan_to_value:") 
        raise dash.exceptions.PreventUpdate


@dash.callback(
    Output("data-dropdowns-options", "data", allow_duplicate=True),
    Input("selection-initial-option", "value"),
    prevent_initial_call=True,
)
def reset_select_initial_option(initial_option):
    # Solo limpia la selección guardada. Los desplegables los gestiona render_desplegable_contrato:
    # si este callback también los vaciase, el orden de llegada de las respuestas decidiría qué se ve.
    return {}


@dash.callback(
    Output("container-dropdown-options-dni", "children"),
    Output("container-dropdown-options-contract", "children"),
    Output("container-dropdown-options-portfolio", "children"),
    Output("store-selection-initial-option", "data"),
    Input("selection-initial-option", "value"),
)
def render_desplegable_contrato(initial_option):
    if initial_option == "ficticia": 
        return html.Div(), html.Div(), html.Div(), initial_option

    elif initial_option == "existente": 
        contratos_empty = html.Div(
            [
                html.Label("Seleccione el contrato:", id="label-dropdown-contract"),
                dcc.Dropdown(
                    options=[],  
                    id="dropdown-contract-options",
                    placeholder="Selecciona un contrato",
                    className="dropdown-base",
                ),
            ],
            className="div-col-step",
        )
        return html.Div(), contratos_empty, html.Div(), initial_option
    
    elif initial_option == "previa": 
        options = get_all_simulations()
        simulaciones_empty = html.Div(
            [
                html.Label("Seleccione la simulación:", id="label-dropdown-portfolio"),
                dcc.Dropdown(
                    options=options,  
                    id="dropdown-portfolio-options",
                    placeholder="Selecciona una opción",
                    className="dropdown-base",
                ),
            ],
            className="div-col-step",
        )
        return html.Div(), simulaciones_empty, html.Div(), initial_option

    return html.Div(), html.Div(), html.Div(), initial_option


@dash.callback(
    Output("data-dropdowns-options", "data", allow_duplicate=True),
    Output("dropdown-contract-options", "options"),
    Output("container-dropdown-options-portfolio", "children", allow_duplicate=True),
    State("selection-initial-option", "value"),
    Input("dropdown-contract-options", "search_value"),
    Input("dropdown-contract-options", "value"),
    State("data-dropdowns-options", "data"),
    prevent_initial_call=True,
)
def render_simples_contratos(value_selection, search_value, contract_value, current_data):
    try: 
        if value_selection == "existente":
            # Aquí obtienes contratos sin usar dni_value (porque no hay DNI)
            contratos = get_contract_data(search_value)   

            # Actualizas current_data si hay un contrato seleccionado
            if contract_value:
                current_data["contract_selected"] = contract_value

                # Extraer dni asociado al contrato seleccionado
                dni_associated = get_dni_from_contract(contract_value)  # crea esta función también
                
                current_data["dni_selected"] = dni_associated

                # Opcionalmente, carga carteras si es necesario
                options_cartera = get_collateral_from_contract(contract_value)
                children_cartera = html.Div(
                    [
                        html.Label("Seleccione la cartera"),
                        dcc.Dropdown(
                            options=options_cartera,
                            id="dropdown-portfolio-options",
                            placeholder="Selecciona una opción",
                            value=[],
                            multi=True,
                        ),
                    ],
                    className="div-col-step",
                ) 

            else:
                children_cartera = dash.no_update
 
            return current_data, contratos, children_cartera

        else:
            return current_data, dash.no_update, dash.no_update
    
    except Exception as e:
        current_app.logger.error("Salta excepcion en render_simples_contratos " + str(e))  



@dash.callback(
    Output("data-dropdowns-options", "data", allow_duplicate=True),   
    Input("dropdown-portfolio-options", "value"),
    State("selection-initial-option", "value"),
    State("data-dropdowns-options", "data"),
    prevent_initial_call=True,
)
def render_simples_simulaciones(simulation_selection, value_selection, current_data):
    try: 
        if value_selection == "previa" and simulation_selection:
            # Aquí obtienes contratos sin usar dni_value (porque no hay DNI)
            dni_associated = obtener_clientes_por_simulacion(simulation_selection)  
            current_data["dni_selected"] = dni_associated or "No DNI" 
            return current_data

        else:
            return dash.no_update
    
    except Exception as e:
        current_app.logger.error("Salta excepcion en render_simples_simulaciones " + str(e))  
    

@dash.callback(
    Output("data-dropdowns-options", "data", allow_duplicate=True),
    Input("dropdown-portfolio-options", "value"),
    Input("data-dropdowns-options", "data"),
    prevent_initial_call=True,
)
def save_collateral(collateral_value, current_data): 
    current_data["portfolio_selected"] = collateral_value 
    return current_data 


# """
# Hay que reestablecer el "data-dropdowns-options" para que funcione bien esto cada vez que se quiere volver a hacer una simulación, así no se almacenan valores
# """

@dash.callback(
    Output("url", "href", allow_duplicate=True),
    Output("toast-error", "is_open"),
    Output("toast-error", "children"),
    Input("button-next-simulation", "n_clicks"),
    State("selection-initial-option", "value"),
    State("data-dropdowns-options", "data"),
    prevent_initial_call=True,
)
def combined_portfolio_and_redirect(n_clicks, selection, current_data): 
    triggered_id = dash.ctx.triggered_id

    # Solo actúa si se ha pulsado el botón
    if triggered_id != "button-next-simulation" or not n_clicks or n_clicks < 1:
        return dash.no_update, False, ""

    # Si la opción es "ficticia" → siempre permite avanzar
    if selection == "ficticia":
        new_params = {"type": selection}
        href = CONST_PATH_NEXT + "?" + urlencode(new_params)
        return href, False, ""

    # Validamos current_data solo si no es "ficticia"
    if not current_data:
        return dash.no_update, True, "Faltan datos por seleccionar"

    dni = current_data.get("dni_selected")
    portfolio = current_data.get("portfolio_selected")
    contract = current_data.get("contract_selected")

    if selection == "existente":

        if not dni or not portfolio or not contract:
            return dash.no_update, True, "Faltan datos por seleccionar"

    if selection == "previa":

        if not dni or not portfolio:
            return dash.no_update, True, "Faltan datos por seleccionar"
        
    # Todo correcto → redirigir
    new_params = {"type": selection}
    href = CONST_PATH_NEXT + "?" + urlencode(new_params)
    return href, False, ""