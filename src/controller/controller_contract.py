import dash_bootstrap_components as dbc
from dash import html, dcc, MATCH, ALL
import pandas as pd
from src.components.Button.button import get_button
from dash import Input, Output, State
import dash
import dash_daq as daq
import traceback
from flask import Flask
import os 
from sqlalchemy import func, exists
import math

from src.extensions import db
from src.utils.get_dropdowns_data import get_colateral_data, get_intervention_nature_data, get_intervention_type_data, get_isin_data, get_pignorado_data
from flask import current_app
from src.utils.utils import get_url_params
from src.utils.get_dropdowns_data import get_avisos_dropdown_options
from src.models.guarantee import Guarantee 

from src.models.repository.collateral_repository import CollateralRepository
from src.models.account_detail import AccountDetail



def formatear_numero_europeo(valor, decimales=3):
    try:
        if valor is None:
            return ""
        factor = 10 ** decimales 
        valor_truncado = math.floor(valor * factor) / factor
        s = f"{valor_truncado:,.{decimales}f}"   
        s = s.replace(",", "X").replace(".", ",").replace("X", ".")  
        return s
    except Exception:
        return str(valor)



def obtener_colateral(colateral_id):
    try:
        session = db.session
        repository = CollateralRepository(session)

        collateral = repository.find_by_id(colateral_id)
        return collateral

    except Exception as e:
        current_app.logger.exception(
            f"Error fetching collateral with id {colateral_id}"
        )
        db.session.rollback()
        return None

    finally:
        db.session.remove()

def get_modal_new_interviniente(id_contract:int):  
    return dbc.Modal([
        dbc.ModalHeader(id="titulo-modal-interviniente"),
        dbc.ModalBody([
            html.Div([ 
                dbc.Row([
                    dbc.Col([
                        dbc.Label("Interviniente"),
                        dcc.Dropdown(id="nuevo-interviniente",
                                 placeholder="Selecciona un interviniente"),
                    ], width=12),
                    dbc.Col([
                        dbc.Label("Tipo de intervención"),
                        dcc.Dropdown(id="tipo-intervencion",
                            options=get_intervention_type_data(),
                            placeholder="Selecciona el tipo de intervención"),
                    ], width=12),                    
                    ]),
                html.Br(),
                dbc.Row([
                    dbc.Col([
                        dbc.Label("Naturaleza de la intervención"),
                        dcc.Dropdown(id="naturaleza-intervencion",
                            options=get_intervention_nature_data(),
                            placeholder="Selecciona la naturaleza de la intervención"),
                    ], width=6),
                    dbc.Col([
                        dbc.Label("Orden de intervención"),
                        dbc.Input(type="number", id="orden-intervencion", step=1),
                    ], width=6),                   
                ]), 
                
                html.Div(id="contenedor-opciones-garantia",
                         children = [html.Div(id = "input-importe",
                                                style = {"display": "none"}),
                                     html.Div(id = "input-porcentaje",
                                                style = {"display": "none"})
                                    ],
                             style={"marginTop": "20px"}),
                html.Br(),
                dbc.Row([  
                    dbc.Col([
                        dbc.Label("Fecha de inicio de la intervención"),
                        dbc.Input(type="date", id="fch-ini-intervencion"),
                    ], width=6),
                    dbc.Col([
                        dbc.Label("Fecha de final de la intervención"),
                        dbc.Input(type="date", id="fch-fin-intervencion"),
                    ], width=6),                  
                ]),                             
            ], className="mb-4"),
        ]),
        dbc.ModalFooter([
                dbc.Button("Añadir", id="btn-añadir-interviniente", color="primary", className="mr-2"),
                dbc.Button("Cancelar", id="btn-canc-añadir-interviniente", color="secondary"),
            ]),
    ], id="modal-interviniente", size="lg", is_open=False),


