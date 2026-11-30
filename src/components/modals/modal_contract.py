import dash_bootstrap_components as dbc
from dash import dcc, html
import dash

from src.components.Button.button import get_button
from src.components.PopUp.popup import get_popup
from src.utils.get_dropdowns_data import (
    get_risky_product_data,
    get_guarantee_type_data,
    get_periodicity_data,
    get_deadline_unit_data,
    get_interest_rate_model_data,
    get_depreciation_rate_data,
    get_banquero_dropdown_options,
    get_oficinas_dropdown_options,
    get_usuario_aprobacion_dropdown_options,
    get_usuario_formalizacion_dropdown_options,
    get_indice_referencia_dropdown_options, 
    get_destino_operacion_dropdown_options
)
 
from flask import current_app
from dash import html, dcc, Input, Output 

def get_modal_contract(id_contract=None, view_contract = False, id_modal='modal-contrato', prefix=''):
    if id_modal == 'modal-contrato':  
        current_app.logger.info("entra modo nuevo")
        boton_guardar = dbc.Button(
                    "Guardar", 
                    id="btn-guardar-contrato", 
                    color="primary", 
                    className="mr-2",
                    style={"display": "inline" if not view_contract else "none"}
                )
        boton_cerrar = dbc.Button(
                    "Cerrar", 
                    id="btn-cerrar-modal-contrato", 
                    color="secondary",
                    style={"display": "inline" if not view_contract else "none"}
                )
        
        boton_guardar_oculto = dbc.Button(
                    "Guardar", 
                    id="btn-guardar-contrato-view-contract", 
                    color="primary", 
                    className="mr-2",
                    style={"display": "none" if not view_contract else "inline"}
                )
        boton_cerrar_oculto = dbc.Button(
                    "Cerrar", 
                    id="btn-cerrar-modal-view-contrato", 
                    color="secondary",
                    style={"display": "none" if not view_contract else "inline"}
                )
    else:   
        current_app.logger.info("entra modo edicion")
        boton_guardar = dbc.Button(
                    "Guardar", 
                    id="btn-guardar-contrato-view-contract", 
                    color="primary", 
                    className="mr-2",
                    style={"display": "inline" if view_contract else "none"}
                )
        boton_cerrar = dbc.Button(
                    "Cerrar", 
                    id="btn-cerrar-modal-view-contrato", 
                    color="secondary",
                    style={"display": "inline" if view_contract else "none"}
                )
        
        boton_guardar_oculto = dbc.Button(
                    "Guardar", 
                    id="btn-guardar-contrato", 
                    color="primary", 
                    className="mr-2",
                    style={"display": "none" if view_contract else "inline"}
                )
        boton_cerrar_oculto = dbc.Button(
                    "Cerrar", 
                    id="btn-cerrar-modal-contrato", 
                    color="secondary",
                    style={"display": "none" if view_contract else "inline"}
                )
        
    return         dbc.Modal([ 
            dbc.ModalHeader(html.H3(id=f"{prefix}titulo-modal-contrato")),
            dbc.ModalBody([

                # Sección de IDENTIFICACIÓN
                html.Div([
                    html.H4("Identificación", className="mt-3"),
                    dbc.Row([ 
                        dbc.Col([
                            dbc.Label("Sistema fuente"),
                            dbc.Input(type="text", id=f"{prefix}sistema-fuente", required=True, maxLength=30, pattern=r"^[A-Za-z0-9 _.-]+$"),
                        ], width=6),
                    ]), 
                ], className="mb-4"),
                html.Br(),

                # Sección de PRODUCTO
                html.Div([
                    html.H4("Producto", className="mt-3"),
                    dbc.Row([ 
                        dbc.Col([
                            dbc.Label("Producto de riesgos"), 
                            dcc.Dropdown(id=f"{prefix}tipo-producto",
                                 options=get_risky_product_data(get_dropdown=True),
                                 placeholder="Selecciona un tipo de producto"),
                        ], width=6),
                        dbc.Col([
                            dbc.Label("Número de Contrato"),
                            dbc.Input(type="text", id=f"{prefix}numero-contrato", required=True, maxLength=40, pattern=r"^[A-Za-z0-9 _./-]+$"),
                        ], width=6),
                    ]), 
                    html.Br(),
                    dbc.Row([ 
                        dbc.Col([
                            dbc.Label("Subproducto Riesgos"),
                            dbc.Input(type="text", id=f"{prefix}subproducto-riesgos", required=True),
                        ], width=6),
                        dbc.Col([
                            dbc.Label("Tipo de Garantía"), 
                            dcc.Dropdown(id=f"{prefix}tipo-garantia",
                                 options=get_guarantee_type_data(get_dropdown=True)
                                 ,
                                 placeholder="Selecciona un tipo de garantía"),
                        ], width=6),
                    ]),
                    html.Br(),
                    dbc.Row([  
                
                        
                        dbc.Col([
                            dbc.Label("Destino de Operación"),
                            dbc.Input(type="text", id=f"{prefix}destino-operacion"),
                        ], width=6),
                        dbc.Col([
                            dbc.Label("Divisa de la operación"),
                            dbc.Input(type="text", id=f"{prefix}divisa-operacion", required=True, maxLength=5, pattern=r"^[A-Za-z]{3}$"),
                        ], width=6),
                    ]), 
                    html.Br(),
                    dbc.Row([ 
                        dbc.Col([
                            dbc.Label("Importe Concedido en divisa"),
                            dbc.Input(type="number", id=f"{prefix}importe-concedido", step=0.0001),
                        ], width=6),
                        dbc.Col([
                            dbc.Label("Importe Concedido en euros"),
                            dbc.Input(type="number", id=f"{prefix}importe-concedido-euros", step=0.0001),
                        ], width=6),
                    ]), 
                    html.Br(),
                    dbc.Row([ 
                        dbc.Col([
                            dbc.Label("Dispuesto"),
                            dbc.Input(type="number", id=f"{prefix}dispuesto", step=0.0001),
                        ], width=6),
                        dbc.Col([
                            dbc.Label("Plazo"),
                            dbc.Input(type="number", id=f"{prefix}plazo", min=0, step=1),
                        ], width=6),
                    ]),
                    html.Br(),
                    dbc.Row([ 
                        dbc.Col([
                            dbc.Label("Unidad de Plazo"), 
                            dcc.Dropdown(id=f"{prefix}unidad-plazo",
                                 options=get_deadline_unit_data(get_dropdown=True),
                                 placeholder="Selecciona una unidad"),
                        ], width=6),
                        dbc.Col([
                            dbc.Label("Banquero"), 
                            dcc.Dropdown(id=f"{prefix}banquero",
                                 options=get_banquero_dropdown_options(get_dropdown=True),
                                 placeholder="Selecciona el banquero"),
                        ], width=6),
                    ]), 
                    dbc.Row([ 
                        dbc.Col([
                            dbc.Label("Otro banquero"),
                            dbc.Input(type="text", id=f"{prefix}banquero-otro"),
                        ], width=6, id=f"{prefix}banquero-otro-div", style={"display": "none", "marginTop": "10px"}), 
                    ]),
                    html.Br(),
                    dbc.Row([ 
                        dbc.Col([
                            dbc.Label("Oficina"), 
                            dcc.Dropdown(id=f"{prefix}oficina",
                                 options=get_oficinas_dropdown_options(get_dropdown=True),
                                 placeholder="Selecciona la oficina"),
                        ], width=6),  
                    ]),
                    dbc.Row([  
                        dbc.Col([
                            dbc.Label("Otra oficina"),
                            dbc.Input(type="text", id=f"{prefix}oficina-otro"),
                        ], width=6, id=f"{prefix}oficina-otro-div", style={"display": "none", "marginTop": "10px"}), 
                    ]),
                ], className="mb-4"),
                html.Br(),

                # Sección de FECHAS
                html.Div([
                    html.H4("Fechas", className="mt-3"), 
                    html.Br(),  
                    dbc.Row([
                        dbc.Col([
                            dbc.Label("Fecha de solicitud"),
                            dbc.Input(type="date", id=f"{prefix}fch-solicitud"),
                        ], width=6),
                        dbc.Col([
                            dbc.Label("Fecha de aprobación"),
                            dbc.Input(type="date", id=f"{prefix}fch-aprobacion"),   
                        ], width=6),
                    ]), 
                    html.Br(),  
                    dbc.Row([
                        dbc.Col([
                            dbc.Label("Fecha de firma en notario"),
                            dbc.Input(type="date", id=f"{prefix}fch-notario"),
                        ], width=6),
                        dbc.Col([
                            dbc.Label("Fecha de formalización"),
                            dbc.Input(type="date", id=f"{prefix}fch-formalizacion"),   
                        ], width=6),
                    ]), 
                    html.Br(),  
                    dbc.Row([
                        dbc.Col([
                            dbc.Label("Operación sin vencimiento"),
                            dbc.Checklist(options=[{"label": "", "value": "sin_vencimiento"}],
                                          value=[], id=f"{prefix}switch-sin-vencimiento", switch=True),
                        ], width=6),
                        html.Div( 
                            dbc.Col([
                            dbc.Label("Fecha máxima de vencimiento"),
                            dbc.Input(type="date", id=f"{prefix}fch-vencimiento"),   
                        ], width=6),id=f"{prefix}fecha-vencimiento-container")
                    ]), 
                    html.Br(),  
                    dbc.Row([
                        dbc.Col([
                            dbc.Label("Periodicidad de renovación tácita"), 
                            dcc.Dropdown(id=f"{prefix}periodicidad-tactica",
                                 options=get_periodicity_data(get_dropdown=True),
                                 placeholder="Selecciona la periodicidad"),
                        ], width=6),
                        dbc.Col([
                            dbc.Label("Fecha de próxima renovación tácita"),
                            dbc.Input(type="date", id=f"{prefix}fch-renovacion"),   
                        ], width=6),
                    ]),  
                ], className="mb-4"),
                html.Br(),

                # Sección de USUARIOS
                html.Div([
                    html.H4("Usuarios", className="mt-3"),
                    dbc.Row([ 
                        dbc.Col([
                            dbc.Label("Usuario de aprobación"),
                            dcc.Dropdown(id=f"{prefix}usuario-aprobacion",
                                 options=get_usuario_aprobacion_dropdown_options(get_dropdown=True),
                                 placeholder="Selecciona el usuario de aprobación"),
                        ], width=6), 
                        dbc.Col([
                            dbc.Label("Usuario de formalización"), 
                            dcc.Dropdown(id=f"{prefix}usuario-formalizacion",
                                 options=get_usuario_formalizacion_dropdown_options(get_dropdown=True),
                                 placeholder="Selecciona el usuario de formalización"),
                        ], width=6),
                    ]),  
                    dbc.Row([ 
                        dbc.Col([
                            dbc.Label("Otro usuario de aprobación"),
                            dbc.Input(type="text", id=f"{prefix}uaprobacion-otro"),
                        ], width=6, id=f"{prefix}uaprobacion-otro-div", style={"display": "none", "marginTop": "10px"}), 
                        dbc.Col([
                            dbc.Label("Otro usuario de formalización"),
                            dbc.Input(type="text", id=f"{prefix}uformalizacion-otro"),
                        ], width=6, id=f"{prefix}uformalizacion-otro-div", style={"display": "none", "marginTop": "10px"}), 
                    ]),  
                ], className="mb-4"),
                html.Br(),

                # Sección de TIPO DE INTERÉS
                html.Div([
                    html.H4("Tipo de interés", className="mt-3"),
                    dbc.Row([ 
                        dbc.Col([
                            dbc.Label("Modalidad de tipo de interés"), 
                            dcc.Dropdown(id=f"{prefix}dropdown-tipo-interes",
                                 options=get_interest_rate_model_data(get_dropdown=True),
                                 placeholder="Selecciona la modalidad de tipo de interés"),
                        ], width=6), 
                    ]),
                    
                    # Campos para "Fijo" 
                    html.Div([
                        html.Br(),
                        dbc.Row([
                            dbc.Col([
                                 dbc.Label("Valor del tipo de interés anual (%)"),
                                 dbc.Input(type="number", id=f"{prefix}input-tipo-fijo", step=0.0001),
                            ], width=6),
                              ])
                        ], id=f"{prefix}campo-fijo", style={"display": "none"}),
                    
                    # Campos para "Variable" 
                    html.Div([
                        html.Br(),
                        dbc.Row([
                            dbc.Col([
                                 dbc.Label("Tipo de interés anual inicial (%)"),
                                 dbc.Input(type="number", id=f"{prefix}input-tipo-inicial-variable", step=0.0001),
                            ], width=6), 
                            dbc.Col([
                                dbc.Label("Fecha de fín del tipo de interés inicial"),
                                dbc.Input(type="date", id=f"{prefix}fch-fin-intinicial-variable"),   
                            ], width=6),
                            ] ),
                        html.Br(),
                        dbc.Row([
                            dbc.Col([
                                 dbc.Label("Índice de referencia"),
                                 dcc.Dropdown(id=f"{prefix}dropdown-indice-referencia",
                                 options=get_indice_referencia_dropdown_options(get_dropdown=True),
                                 placeholder="Selecciona la modalidad de tipo de interés"),
                            ], width=6), 
                            dbc.Col([
                                dbc.Label("Otro índice de referencia"),
                                dbc.Input(type="text", id=f"{prefix}indice-referencia-otro"),
                            ], width=6, id=f"{prefix}indice-referencia-otro-div", style={"display": "none", "marginTop": "10px"}),  
                            ]),
                        html.Br(),
                        dbc.Row([ 
                            dbc.Col([
                                 dbc.Label("Diferencial (%)"),
                                 dbc.Input(type="number", id=f"{prefix}input-diferencial", step=0.0001),
                            ], width=6),
                            dbc.Col([
                                 dbc.Label("Valor del tipo de interés anual (%)"),
                                 dbc.Input(type="number", id=f"{prefix}input-tipo-variable", step=0.0001),
                            ], width=6),
                        ]), 
                        html.Br(),
                        dbc.Row([
                            dbc.Col([
                                dbc.Label("Periodicidad de reprecio"),
                                dcc.Dropdown(id=f"{prefix}periodicidad-reprecio",
                                    options=get_periodicity_data(get_dropdown=True),
                                    placeholder="Selecciona la periodicidad"),
                            ], width=6), 
                            dbc.Col([
                                dbc.Label("Fecha del próximo reprecio"),
                                dbc.Input(type="date", id=f"{prefix}fch-reprecio"),   
                            ], width=6),
                            ] ),
                        html.Br(), 
                        
                        dbc.Row([
                            dbc.Col([
                                 dbc.Label("Suelo del tipo de interés (%)"),
                                 dbc.Input(type="number", id=f"{prefix}input-suelo", step=0.0001),
                            ], width=6),
                            dbc.Col([
                                 dbc.Label("Techo del tipo de interés (%)"),
                                 dbc.Input(type="number", id=f"{prefix}input-techo", step=0.0001),
                            ], width=6)
                            ] )
                        ], id=f"{prefix}campo-variable", style={"display": "none"}),

                    
                    # Campos para "Mixta"
                    html.Div([
                        html.Br(),
                        dbc.Row([
                            dbc.Col([
                                 dbc.Label("Tipo de interés anual inicial (%)"),
                                 dbc.Input(type="number", id=f"{prefix}input-tipo-inicial", step=0.0001),
                            ], width=6), 
                            dbc.Col([
                                dbc.Label("Fecha de fín del tipo de interés inicial"),
                                dbc.Input(type="date", id=f"{prefix}fch-fin-intinicial"),   
                            ], width=6),
                            ] ),
                        html.Br(),
                        dbc.Row([
                            dbc.Col([
                                 dbc.Label("Índice de referencia"),
                                 dcc.Dropdown(id=f"{prefix}dropdown-indice-referencia-mixta",
                                 options=get_indice_referencia_dropdown_options(get_dropdown=True),
                                 placeholder="Selecciona la modalidad de tipo de interés"),
                            ], width=6), 
                            dbc.Col([
                                dbc.Label("Otro índice de referencia"),
                                dbc.Input(type="text", id=f"{prefix}indice-referencia-mixta-otro"),
                            ], width=6, id=f"{prefix}indice-referencia-mixta-otro-div", style={"display": "none", "marginTop": "10px"}),  
                            ] ),
                        html.Br(),
                        dbc.Row([ 
                            dbc.Col([
                                 dbc.Label("Diferencial (%)"),
                                 dbc.Input(type="number", id=f"{prefix}input-diferencial-mixta", step=0.0001),
                            ], width=6),
                            dbc.Col([
                                 dbc.Label("Valor del tipo de interés anual (%)"),
                                 dbc.Input(type="number", id=f"{prefix}input-tipo-mixta", step=0.0001),
                            ], width=6),
                        ]), 
                        html.Br(),
                        
                        dbc.Row([
                            dbc.Col([
                                dbc.Label("Periodicidad de reprecio"),
                                dcc.Dropdown(id=f"{prefix}periodicidad-reprecio-mixta",
                                    options=get_periodicity_data(get_dropdown=True),
                                    placeholder="Selecciona la periodicidad"),
                            ], width=6), 
                            dbc.Col([
                                dbc.Label("Fecha del próximo reprecio"),
                                dbc.Input(type="date", id=f"{prefix}fch-reprecio-mixta"),   
                            ], width=6),
                            ] ),
                        html.Br(), 
                        
                        dbc.Row([
                            dbc.Col([
                                 dbc.Label("Suelo del tipo de interés (%)"),
                                 dbc.Input(type="number", id=f"{prefix}input-suelo-mixta", step=0.0001),
                            ], width=6),
                            dbc.Col([
                                 dbc.Label("Techo del tipo de interés (%)"),
                                 dbc.Input(type="number", id=f"{prefix}input-techo-mixta", step=0.0001),
                            ], width=6)
                            ] )
                        ], id=f"{prefix}campo-mixta", style={"display": "none"}),
    
                ], className="mb-4"),
                html.Br(),

                # Sección de BONIFICACIÓN DE TIPO DE INTERÉS
                html.Div([
                    html.H4("Bonificación de tipo de interés", className="mt-3"),
                    dbc.Row([ 
                        dbc.Col([
                            dbc.Label("Bonificaciones, seguro de vida (%)"),
                            dbc.Input(type="number", id=f"{prefix}bon-seguro", step=0.0001),
                        ], width=6),
                        dbc.Col([
                            dbc.Label("Bonificaciones, producto de inversión / fondo de pensiones (%)"),
                            dbc.Input(type="number", id=f"{prefix}bon-fondo", step=0.0001),
                        ], width=6), 
                    ]), 
                    html.Br(), 
                    dbc.Row([ 
                        dbc.Col([
                            dbc.Label("Bonificaciones, nómina / ingresos recurrentes"),
                            dbc.Input(type="number", id=f"{prefix}bon-normina", step=0.0001),
                        ], width=6),
                        dbc.Col([
                            dbc.Label("Bonificaciones, otros (%)"),
                            dbc.Input(type="number", id=f"{prefix}bon-otros", step=0.0001),
                        ], width=6), 
                    ]),   
                ], className="mb-4"),
                html.Br(),

                # Sección de STEP UP
                html.Div([
                    html.H4("Step up", className="mt-3"),
                    dbc.Row([ 
                        dbc.Col([
                            dbc.Label("Cláusula step up (%)"),
                            dbc.Input(type="number", id=f"{prefix}step-up", step=0.0001),
                        ], width=6),
                        dbc.Col([
                            dbc.Label("Importe de cartera bajo step up"),
                            dbc.Input(type="number", id=f"{prefix}importe-step-up", step=0.0001),
                        ], width=6), 
                    ]), 
                    html.Br(), 
                    dbc.Row([  
                        dbc.Col([
                            dbc.Label("Bajada máxima admitida bajo step up (%)"),
                            dbc.Input(type="number", id=f"{prefix}bajada-step-up", step=0.0001),
                        ], width=6), 
                    ]),   
                ], className="mb-4"),
                html.Br(),

                # Sección de AMORTIZACION
                html.Div([
                    html.H4("Amortización", className="mt-3"),
                    dbc.Row([ 
                        dbc.Col([
                            dbc.Label("Tipo de amortización"), 
                            dcc.Dropdown(id=f"{prefix}tipo-amortizacion",
                                 options=get_depreciation_rate_data(get_dropdown=True),
                                 placeholder="Selecciona el tipo de amortización"),
                        ], width=6),
                    ]), 
                    
                    # Campos para "A vencimiento"
                    html.Div([
                            html.Br(),
                            dbc.Row([  
                            dbc.Col([
                                dbc.Label("Periodicidad de cuotas de interés"), 
                                dcc.Dropdown(id=f"{prefix}periodicidad-interes",
                                    options=get_periodicity_data(get_dropdown=True),
                                    placeholder="Selecciona la periodicidad"),
                            ], width=6), 
                            dbc.Col([
                                dbc.Label("Periodicidad de cuotas de principal"), 
                                dcc.Dropdown(id=f"{prefix}periodicidad-principal",
                                    options=get_periodicity_data(get_dropdown=True),
                                    placeholder="Selecciona la periodicidad"),
                            ], width=6), 
                        ]), 
                        html.Br(), 
                        dbc.Row([  
                            dbc.Col([
                                dbc.Label("Fecha de la próxima cuota de principal"),
                                dbc.Input(type="date", id=f"{prefix}fch-principal"),
                            ], width=6),
                            dbc.Col([
                                dbc.Label("Fecha de la próxima cuota de intereses"),
                                dbc.Input(type="date", id=f"{prefix}fch-intereses"),
                            ], width=6),
                        ]),
                            ], id=f"{prefix}campo-vencimiento", style={"display": "none"}), 

                    # Campos para "Francesa"
                    html.Div([
                            html.Br(),
                            dbc.Row([  
                                dbc.Col([
                                    dbc.Label("Principal balloon (%)"),
                                    dbc.Input(type="number", id=f"{prefix}principal-ballon", step=0.0001),
                                ], width=6), 
                            ]),  
                            html.Br(), 
                            dbc.Row([  
                            dbc.Col([
                                dbc.Label("Periodicidad de cuotas de interés"),
                                dcc.Dropdown(id=f"{prefix}periodicidad-interes-fr",
                                    options=get_periodicity_data(get_dropdown=True),
                                    placeholder="Selecciona la periodicidad"),
                            ], width=6), 
                            dbc.Col([
                                dbc.Label("Periodicidad de cuotas de principal"),
                                dcc.Dropdown(id=f"{prefix}periodicidad-principal-fr",
                                    options=get_periodicity_data(get_dropdown=True),
                                    placeholder="Selecciona la periodicidad"),
                            ], width=6), 
                        ]), 
                        html.Br(), 
                        dbc.Row([  
                            dbc.Col([
                                dbc.Label("Fecha de la próxima cuota de principal"),
                                dbc.Input(type="date", id=f"{prefix}fch-principal-fr"),
                            ], width=6),
                            dbc.Col([
                                dbc.Label("Fecha de la próxima cuota de intereses"),
                                dbc.Input(type="date", id=f"{prefix}fch-intereses-fr"),
                            ], width=6),
                        ]),
                            ], id=f"{prefix}campo-francesa", style={"display": "none"}), 
 
                            
                ], className="mb-4"),
                html.Br(),

                # Sección de COMISIONES
                html.Div([
                    html.H4("Comisiones", className="mt-3"),
                    dbc.Row([ 
                        dbc.Col([
                            dbc.Label("Comisión de apertura (%)"),
                            dbc.Input(type="number", id=f"{prefix}com-apertura", step=0.0001),
                        ], width=6),
                        dbc.Col([
                            dbc.Label("Comisión de estudio (%)"),
                            dbc.Input(type="number", id=f"{prefix}com-estudio", step=0.0001),
                        ], width=6),
                    ]), 
                    html.Br(), 
                    dbc.Row([ 
                        dbc.Col([
                            dbc.Label("Comisión de mantenimiento (%)"),
                            dbc.Input(type="number", id=f"{prefix}com-mantenimiento", step=0.0001),
                        ], width=6),
                        dbc.Col([
                            dbc.Label("Periodicidad de la comisión de mantenimiento"),
                            dcc.Dropdown(id=f"{prefix}periodicidad-mantinimiento",
                                 options=get_periodicity_data(get_dropdown=True),
                                 placeholder="Selecciona la periodicidad"),
                        ], width=6), 
                    ]),
                    html.Br(),
                    dbc.Row([ 
                        dbc.Col([
                            dbc.Label("Fecha de la próxima cuota de mantenimiento"),
                            dbc.Input(type="date", id=f"{prefix}fch-com-mantenimiento"),
                        ], width=6),
                        dbc.Col([
                            dbc.Label("Comisión de no disposición (%)"),
                            dbc.Input(type="number", id=f"{prefix}com-no-disp", step=0.0001),
                        ], width=6),
                    ]), 
                    html.Br(), 
                    dbc.Row([ 
                        dbc.Col([
                            dbc.Label("Periodicidad de la comisión de no disposición"),
                            dcc.Dropdown(id=f"{prefix}periodicidad-no-disp",
                                 options=get_periodicity_data(get_dropdown=True),
                                 placeholder="Selecciona la periodicidad"),
                        ], width=6), 
                        dbc.Col([
                            dbc.Label("Fecha de la próxima comisión de no disposición"),
                            dbc.Input(type="date", id=f"{prefix}fch-com-nodisp"),
                        ], width=6),
                    ]),
                    html.Br(),
                    dbc.Row([ 
                        dbc.Col([
                            dbc.Label("Comisión de cambio de condiciones (%)"),
                            dbc.Input(type="number", id=f"{prefix}com-cambio", step=0.0001),
                        ], width=6),
                        dbc.Col([
                            dbc.Label("Comisión de cancelación parcial (%)"),
                            dbc.Input(type="number", id=f"{prefix}com-cancparcial", step=0.0001),
                        ], width=6),
                    ]), 
                    html.Br(),
                    dbc.Row([  
                        dbc.Col([
                            dbc.Label("Comisión de cancelación total (%)"),
                            dbc.Input(type="number", id=f"{prefix}com-canctotal", step=0.0001),
                        ], width=6),
                    ]), 
                ], className="mb-4"),
                html.Br(),

                # Sección de CONDICIONES DE LA GARANTÍA
                html.Div([
                    html.H4("Condiciones de la garantía", className="mt-3"),  
                    dbc.Row([ 
                        dbc.Col([
                            dbc.Label("Frecuencia de valoración"),
                            dcc.Dropdown(id=f"{prefix}freq-valoracion",
                                 options=get_periodicity_data(get_dropdown=True),
                                 placeholder="Selecciona la periodicidad"),
                        ], width=6), 
                        dbc.Col([
                            dbc.Label("Margin call (%)"),
                            dbc.Input(type="number", id=f"{prefix}margin-call", step=0.0001),
                        ], width=6),
                    ]),
                    html.Br(),
                    dbc.Row([ 
                        dbc.Col([
                            dbc.Label("Stop out (%)"),
                            dbc.Input(type="number", id=f"{prefix}stop-out", step=0.0001),
                        ], width=6),
                        dbc.Col([
                            dbc.Label("Valoración límite en euros, límite de prenda (%)"),
                            dbc.Input(type="number", id=f"{prefix}limit-valoracion", step=0.0001),
                        ], width=6),
                    ]),    
                ], className="mb-4"),
                html.Br(),  
                html.Div(
                    get_popup(id = "popup-fail-new-contract", text = "Error al guardar el contrato", type = "fail", is_open = False)    
                ), 
            ]),
            dbc.ModalFooter([
                boton_guardar, 
                boton_cerrar,
                boton_guardar_oculto,
                boton_cerrar_oculto
            ]),
        ], id=id_modal, size="xl", is_open=False),


