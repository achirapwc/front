import pandas as pd
import dash_bootstrap_components as dbc
from dash import  dcc, html
import math
from flask import current_app

from src.components.ui import field, format_date, format_number, sheet, stat_tile
 
def formatear_numero_simple(valor):
    if valor is None:
        return "N/A"
    try:
        s = f"{float(valor):,.2f}"   
        s = s.replace(',', 'X').replace('.', ',').replace('X', '.')
        return s
    except:
        return "N/A"
    
def datos_contrato_layout(detalles):
    if detalles is None or detalles.empty:
        current_app.logger.warning("No hay detalles a mostrar para este contrato.")
        return html.P("No hay detalles para mostrar.")
     
    columnas_a_multiplicar = ['DIFERENCIAL', 'VALOR_TIPO_INTERES_ANUAL', 'COMISION_APERTURA', 'COMISION_ESTUDIO',
        'COMISION_MANTENIMIENTO', 'COMISION_NO_DISPOSICION', 'COMISION_CAMBIO_CONDICIONES', 'COMISION_CANCELACION_PARCIAL',
        'COMISION_CANCELACION_TOTAL', 'MARGIN_CALL', 'STOP_OUT', 'TIPO_INTERES_ANUAL_INICIAL', 
        'SUELO_TIPO_INTERES', 'TECHO_TIPO_INTERES', 
        'BONIFICACION_SEGURO_VIDA', 'BONIFICACION_PRODUCTO_INVERSION', 'BONIFICACION_NOMINA', 'BONIFICACION_OTROS', 
        'CLAUSULA_STEP_UP', 'BAJADA_MAXIMA_STEP_UP', 'PRINCIPAL_BALLOON']  
    for col in columnas_a_multiplicar: 
        if col in detalles.columns: 
            detalles[col] = detalles[col].apply(lambda x: round(x * 100, 3) if pd.notna(x) else x)  
    

    # Obtener los datos del primer registro (asumiendo que solo hay uno, si no, debes manejarlo adecuadamente)
    detalle = detalles.iloc[0] 
 
    producto = detalle.get('PRODUCTO_RIESGOS', None)
    if producto in ['Aval financiero']: # 'Aval técnico'
        dispuesto = detalle.get('IMPORTE_CONCEDIDO_DIVISA', None)
    else:
        dispuesto = detalle.get('DISPUESTO', None)

    dispuesto_valor = dispuesto
    if dispuesto is None or (isinstance(dispuesto, float) and math.isnan(dispuesto)):
        dispuesto = 'N/A'
    else:
        dispuesto = formatear_numero_simple(dispuesto)


    # Modal para cambiar el estado del contrato
    (dbc.Modal(
            [dbc.ModalHeader("Cambiar el estado del contrato"),
                dbc.ModalBody(id="modal-body-estado"),
                dbc.ModalFooter(
                    [
                        dbc.Button(
                            "No",
                            id="cancelar-cambio-estado",
                            color="secondary",
                            className="ml-auto",
                        ),
                        dbc.Button(
                            "Sí", id="confirmar-cambio-estado", color="primary"
                        ),
                    ]
                ),
            ],
            id="modal-confirmar-estado",
            centered=True,
            is_open=False,
        ),
    )

    (dcc.Store(id="estado-seleccionado"),)
    (dcc.Store(id="modo-formulario-view", data="editar"),)

    def dato(clave):
        return detalle.get(clave, None) or None

    def dato_interes(clave, modalidades=('Variable', 'Mixta')):
        """Dato que solo aplica a determinadas modalidades de interés."""
        valor = detalle.get(clave, None)
        if pd.isna(valor) or detalle.get('MODALIDAD_TIPO_INTERES') not in modalidades:
            return None
        return valor

    def importe(clave):
        valor = detalle.get(clave, None)
        return None if valor is None or pd.isna(valor) else formatear_numero_simple(valor)

    balloon = None
    if detalle.get('TIPO_AMORTIZACION') in ['Francesa', 'Alemana']:
        balloon = detalle.get('PRINCIPAL_BALLOON', None)

    secciones = [
        ("Identificación", [
            field("Número de contrato", dato('NUMERO_CONTRATO')),
            field("Sistema fuente", dato('SISTEMA_FUENTE')),
            field("Secuencia", dato('SECUENCIA')),
        ]),
        ("Producto", [
            field("Producto de riesgos", dato('PRODUCTO_RIESGOS')),
            field("Subproducto de riesgos", dato('SUBPRODUCTO_RIESGOS')),
            field("Tipo de garantía", dato('TIPO_GARANTIA')),
            field("Destino de la operación", dato('DESTINO_OPERACION')),
            field("Divisa de la operación", dato('DIVISA_OPERACION')),
            field("Importe concedido en divisa", importe('IMPORTE_CONCEDIDO_DIVISA')),
            field("Importe concedido en euros", importe('IMPORTE_CONCEDIDO_EUROS')),
            field("Dispuesto", dispuesto),
            field("Plazo", dato('PLAZO')),
            field("Unidad del plazo", dato('UNIDAD_PLAZO')),
            field("Banquero", dato('BANQUERO')),
            field("Oficina", dato('OFICINA')),
        ]),
        ("Fechas", [
            field("Fecha de solicitud", dato('FECHA_SOLICITUD')),
            field("Fecha de aprobación", dato('FECHA_APROBACION')),
            field("Fecha de firma en notario", dato('FECHA_FIRMA_NOTARIO')),
            field("Fecha de formalización", dato('FECHA_FORMALIZACION')),
            field("Operación sin vencimiento", dato('OPERACION_SIN_VENCIMIENTO')),
            field("Fecha máxima de vencimiento", dato('FECHA_VENCIMIENTO')),
            field("Periodicidad de renovación tácita", dato('PERIODICIDAD_RENOVACION_TACTICA')),
            field("Fecha de próxima renovación tácita", dato('FECHA_PROXIMA_RENOVACION_TACTICA')),
        ]),
        ("Usuarios", [
            field("Usuario de aprobación", dato('USUARIO_RESPONSABLE')),
            field("Usuario de formalización", dato('USUARIO_FORMALIZACION')),
        ]),
        ("Tipo de interés", [
            field("Modalidad del tipo de interés", detalle.get('MODALIDAD_TIPO_INTERES', None)),
            field("Tipo de interés anual inicial (%)", dato_interes('TIPO_INTERES_ANUAL_INICIAL')),
            field("Fecha de fin del tipo de interés inicial", dato_interes('FECHA_FIN_TIPO_INTERES_INICIAL')),
            field("Índice de referencia", dato_interes('INDICE_REFERENCIA')),
            field("Diferencial (%)", dato_interes('DIFERENCIAL')),
            field("Valor del tipo de interés anual (%)", dato_interes('VALOR_TIPO_INTERES_ANUAL', ('Variable', 'Mixta', 'Fijo'))),
            field("Periodicidad de reprecio", dato_interes('PERIODICIDAD_REPRECIO')),
            field("Fecha del próximo reprecio", dato_interes('FECHA_PROXIMO_REPRECIO')),
            field("Suelo del tipo de interés (%)", dato_interes('SUELO_TIPO_INTERES')),
            field("Techo del tipo de interés (%)", dato_interes('TECHO_TIPO_INTERES')),
        ]),
        ("Bonificaciones de tipo de interés", [
            field("Seguro de vida (%)", dato('BONIFICACION_SEGURO_VIDA')),
            field("Producto de inversión / fondo de pensiones (%)", dato('BONIFICACION_PRODUCTO_INVERSION')),
            field("Nómina / ingresos recurrentes (%)", dato('BONIFICACION_NOMINA')),
            field("Otros (%)", dato('BONIFICACION_OTROS')),
        ]),
        ("Step up", [
            field("Cláusula step up (%)", dato('CLAUSULA_STEP_UP')),
            field("Importe de cartera bajo step up", dato('IMPORTE_CARTERA_STEP_UP')),
            field("Bajada máxima admitida bajo step up (%)", dato('BAJADA_MAXIMA_STEP_UP')),
        ]),
        ("Amortización", [
            field("Tipo de amortización", dato('TIPO_AMORTIZACION')),
            field("Principal balloon (%)", balloon),
            field("Periodicidad de cuotas de interés", dato('FRECUENCIA')),
            field("Periodicidad de cuotas de principal", dato('PERIODICIDAD_CUOTAS_PRINCIPAL')),
            field("Fecha de la próxima cuota de principal", dato('FECHA_PROXIMA_CUOTA_PRINCIPAL')),
            field("Fecha de la próxima cuota de intereses", dato('FECHA_PROXIMA_CUOTA_INTERESES')),
        ]),
        ("Comisiones", [
            field("Comisión de apertura (%)", detalle.get('COMISION_APERTURA', None)),
            field("Comisión de estudio (%)", detalle.get('COMISION_ESTUDIO', None)),
            field("Comisión de mantenimiento (%)", detalle.get('COMISION_MANTENIMIENTO', None)),
            field("Periodicidad de la comisión de mantenimiento", detalle.get('PERIODICIDAD_COMISION_MANTENIMIENTO', None)),
            field("Fecha de la próxima comisión de mantenimiento", detalle.get('FECHA_PROXIMA_COMISION_MANTENIMIENTO', None)),
            field("Comisión de no disposición (%)", detalle.get('COMISION_NO_DISPOSICION', None)),
            field("Periodicidad de la comisión de no disposición", detalle.get('PERIODICIDAD_COMISION_NO_DISPOSICION', None)),
            field("Fecha de la próxima comisión de no disposición", detalle.get('FECHA_PROXIMA_COMISION_NO_DISPOSICION', None)),
            field("Comisión de cambio de condiciones (%)", detalle.get('COMISION_CAMBIO_CONDICIONES', None)),
            field("Comisión de cancelación parcial (%)", detalle.get('COMISION_CANCELACION_PARCIAL', None)),
            field("Comisión de cancelación total (%)", detalle.get('COMISION_CANCELACION_TOTAL', None)),
        ]),
        ("Condiciones de la garantía", [
            field("Frecuencia de valoración", detalle.get('FRECUENCIA_VALORACION', None)),
            field("Margin call (%)", detalle.get('MARGIN_CALL', None)),
            field("Stop out (%)", detalle.get('STOP_OUT', None)),
            field("Valoración límite en euros, límite de prenda", importe('VALORACION_LIMITE_EUROS')),
        ]),
    ]

    return html.Div([get_resumen_contrato(detalle, dispuesto_valor), sheet(secciones)])