def get_modal_new_aviso(id_contract:int):  
    return dbc.Modal([ 
        dbc.ModalHeader(id="titulo-modal-aviso"),
        dbc.ModalBody([
            html.Div([ 
                dbc.Row([
                    dbc.Col([
                        dbc.Label("Nombre"),
                        dcc.Dropdown(id="nombre-aviso",
                                 options=get_avisos_dropdown_options(get_dropdown=True),
                                 placeholder="Selecciona el tipo de aviso"),
                    ], width=12),]),  
                dbc.Row([
                    dbc.Col([
                        dbc.Label("Otro aviso"),
                        dbc.Input(type="text", id="otro-aviso"),
                    ], width=12, id="otro-aviso-div", style={"display": "none"}),                      
                    ]),
                html.Br(),
                
                dbc.Row([
                    dbc.Col([
                        dbc.Label("Fecha del aviso"),
                        dbc.Input(type="date", id="fch-aviso"),
                    ], width=12),                      
                    ]),
                html.Br(),
                
                dbc.Row([
                    dbc.Col([
                            dbc.Label("Descripción del aviso"),
                            dbc.Input(type="text", id="desc-aviso", required=True),
                        ], width=12),                  
                ]),                            
            ], className="mb-4"),
        ]), 
        dbc.ModalFooter([
                dbc.Button("Guardar", id="btn-añadir-aviso", color="primary", className="mr-2"),
                dbc.Button("Cancelar", id="btn-canc-añadir-aviso", color="secondary"),
            ]),
    ], id="modal-new-aviso", size="lg", is_open=False)

@dash.callback(
    Output("otro-aviso-div", "style"),
    Input("nombre-aviso", "value")
)
def mostrar_input_otro_banquero(selected_value):
    if selected_value == "otro": 
        return {"display": "block", "marginTop": "10px"}
    else: 
        return {"display": "none"}
    
def get_modal_add_doc(id_contract:int):
    return dbc.Modal([
        dbc.ModalHeader("Importar Documento"),
        dbc.ModalBody([
            dbc.Row([
                dbc.Col([
                    dcc.Upload(
                        id='upload-data',
                        children= get_button(text = "Subir archivo", id="btn-upload-archivo", type = "upload"),
                        multiple=False   
                    ),
                    html.Div(id='output-upload', className='mt-2'),   
                ]),
            ], justify="center"),
        ], className="text-center"),
        dbc.ModalFooter([
            dbc.Button("Guardar", id="btn-guardar-documento", color="primary"),
            dbc.Button("Cerrar", id="btn-cerrar-modal-documento", color="secondary"),
        ]),
    ], id="modal-subir-documento")


def get_modal_new_garantia(id_contract:int):
    return dbc.Modal([
        dbc.ModalHeader(id="titulo-modal-garantia"),
        dbc.ModalBody([
            html.Div([ 
                dbc.Row([
                    dbc.Col([
                        dbc.Label("Colateral"),
                        dcc.Dropdown(id="añadir-colateral",
                                 options=get_colateral_data(id_contract), 
                                 placeholder="Selecciona un colateral"),
                    ], width=12),]), 
            html.Div(id="contenedor-detalles-colateral",
                     children = [html.Div(id = "switch-pignorar", style = {"display":"None"}),
                                html.Div(id = "tipo-aplicacion-garantia", style = {"display":"None"}),
                                html.Div(id="input-porcentaje-garantia", style={"display": "None"}),
                                html.Div(id="input-importe-garantia", style={"display": "None"})
                                ],
                      style={"marginTop": "20px"}),
            html.Div(id="contenedor-condicional-colateral", style={"marginTop": "20px"}),
            ], className="mb-4"),
        ]),
        dbc.ModalFooter([
                dbc.Button("Guardar", id="btn-añadir-garantia", color="primary", className="mr-2"),
                dbc.Button("Cancelar", id="btn-canc-añadir-garantia", color="secondary"),
                html.Div(id="contenedor-noguardado-colateral", children=[], 
                         style={"color": "var(--danger)", "width": "100%", "textAlign": "center", "marginTop": "10px", "fontWeight": "bold"}),
            ]),
    ], id="modal-garantia", size="lg", is_open=False), 