def get_modal_delete_contract(modal_id="modal-confirmar-eliminacion"):
    """Modal de confirmación para eliminar contrato"""
    return dbc.Modal([
        dbc.ModalHeader(html.Strong("Eliminar contrato")),
        dbc.ModalBody("¿Estás seguro de que quieres eliminar este contrato?"),
        dbc.ModalFooter([
            dbc.Button("No", id="btn-cancelar-eliminar-contrato", color="secondary", className="me-2"),
            dbc.Button("Sí", id="btn-confirmar-eliminar-contrato", color="danger"),
        ])
    ], id=modal_id, centered=True, is_open=True)

def get_modal_eliminar_contrato():
    return dbc.Modal([
        dbc.ModalHeader(html.Strong("Eliminar contrato")),
        dbc.ModalBody("¿Estás seguro que quieres eliminar este contrato?"),
        dbc.ModalFooter([
            dbc.Button("No", id="btn-cancelar-eliminar-contract", color="secondary", className="me-2"),
            dbc.Button("Sí", id="btn-confirmar-eliminar-contract", color="danger"),
        ])
    ], id="modal-delete-contract", centered=True, is_open=True)


def _create_checklist(id_suffix, view_contract, options, value=None, switch=True):
    """Helper para crear checklist con soporte para view_contract"""
    if value is None:
        value = []
    
    base_props = {
        "options": options,
        "value": value,
        "id": id_suffix,
        "switch": switch
    }
    
    if view_contract:
        # Para modo vista, agregamos estilos que simulan disabled
        base_props.update({
            "inputStyle": {"pointer-events": "none", "opacity": "0.6"},
            "labelStyle": {"pointer-events": "none", "opacity": "0.6"},
            "style": {"cursor": "not-allowed"}
        })
    
    return dbc.Checklist(**base_props)