def get_resumen_contrato(detalle, dispuesto):
    """Las cuatro cifras que se consultan primero, sobre la ficha completa."""
    divisa = detalle.get('DIVISA_OPERACION', None) or ""
    divisa = "€" if divisa == "EUR" else divisa
    concedido = detalle.get('IMPORTE_CONCEDIDO_DIVISA', None)
    tiene_dispuesto = dispuesto is not None and not pd.isna(dispuesto)

    ratio = None
    if tiene_dispuesto and concedido and not pd.isna(concedido):
        ratio = float(dispuesto) / float(concedido)

    interes = detalle.get('VALOR_TIPO_INTERES_ANUAL', None)
    vencimiento = detalle.get('FECHA_VENCIMIENTO', None)
    sin_vencimiento = detalle.get('OPERACION_SIN_VENCIMIENTO', None) is True

    return html.Div(
        [
            stat_tile(
                "Importe concedido",
                "—" if concedido is None or pd.isna(concedido) else f"{format_number(concedido)} {divisa}",
                hint=detalle.get('PRODUCTO_RIESGOS', None),
            ),
            stat_tile(
                "Dispuesto",
                f"{format_number(dispuesto)} {divisa}" if tiene_dispuesto else "—",
                hint=None if ratio is None else f"{format_number(ratio * 100)} % del concedido",
                ratio=ratio,
            ),
            stat_tile(
                "Tipo de interés anual",
                "—" if interes is None or pd.isna(interes) else f"{format_number(interes, 2)} %",
                hint=detalle.get('MODALIDAD_TIPO_INTERES', None),
            ),
            stat_tile(
                "Vencimiento",
                "Sin vencimiento" if sin_vencimiento else ("—" if not vencimiento else format_date(vencimiento)),
                hint=detalle.get('SUBPRODUCTO_RIESGOS', None),
            ),
        ],
        className="grid grid--stats mb-3",
    )


def get_modal_eliminar_contrato():
    return dbc.Modal(
        [
            dbc.ModalHeader(html.Strong("Eliminar contrato")),
            dbc.ModalBody("¿Estás seguro que quieres eliminar este contrato?"),
            dbc.ModalFooter(
                [
                    dbc.Button(
                        "No",
                        id="btn-cancelar-eliminar-contract",
                        color="secondary",
                        className="me-2",
                    ),
                    dbc.Button(
                        "Sí", id="btn-confirmar-eliminar-contract", color="danger"
                    ),
                ]
            ),
        ],
        id="modal-delete-contract",
        centered=True,
        is_open=True,
    )