def get_modal_delete_contract(id_contract:int):
    modal_subir_documento = dbc.Modal([
        dbc.ModalBody([
            dbc.Row([
                dbc.Col([
                    html.P("¿Desea eliminar el contrato de forma definitiva?", className='mt-2'),  # Para mostrar el estado de la subida
                ], width=12),
            ]),
        ]),
        dbc.ModalFooter([
            html.Div([
                get_button(text="Confirmar", type="delete", id = "btn-assert"),
                get_button(text="CAn", type="delete", id = "btn-assert")
                ]),
            dbc.Button("Borrar", id="btn-guardar-documento", color="secondary"),
            dbc.Button("Cancelar", id="btn-cerrar-modal-documento", color="secondary"),
        ]),
    ], id = "modal-delete-contract", size="lg")
    return modal_subir_documento

 
def get_modal_edit_contract(id_contract:int):
    id = "modal-edit-contract"
    pass


# Callback para mostrar opciones de garantía
@dash.callback(
    Output("contenedor-opciones-garantia", "children"),
    Input("naturaleza-intervencion", "value"),
    State("store-delete-intervinientes","data")
)
def mostrar_opciones_garantia(naturaleza, data_garantias):  
    try:
        if naturaleza is None:
            naturaleza = 0

        if naturaleza in [0,1,2]:
            current_app.logger.info("Mostrando opciones de garantía para la naturaleza de intervención.")
            valor_tipo_garantia = None

            if data_garantias is not None:
                valor_tipo_garantia = data_garantias.get("tipo-aplicacion-garantia","porcentaje")
            return html.Div([
                html.H5("Elige una opción"),
                dbc.RadioItems(
                    id="tipo-garantia",
                    options=[
                        {"label": "Porcentaje garantizado", "value": "porcentaje"},
                        {"label": "Importe garantizado", "value": "importe"},
                    ],
                    value=valor_tipo_garantia,
                    inline=True
                ),
                html.Br(),
                html.Div(id="campo-garantia",
                        children= [dbc.Input(type="number",
                                                id="input-porcentaje",
                                                style = {"display":"flex"}),
                                    dbc.Input(type="number",
                                            id="input-importe",
                                            style = {"display":"flex"})
                                    ]
                                    )
            ])
        return html.Div(children = [html.Div(id="input-porcentaje",
                                            style = {"display":"None"}),
                                    html.Div(id="input-importe",
                                                style = {"display":"None"}),
                                    html.Div(id="tipo-garantia",
                                                style = {"display":"None"})
                                    ])
    except Exception as e: 
        current_app.logger.error("Error al mostrar opciones de garantía: %s", e)
        return html.Div("Error al cargar opciones de garantía.")
    

# Callback para mostrar campo de garantía
@dash.callback(
    Output("campo-garantia", "children"),
    Input("tipo-garantia", "value")
)
def mostrar_campo_garantia(tipo): 
    try:
        current_app.logger.info("Tipo de garantía seleccionado: %s", tipo)
        if tipo == "porcentaje":
            return html.Div([
                dbc.Label("Porcentaje garantizado (%)"),
                dbc.Input(type="number", id="input-porcentaje", step=0.01), # , value=100,
                html.Div(id="input-importe")
            ])
        elif tipo == "importe":
            return html.Div([
                dbc.Label("Importe garantizado (€)"),
                dbc.Input(type="number", id="input-importe", step=0.01),
                html.Div(id="input-porcentaje")
            ])
        return [html.Div(id="input-porcentaje"),html.Div(id="input-importe")]
    except Exception as e:
        current_app.logger.error("Error al mostrar campo de garantía: %s", e) 
        return []
 