@dash.callback(
    Output("vista-banquero-otro-div", "style"),
    Input("vista-banquero", "value")
)
def mostrar_input_otro_banquero(selected_value):
    if selected_value == "otro": 
        return {"display": "block", "marginTop": "10px"}
    else: 
        return {"display": "none"}
    

@dash.callback(
    Output("banquero-otro-div", "style"),
    Input("banquero", "value")
)
def mostrar_input_otro_banquero(selected_value):
    if selected_value == "otro": 
        return {"display": "block", "marginTop": "10px"}
    else: 
        return {"display": "none"}
    

@dash.callback(
    Output("vista-oficina-otro-div", "style"),
    Input("vista-oficina", "value")
)
def mostrar_input_otro_oficina(selected_value):
    if selected_value == "otro": 
        return {"display": "block", "marginTop": "10px"}
    else: 
        return {"display": "none"}
    

@dash.callback(
    Output("oficina-otro-div", "style"),
    Input("oficina", "value")
)
def mostrar_input_otro_oficina(selected_value):
    if selected_value == "otro": 
        return {"display": "block", "marginTop": "10px"}
    else: 
        return {"display": "none"}
    

@dash.callback(
    Output("vista-uaprobacion-otro-div", "style"),
    Input("vista-usuario-aprobacion", "value")
)
def mostrar_input_otro_uaprobacion(selected_value):
    if selected_value == "otro": 
        return {"display": "block", "marginTop": "10px"}
    else: 
        return {"display": "none"}
    

@dash.callback(
    Output("uaprobacion-otro-div", "style"),
    Input("usuario-aprobacion", "value")
)
def mostrar_input_otro_uaprobacion(selected_value):
    if selected_value == "otro": 
        return {"display": "block", "marginTop": "10px"}
    else: 
        return {"display": "none"}
    

@dash.callback(
    Output("vista-uformalizacion-otro-div", "style"),
    Input("vista-usuario-formalizacion", "value")
)
def mostrar_input_otro_uformalizacion(selected_value):
    if selected_value == "otro": 
        return {"display": "block", "marginTop": "10px"}
    else: 
        return {"display": "none"}
    

@dash.callback(
    Output("uformalizacion-otro-div", "style"),
    Input("usuario-formalizacion", "value")
)
def mostrar_input_otro_uformalizacion(selected_value):
    if selected_value == "otro": 
        return {"display": "block", "marginTop": "10px"}
    else: 
        return {"display": "none"}
    

@dash.callback(
    Output("vista-indice-referencia-otro-div", "style"),
    Input("vista-dropdown-indice-referencia", "value")
)
def mostrar_input_otro_indice_ref(selected_value):
    if selected_value == "otro": 
        return {"display": "block", "marginTop": "10px"}
    else: 
        return {"display": "none"}
    

@dash.callback(
    Output("indice-referencia-otro-div", "style"),
    Input("dropdown-indice-referencia", "value")
)
def mostrar_input_otro_indice_ref(selected_value):
    if selected_value == "otro": 
        return {"display": "block", "marginTop": "10px"}
    else: 
        return {"display": "none"}
    
@dash.callback(
    Output("vista-indice-referencia-mixta-otro-div", "style"),
    Input("vista-dropdown-indice-referencia-mixta", "value")
)
def mostrar_input_otro_indice_ref_mixta(selected_value):
    if selected_value == "otro": 
        return {"display": "block", "marginTop": "10px"}
    else: 
        return {"display": "none"}
    

@dash.callback(
    Output("indice-referencia-mixta-otro-div", "style"),
    Input("dropdown-indice-referencia-mixta", "value")
)
def mostrar_input_otro_indice_ref_mixta(selected_value):
    if selected_value == "otro": 
        return {"display": "block", "marginTop": "10px"}
    else: 
        return {"display": "none"}