# Callback para mostrar el switch de colateral
@dash.callback(
    Output("contenedor-detalles-colateral", "children"),
    Input("añadir-colateral", "value"),
    State("store-delete-garantia","data"),
    State("añadir-colateral","options"),
    State("url","search"), 
    State("modo-formulario-garantia", "data")
)
def mostrar_switch_colateral(colateral, data_garantias, opciones_colateral, url, modo): 
    try:
        if colateral:

            dict_colaterales = {}
            for colateral_dict in opciones_colateral:
                label = colateral_dict["label"]
                value = colateral_dict["value"]
                dict_colaterales[value] = label

            label_colateral = dict_colaterales[colateral] 
 
            disabled = False 
            not_pignorable_codes = []
            if any(i in label_colateral for i in not_pignorable_codes):
                disabled = True
 
            params = get_url_params(url)
            id_contrato = params["id_contrato"][0]
 
            is_already_in_contract = (
                                    db.session.query(Guarantee.collateral_id)
                                    .where(Guarantee.contract_id == id_contrato)
                                    .where(Guarantee.collateral_id == colateral)
                                        ).scalar()  
            display_error = False 
            if modo != "editar":
                if not is_already_in_contract:
                    display_error = True
            else:
                display_error = True 
 
            is_pledge_whole_account = data_garantias.get("is_pledge_whole_account", True) 
            current_app.logger.info("Mostrando switch para pignorar toda la cuenta.")
            return html.Div(children= [dbc.Label("Colateral ya añadido al contrato", color = "red", hidden = display_error),
                            html.Div([
                                dbc.Label("Pignorar toda la cuenta"),
                                daq.BooleanSwitch(
                                    id="switch-pignorar",
                                    on=is_pledge_whole_account,
                                    disabled = disabled,
                                    color="var(--text-3)",
                                    style={"display": "inline-flex"}
                                )
                            ], style={
                                "display": "flex",
                                "justifyContent": "flex-start",   # push children to the right
                                "flexDirection":"column",
                                "gap": "10px"
                            })  
                    ])
        return [html.Div(id = "switch-pignorar",
                        style = {"display":"None"}),
                html.Div(id = "tipo-aplicacion-garantia",
                    style = {"display":"None"}),
                html.Div(id="input-porcentaje-garantia",
                                    style={"display": "None"}),
                html.Div(id="input-importe-garantia",
                                    style={"display": "None"})]
    
    except dash.exceptions.PreventUpdate:
        raise

    except Exception as e:
        current_app.logger.exception(
            "Error al mostrar detalles del colateral"
        )
        db.session.rollback()   
        raise dash.exceptions.PreventUpdate

    finally:
        db.session.remove()
    

# Callback para mostrar campos condicionales
@dash.callback(
    Output("contenedor-condicional-colateral", "children"),
    Input("switch-pignorar", "on"),
    State("store-delete-garantia","data"),
    State("url","search"),
    State("añadir-colateral","value"),
)
def mostrar_campos_condicionales(pignorar, data_garantias, url, id_colateral): 
    try: 
        if pignorar:
            if data_garantias:
                valor_tipo = data_garantias.get("tipo-aplicacion-garantia", None)
            else: 
                valor_tipo = "porcentaje" 
            current_app.logger.info("Switch 'pignorar' activado. Mostrando opciones de aplicación de garantía.")
            return html.Div([
                html.H5("Elige una opción"),
                dcc.RadioItems(
                    id="tipo-aplicacion-garantia",
                    options=[
                        {"label": "Porcentaje aplicado como garantía (%)", "value": "porcentaje"},
                        {"label": "Importe aplicado como garantía", "value": "importe"},
                    ],
                    value = valor_tipo,
                    inline=True,
                    style = {"display":"flex",
                            "gap":"30px"}
                ),
                html.Br(), 
                html.Div(id="campo-aplicacion-garantia")
            ])
        else:
            isin_list = []
            if data_garantias is None:
                data_garantias = {}
            isin_information = data_garantias.get("informacion_isins",[]) 
            isin_dict = get_isin_data(get_dropdown= False, id_colateral = id_colateral) 
 
            for isin_data in isin_information:
                isin_list.append(isin_dict[isin_data["isin"]]) 

            options = get_isin_data(id_colateral=id_colateral)
            valid_values = {opt["value"] for opt in options if opt["value"] != "__ALL__"}
            preselect_values = [v for v in isin_list if v in valid_values]
 
            return dbc.Row([
                dbc.Col([
                html.Div(id="tipo-aplicacion-garantia", style = {"display":"None"}),
                html.Div(id="input-porcentaje-garantia", style = {"display":"None"}),
                html.Div(id="input-importe-garantia", style = {"display": "None" }),
                    dbc.Label("ISIN / Total títulos"),
                    dcc.Dropdown(
                        id="dropdown-isin",
                        options=options,
                        placeholder="Selecciona uno o varios ISINs",
                        multi=True,
                        value=preselect_values
                    ),
                html.Div(id = "contenedor_cantidades"),
                ], width=12),
            ])
    except Exception as e:
        current_app.logger.error("Error al mostrar campos condicionales: %s", e) 
        return html.Div("Error al cargar campos.") 


@dash.callback(
    Output("dropdown-isin", "value", allow_duplicate=True),
    Input("dropdown-isin", "value"),
    Input("dropdown-isin", "options"),
    prevent_initial_call=True
)
def handle_select_all(values, options):
    if options is None:
        raise dash.exceptions.PreventUpdate

    # Lista de todos los valores REALES (excluye "__ALL__")
    all_real_values = [opt["value"] for opt in options if opt["value"] != "__ALL__"]

    # Si el componente aún no tiene selección
    if values is None:
        raise dash.exceptions.PreventUpdate

    # Si viene como scalar (multi=True debería dar lista, pero por robustez):
    if not isinstance(values, (list, tuple)):
        values = [values]
 
    if "__ALL__" in values: 
        return all_real_values 
    filtered = [v for v in values if v in all_real_values] 
    return filtered

# Callback para mostrar campos de cantidades
@dash.callback(
    Output('contenedor_cantidades', 'children'),
    Output('store-titulos-disponibles', 'data'),
    Input('dropdown-isin', 'value'),
    State("añadir-colateral","value"),
    State("url","search")
)
def update_inputs(selected_isins, id_collateral, url):   
    try:
        if not selected_isins:
            return [], {}
        
        options = get_isin_data(id_colateral=id_collateral) 
        all_ids = [opt["value"] for opt in options if opt["value"] != "__ALL__"] 
        original_selected_isins = selected_isins[:] if selected_isins else [] 
        selected_all = ("__ALL__" in original_selected_isins) or (set(original_selected_isins) == set(all_ids)) 

        if "__ALL__" in original_selected_isins:
            selected_isins = all_ids[:] 

        components = []
        params = get_url_params(url)
        id_contrato = params["id_contrato"][0]
        titulos_disponibles = get_pignorado_data(id_collateral = id_collateral,
                                                 id_contrato = id_contrato,
                                                 ids_isins= selected_isins)   

        titulos_colateral = db.session.query(AccountDetail).filter(AccountDetail.collateral_id == id_collateral).all()  
        dict_titulos_colateral = [vars(row) for row in titulos_colateral] 

        titulos_totales_dict = {}
        for isin_entry in titulos_disponibles:
            isin = isin_entry["isin"]
            registro_totales = next((item for item in dict_titulos_colateral if item.get('isin') == isin), None) 
            totales_isin = registro_totales["number_of_titles"]
            if pd.isna(totales_isin):
                totales_isin = 0 
            titulos_disponibles_total = isin_entry["available_titles"]
            if pd.isna(titulos_disponibles_total):
                titulos_disponibles_total = 0
            #titulos_pignorados = isin_entry["pledged_quantity"]
            titulos_contrato = isin_entry["total_pledged_quantity_contract"]
            if titulos_contrato is None:
                titulos_contrato = 0
                
            titulos_totales_dict[isin] = titulos_disponibles_total 
 
            text = dbc.Col([ 
                html.Div([
                    html.Span(f"{isin}:", style={"fontWeight": "bold", "marginRight": "15px"}),
                    html.Span(f"Totales {formatear_numero_europeo(totales_isin)}", 
                              style={"marginRight": "15px"}),
                    html.Span(f"Disponibles {formatear_numero_europeo(titulos_disponibles_total)}", 
                              id={'type': 'disponibles-text', 'index': isin})
                ], style={"color": "var(--text-2)"})
                    ], width=9)

            valor_input = titulos_disponibles_total if selected_all else titulos_contrato 
            valor_input = (max(float(valor_input), 0)) 

            input = dbc.Col([
                        dbc.Input(type="number",
                            placeholder=isin,
                            id={'type': 'input-dynamic', 'index': isin},
                            value = valor_input, 
                            style={'width': '180px', 'margin': '12px 0', 'marginRight': '10px'})  
                            ], width=3, style={"display": "flex", "alignItems": "center"})

            row_component = html.Div(children = [text, input], className= "isin_row")
            components.append(row_component)
        current_app.logger.info("Campos de cantidades actualizados para los ISINs seleccionados.")
        return components, titulos_totales_dict
    
    except Exception as e: 
        db.session.rollback()
        current_app.logger.error("Error al actualizar los inputs de cantidades: %s", e)
        return []  ,  {}
    
@dash.callback(
    Output({'type': 'disponibles-text', 'index': MATCH}, 'children'),
    Input({'type': 'input-dynamic', 'index': MATCH}, 'value'),
    State({'type': 'input-dynamic', 'index': MATCH}, 'id'),
    State('store-titulos-disponibles', 'data'),
)
def actualizar_disponibles(input_val, input_id, titulos_disponibles_store): 
    isin = input_id['index']
    if input_val is None:
        input_val = 0
    total = titulos_disponibles_store.get(isin)
    if total is None:
        raise dash.exceptions.PreventUpdate

    disponibles_actualizados = max(total - float(input_val), 0)
    disponibles_actualizados = formatear_numero_europeo(disponibles_actualizados)
    return f"Disponibles {disponibles_actualizados}"


# Callback para mostrar campo de aplicación de garantía
@dash.callback(
    Output("campo-aplicacion-garantia", "children"), 
    Input("tipo-aplicacion-garantia", "value"),
    State("store-delete-garantia","data"),
    State("url","search"),
    State("añadir-colateral","value")
)
def mostrar_campo_aplicacion(tipo, data_garantias, url, id_colateral): 
    try:
        url_params = get_url_params(url)
        id_contrato = url_params["id_contrato"][0] 
        tipo_aplicacion = tipo or 'porcentaje' 
 
        if tipo_aplicacion == "porcentaje": 
            return html.Div([
                dbc.Label("Porcentaje aplicado como garantía (%)"),
                dbc.Input(type="number",
                        id="input-porcentaje-garantia",
                            step=0.0001,
                            value = data_garantias.get("percentage_applied", None), 
                            ),
                html.Div(id="input-importe-garantia", style={"display": "None"})
            ])
        elif tipo_aplicacion == "importe": 
            colateral = obtener_colateral(id_colateral) 

            if (colateral.is_external or colateral.type_id == 1) and colateral.type_id != 3:
                total_available_value = colateral.appraisal_value or 0 
                total_percentage = (
                    db.session.query(func.sum(Guarantee.percentage_applied))
                        .filter(Guarantee.collateral_id == id_colateral, 
                                Guarantee.contract_id != id_contrato)
                    ).scalar() or 0
                total_amount = (
                    db.session.query(func.sum(Guarantee.amount_applied))
                        .filter(Guarantee.collateral_id == id_colateral, 
                                Guarantee.contract_id != id_contrato)
                    ).scalar() or 0 
                total_available_value = (total_available_value - total_amount) * (1 - total_percentage) 
            else: 
                cartera = get_pignorado_data(id_collateral = id_colateral, id_contrato = id_contrato, whole_account = True) 
                df_cartera = pd.DataFrame(cartera) 
                df_cartera["available_value"] = df_cartera["available_titles"] * df_cartera["price"]  
                total_available_value = df_cartera["available_value"].sum() or 0  

            return html.Div([
                dbc.Label("Importe aplicado como garantía (€)"),
                dbc.Input(type="number",
                        id="input-importe-garantia",
                        step=0.01,
                            value = data_garantias.get("amount_applied",None), 
                            placeholder = f"Importe total disponible {math.floor(total_available_value * 100) / 100}", 
                        ),
                html.Div(id="input-porcentaje-garantia", style={"display": "None"})
            ])
        return [html.Div(id="input-importe-garantia", style={"display": "None"}),
                html.Div(id="input-porcentaje-garantia", style={"display": "None"})]
    except Exception as e: 
        db.session.rollback()
        current_app.logger.error("Error al mostrar campo de aplicación de garantía: %s", e)
        return []