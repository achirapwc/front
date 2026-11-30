"""Ficha de una solicitud de admisión: Solicitud > Riesgos > Legal > Comité > Formalización.

Cada fase solo es editable cuando la solicitud está en el estado que le corresponde; el
resto se muestra en modo lectura. Tras cada acción la página se recarga (dcc.Location)
para pintar el nuevo estado, y todo queda registrado en el historial.
"""
import datetime as dt

import dash
import dash_bootstrap_components as dbc
from dash import Input, Output, State, ctx, dash_table, dcc, html, no_update

from src.components.Breadcrum.breadcrum import get_breadcrum
from src.components.Navbar.navbar import get_user_display, navbar_componente
from src.components.ui import empty_state, page_header, stepper, table_props, tabs
from src.services.admisiones import formato as f
from src.services.admisiones import store

TARGET_VIEW = "/admisiones/solicitud"
INVENTARIO = "/admisiones"
dash.register_page(__name__, path=TARGET_VIEW, title="Solicitud de admisión")

TABS = [("Solicitud", "solicitud"), ("Riesgos", "riesgos"), ("Legal", "legal"),
        ("Comité", "comite"), ("Formalización", "formalizacion"), ("Historial", "historial")]
PANES = [value for _, value in TABS]

RESPONSABLES_COMITE = ["Comité de Riesgos de Crédito", "Comité de Dirección", "Director de Riesgos", "Comisión Delegada"]


# ==========================================================================
# Piezas de presentación
# ==========================================================================

def _usuario():
    return get_user_display()[0]


def _url(sol_id, tab):
    return f"{TARGET_VIEW}?id={sol_id}&tab={tab}"


def campo(label, control, hint=None, wide=False):
    return html.Div(
        [dbc.Label(label, className="adm-field__label"), control,
         html.Small(hint, className="adm-field__hint") if hint else None],
        className="adm-field adm-field--wide" if wide else "adm-field",
    )


def grid(*children):
    return html.Div(list(children), className="adm-grid")


def bloque(titulo, children, hint=None):
    return html.Section(
        [html.Div([html.H3(titulo, className="adm-block__title"),
                   html.P(hint, className="adm-block__hint") if hint else None]),
         *(children if isinstance(children, list) else [children])],
        className="adm-block",
    )


def dato(label, value):
    vacio = value in (None, "", f.VACIO)
    return html.Div(
        [html.Dt(label, className="field__label"),
         html.Dd(f.VACIO if vacio else value, className="field__value field__value--empty" if vacio else "field__value")],
        className="field",
    )


def ficha(titulo, pares):
    return html.Section([html.H3(titulo, className="sheet__title"), html.Dl([dato(l, v) for l, v in pares], className="m-0")],
                        className="sheet__section")


def texto_largo(label, value):
    return html.Div([html.Div(label, className="adm-note__label"),
                     html.P(value or "Sin informar.", className="adm-note__text")], className="adm-note")


def veredicto(fase, datos):
    dictamen = datos.get("dictamen")
    if not dictamen:
        return None
    ok = dictamen == "OK"
    return html.Div(
        [html.I(className="fas fa-circle-check" if ok else "fas fa-circle-xmark"),
         html.Div([html.Strong(f"{fase}: {'favorable (OK)' if ok else 'desfavorable (KO)'}"),
                   html.Span(f"{datos.get('usuario') or ''} · {f.fecha_hora(datos.get('fecha'))}")])],
        className=f"adm-verdict adm-verdict--{'ok' if ok else 'ko'}",
    )


def pill_estado(estado):
    tono = store.ESTADO_TONO.get(estado, "")
    return html.Span([html.Span(className="adm-dot"), estado], className=f"pill pill--{tono}" if tono else "pill")


def mensaje(texto, color="danger"):
    return dbc.Alert(texto, color=color, className="adm-msg", dismissable=True)


def pendiente(fase):
    return empty_state(f"Esta fase se habilitará cuando la solicitud llegue a {fase}.", icon="fas fa-hourglass-half")


def acciones(*botones):
    return html.Div(list(botones), className="adm-actions")


def dictamen_radio(id_, value):
    return dbc.RadioItems(
        id=id_, value=value, inline=True, className="adm-radio",
        options=[{"label": "OK · favorable", "value": "OK"}, {"label": "KO · desfavorable", "value": "KO"}],
    )


def tabla_garantias(garantias, editable=False, id_="adm-g-tabla"):
    props = table_props(numeric_columns=["valor_mercado", "porcentaje", "haircut", "valor_pignorado", "valor_ajustado"])
    columnas = [
        {"name": "Tipo", "id": "tipo"},
        {"name": "Modalidad", "id": "modalidad"},
        {"name": "Cuenta / ISIN", "id": "identificador"},
        {"name": "Descripción", "id": "descripcion"},
        {"name": "Valor mercado (€)", "id": "valor_mercado", "type": "numeric", "format": _num(0)},
        {"name": "% pignorado", "id": "porcentaje", "type": "numeric", "format": _num(0)},
        {"name": "Haircut (%)", "id": "haircut", "type": "numeric", "format": _num(0)},
        {"name": "Valor pignorado (€)", "id": "valor_pignorado", "type": "numeric", "format": _num(0)},
        {"name": "Valor ajustado (€)", "id": "valor_ajustado", "type": "numeric", "format": _num(0)},
    ]
    # Tabla compacta: con 12 o más posiciones deben caber los importes sin desplazamiento lateral
    props["style_cell"].update({"fontSize": "13px", "padding": "8px 10px"})
    props["style_header"].update({"fontSize": "12px", "padding": "9px 10px", "whiteSpace": "normal"})
    conditional = props.pop("style_cell_conditional") + [
        {"if": {"column_id": "descripcion"}, "whiteSpace": "normal", "minWidth": "160px", "maxWidth": "240px"},
        {"if": {"column_id": "tipo"}, "whiteSpace": "normal", "minWidth": "110px", "maxWidth": "140px"},
    ]
    return dash_table.DataTable(
        id=id_, columns=columnas, data=garantias, editable=False, row_deletable=editable,
        style_cell_conditional=conditional, **props,
    )


def _num(decimales):
    from dash.dash_table.Format import Format, Scheme
    return Format(precision=decimales, scheme=Scheme.fixed).group(True).group_delimiter(".").decimal_delimiter(",")


# def resumen_garantias(garantias, importe):
#     garantias = [store.normalizar_garantia(g) for g in garantias or []]
#     pignorado = sum(g["valor_pignorado"] for g in garantias)
#     ajustado = sum(g["valor_ajustado"] for g in garantias)
#     importe = store.to_float(importe)
#     ltv = importe / pignorado * 100 if pignorado else None
#     ltv_aj = importe / ajustado * 100 if ajustado else None
#     fuera = ltv is not None and ltv > store.LTV_MAXIMO_POLITICA
#     return html.Div(
#         [
#             html.Span([html.Strong(len(garantias)), " garantía" if len(garantias) == 1 else " garantías"]),
#             html.Span(["Valor pignorado ", html.Strong(f.eur(pignorado))]),
#             html.Span(["Valor ajustado ", html.Strong(f.eur(ajustado))]),
#             html.Span(["LTV ", html.Strong(f.pct(ltv), className="text-danger" if fuera else None)]),
#             html.Span(["LTV ajustado ", html.Strong(f.pct(ltv_aj))]),
#         ],
#         className="adm-gsum",
#     )
def _item(label, valor, clase=None):
    return html.Div(
        [
            html.Div(label, style={"fontSize": "12px", "color": "#6b7280", "marginBottom": "2px"}),
            html.Div(valor, className=clase, style={"fontSize": "16px", "fontWeight": 600}),
        ],
        style={"minWidth": "150px"},
    )


def _fila_resumen(titulo, items, detalle=None, separador=False):
    estilo = {"display": "flex", "alignItems": "center", "flexWrap": "wrap", "gap": "12px 40px", "padding": "12px 0"}
    if separador:
        estilo["borderTop"] = "1px solid rgba(0,0,0,.1)"
    return html.Div(
        [
            html.Div(
                [
                    html.Div(titulo, style={"fontWeight": 700, "fontSize": "14px"}),
                    html.Div(detalle, style={"fontSize": "12px", "color": "#6b7280"}) if detalle else None,
                ],
                style={"width": "170px", "flexShrink": 0},
            ),
            *items,
        ],
        style=estilo,
    )


def resumen_garantias(garantias, importe, tipo_interes=None):
    garantias = [store.normalizar_garantia(g) for g in garantias or []]
    pignorado = sum(g["valor_pignorado"] for g in garantias)
    ajustado = sum(g["valor_ajustado"] for g in garantias)
    importe = store.to_float(importe)
    tipo_interes = store.to_float(tipo_interes) if tipo_interes not in (None, "") else None

    elegibilidad = ajustado / pignorado * 100 if pignorado else None
    ltv = importe / pignorado * 100 if pignorado else None
    ltv_aj = importe / ajustado * 100 if ajustado else None
    fuera = ltv is not None and ltv > store.LTV_MAXIMO_POLITICA

    n = len(garantias)

    return html.Div(
        [
            _fila_resumen(
                "Cartera",
                [
                    _item("Valor pignorado", f.eur(pignorado)),
                    _item("% elegibilidad", f.pct(elegibilidad)),
                    _item("LTV", f.pct(ltv), "text-danger" if fuera else None),
                ],
                detalle=f"{n} {'garantía' if n == 1 else 'garantías'}",
            ),
            _fila_resumen(
                "Concedible cliente",
                [
                    _item("Tipo de interés", f.pct(tipo_interes, 2)),
                    _item("Importe solicitado", f.eur(importe)),
                    _item("Valor ajustado", f.eur(ajustado)),
                    _item("LTV ajustado", f.pct(ltv_aj)),
                ],
                separador=True,
            ),
        ],
        className="adm-gsum",
        style={"display": "block"},
    )
# ==========================================================================
# Fase 1 · Solicitud
# ==========================================================================

def form_solicitud(sol):
    s = sol["solicitud"]
    cli, eco, op = s["cliente"], s["economicos"], s["operacion"]
    return html.Div([
        bloque("Banquero y oficina", grid(
            campo("Banquero", dbc.Input(id="adm-s-banquero", value=s.get("banquero"))),
            campo("Oficina", dbc.Input(id="adm-s-oficina", value=s.get("oficina"), placeholder="0000 · Ciudad")),
        )),
        bloque("Cliente", grid(
            campo("Nombre o razón social *", dbc.Input(id="adm-s-nombre", value=cli.get("nombre"))),
            campo("NIF / NIE / CIF *", dbc.Input(id="adm-s-documento", value=cli.get("documento"))),
            campo("Tipo de persona", dcc.Dropdown(id="adm-s-tipo-persona", options=["Física", "Jurídica"],
                                                  value=cli.get("tipo_persona"), clearable=False)),
            campo("País de residencia", dbc.Input(id="adm-s-residencia", value=cli.get("residencia"))),
            campo("Cliente desde", dcc.DatePickerSingle(id="adm-s-cliente-desde", date=cli.get("cliente_desde") or None,
                                                        display_format="DD/MM/YYYY", first_day_of_week=1)),
        )),
        bloque("Datos económicos", grid(
            campo("Ingresos anuales (€)", dbc.Input(id="adm-s-ingresos", type="number", min=0, value=eco.get("ingresos_anuales"))),
            campo("Patrimonio financiero (€)", dbc.Input(id="adm-s-patrimonio", type="number", min=0, value=eco.get("patrimonio_financiero"))),
            campo("Endeudamiento actual (€)", dbc.Input(id="adm-s-endeudamiento", type="number", min=0, value=eco.get("endeudamiento"))),
            campo("Rating interno", dbc.Input(id="adm-s-rating", value=eco.get("rating"), placeholder="Ej. A-")),
        )),
        bloque("Operación y finalidad", grid(
            campo("Producto", dcc.Dropdown(id="adm-s-producto", options=store.PRODUCTOS, value=op.get("producto"), clearable=False)),
            campo("Importe solicitado (€) *", dbc.Input(id="adm-s-importe", type="number", min=0, value=op.get("importe"))),
            campo("Divisa", dcc.Dropdown(id="adm-s-divisa", options=["EUR", "USD", "GBP", "CHF"], value=op.get("divisa"), clearable=False)),
            campo("Plazo (meses)", dbc.Input(id="adm-s-plazo", type="number", min=1, value=op.get("plazo_meses"))),
            campo("Tipo de interés (%)", dbc.Input(id="adm-s-interes", type="number", step=0.01, value=op.get("tipo_interes"))),
            campo("Finalidad", dcc.Dropdown(id="adm-s-finalidad", options=store.FINALIDADES, value=op.get("finalidad"), clearable=False)),
            campo("Detalle de la finalidad", dbc.Textarea(id="adm-s-detalle-finalidad", value=op.get("detalle_finalidad"), rows=2), wide=True),
        )),
        bloque(
            "Garantías a pignorar",
            [
                html.Div([
                    grid(
                        campo("Tipo de garantía", dcc.Dropdown(id="adm-g-tipo", options=store.TIPOS_GARANTIA,
                                                               value=store.TIPOS_GARANTIA[0], clearable=False)),
                        campo("Modalidad", dbc.RadioItems(id="adm-g-modalidad", options=store.MODALIDADES_GARANTIA,
                                                          value=store.MODALIDADES_GARANTIA[0], inline=True, className="adm-radio")),
                        campo("Cuenta / ISIN", dbc.Input(id="adm-g-identificador", placeholder="CV-0000-000000 o ES0000000000")),
                        campo("Descripción", dbc.Input(id="adm-g-descripcion")),
                    ),
                    html.Div(grid(
                        campo("Valor de mercado de la cartera (€)", dbc.Input(id="adm-g-valor", type="number", min=0)),
                        campo("% a pignorar", dbc.Input(id="adm-g-porcentaje", type="number", min=0, max=100, value=100)),
                    ), id="adm-g-pct-wrap"),
                    html.Div(grid(
                        campo("Nº de títulos", dbc.Input(id="adm-g-titulos", type="number", min=0)),
                        campo("Precio unitario (€)", dbc.Input(id="adm-g-precio", type="number", min=0, step=0.0001)),
                    ), id="adm-g-ind-wrap", style={"display": "none"}),
                    grid(
                        campo("Haircut (%)", dbc.Input(id="adm-g-haircut", type="number", min=0, max=100,
                                                       value=store.HAIRCUT_DEFECTO[store.TIPOS_GARANTIA[0]]),
                              hint="Propuesto según el tipo de activo; Riesgos puede revisarlo."),
                        html.Div(dbc.Button([html.I(className="fas fa-plus"), "Añadir garantía"], id="adm-g-add",
                                            color="secondary"), className="adm-field adm-field--button"),
                    ),
                    html.Div(id="adm-g-msg"),
                ], className="adm-gform"),
                tabla_garantias(s.get("garantias", []), editable=True),
                html.Div(resumen_garantias(s.get("garantias", []), op.get("importe"), op.get("tipo_interes")), id="adm-g-resumen"),
            ],
            hint="«% de cartera» pignora un porcentaje del valor de una cartera o cuenta; "
                 "«Individual» pignora un instrumento concreto (títulos × precio).",
        ),
        html.Div(id="adm-s-msg"),
        acciones(
            dbc.Button([html.I(className="fas fa-floppy-disk"), "Guardar borrador"], id="adm-s-guardar", color="secondary"),
            dbc.Button([html.I(className="fas fa-paper-plane"), "Enviar a Riesgos"], id="adm-s-enviar", color="primary"),
        ),
    ])


def ver_solicitud(sol):
    s = sol["solicitud"]
    cli, eco, op = s["cliente"], s["economicos"], s["operacion"]
    return html.Div([
        html.Div([
            ficha("Cliente", [("Nombre o razón social", cli.get("nombre")), ("Documento", cli.get("documento")),
                              ("Tipo de persona", cli.get("tipo_persona")), ("Residencia", cli.get("residencia")),
                              ("Cliente desde", f.fecha(cli.get("cliente_desde")))]),
            ficha("Operación", [("Producto", op.get("producto")), ("Importe", f.eur(op.get("importe"))),
                                ("Divisa", op.get("divisa")), ("Plazo", f"{op.get('plazo_meses') or '—'} meses"),
                                ("Tipo de interés", f.pct(op.get("tipo_interes"), 2)), ("Finalidad", op.get("finalidad")),
                                ("Detalle", op.get("detalle_finalidad"))]),
            ficha("Datos económicos", [("Ingresos anuales", f.eur(eco.get("ingresos_anuales"))),
                                       ("Patrimonio financiero", f.eur(eco.get("patrimonio_financiero"))),
                                       ("Endeudamiento", f.eur(eco.get("endeudamiento"))), ("Rating", eco.get("rating"))]),
            ficha("Gestión", [("Banquero", s.get("banquero")), ("Oficina", s.get("oficina")),
                              ("Creada", f.fecha_hora(sol.get("creada")))]),
        ], className="sheet"),
        bloque("Garantías", [tabla_garantias(s.get("garantias", []), id_="adm-g-tabla-ro"),
                             resumen_garantias(s.get("garantias", []), op.get("importe"), op.get("tipo_interes"))]),
    ])


# ==========================================================================
# Fase 2 · Riesgos
# ==========================================================================

def panel_metricas(sol):
    m = store.metricas(sol)
    eco = sol["solicitud"]["economicos"]
    fuera = m["ltv"] is not None and m["ltv"] > store.LTV_MAXIMO_POLITICA
    concentracion = {}
    for g in sol["solicitud"].get("garantias", []):
        g = store.normalizar_garantia(g)
        concentracion[g["tipo"]] = concentracion.get(g["tipo"], 0) + g["valor_pignorado"]
    total = sum(concentracion.values()) or 1
    return html.Div([
        ficha("Métricas de la operación", [
            ("Importe solicitado", f.eur(m["importe"])),
            ("Valor pignorado", f.eur(m["valor_pignorado"])),
            ("Valor ajustado (haircut)", f.eur(m["valor_ajustado"])),
            ("LTV actual", f.pct(m["ltv"])),
            ("LTV sobre valor ajustado", f.pct(m["ltv_ajustado"])),
            ("LTV máximo de política", f.pct(store.LTV_MAXIMO_POLITICA, 0)),
            ("Endeudamiento / ingresos", f.pct((store.to_float(eco.get("endeudamiento")) /
                                               store.to_float(eco.get("ingresos_anuales")) * 100)
                                              if store.to_float(eco.get("ingresos_anuales")) else None)),
        ]),
        html.Section([
            html.H3("Composición de la garantía", className="sheet__title"),
            *[html.Div([html.Div([html.Span(tipo), html.Strong(f.pct(valor / total * 100, 0))], className="adm-bar__row"),
                        html.Div(html.Span(className="adm-bar__fill", style={"width": f"{valor / total * 100:.1f}%"}),
                                 className="meter")], className="adm-bar")
              for tipo, valor in sorted(concentracion.items(), key=lambda kv: -kv[1])],
            dbc.Alert("El LTV actual supera el máximo de la política.", color="warning", className="mt-3 mb-0") if fuera else None,
        ], className="sheet__section"),
    ], className="sheet")


def form_riesgos(sol):
    r = sol.get("riesgos", {})
    m = store.metricas(sol)
    tipo_persona = sol["solicitud"]["cliente"].get("tipo_persona")
    return html.Div([
        panel_metricas(sol),
        bloque("Análisis del cliente", grid(
            campo("Segmento", dcc.Dropdown(id="adm-r-segmento", options=store.SEGMENTOS, clearable=False,
                                           value=r.get("segmento") or ("Empresas" if tipo_persona == "Jurídica" else "Banca privada"))),
            campo("Tipo de operación", dcc.Dropdown(id="adm-r-tipo-op", options=store.TIPOS_OPERACION, clearable=False,
                                                    value=r.get("tipo_operacion") or store.TIPOS_OPERACION[0])),
            campo("Análisis del cliente", dbc.Textarea(id="adm-r-analisis-cliente", rows=3, value=r.get("analisis_cliente"),
                                                       placeholder="Solvencia, capacidad de pago, vinculación, alertas…"), wide=True),
        )),
        bloque("Análisis de la garantía", grid(
            campo("LTV propuesto (%) *", dbc.Input(id="adm-r-ltv", type="number", min=0, max=100, step=0.1,
                                                   value=r.get("ltv_propuesto") if r.get("ltv_propuesto") is not None
                                                   else round(min(m["ltv"] or 0, store.LTV_MAXIMO_POLITICA), 1)),
                  hint=f"LTV actual {f.pct(m['ltv'])} · máximo de política {f.pct(store.LTV_MAXIMO_POLITICA, 0)}"),
            campo("Análisis de la garantía", dbc.Textarea(id="adm-r-analisis-garantia", rows=3, value=r.get("analisis_garantia"),
                                                          placeholder="Liquidez, volatilidad, concentración, divisa…"), wide=True),
        )),
        bloque("Conclusiones y dictamen", grid(
            campo("Conclusiones de Riesgos *", dbc.Textarea(id="adm-r-conclusiones", rows=3, value=r.get("conclusiones")), wide=True),
            campo("Dictamen *", dictamen_radio("adm-r-dictamen", r.get("dictamen")), wide=True),
        )),
        html.Div(id="adm-r-msg"),
        acciones(
            dbc.Button([html.I(className="fas fa-floppy-disk"), "Guardar análisis"], id="adm-r-guardar", color="secondary"),
            dbc.Button([html.I(className="fas fa-stamp"), "Emitir dictamen"], id="adm-r-emitir", color="primary"),
        ),
    ])


def ver_riesgos(sol):
    r = sol.get("riesgos", {})
    if not r.get("dictamen"):
        return pendiente("Riesgos")
    return html.Div([
        veredicto("Dictamen de Riesgos", r),
        html.Div([ficha("Clasificación", [("Segmento", r.get("segmento")), ("Tipo de operación", r.get("tipo_operacion")),
                                          ("LTV propuesto", f.pct(r.get("ltv_propuesto"))), ("Analista", r.get("usuario"))]),
                  html.Section([texto_largo("Análisis del cliente", r.get("analisis_cliente")),
                                texto_largo("Análisis de la garantía", r.get("analisis_garantia")),
                                texto_largo("Conclusiones", r.get("conclusiones"))], className="sheet__section")],
                 className="sheet"),
    ])


# ==========================================================================
# Fase 3 · Legal
# ==========================================================================

def form_legal(sol):
    lg = sol.get("legal", {})
    return html.Div([
        bloque("Checklist legal", dbc.Checklist(
            id="adm-l-checklist", value=lg.get("checklist") or [], className="adm-checklist",
            options=[{"label": texto, "value": clave} for clave, texto in store.CHECKLIST_LEGAL],
        ), hint="Para emitir un dictamen OK deben estar marcados todos los puntos salvo los que indican «si aplica»."),
        bloque("Observaciones y dictamen", grid(
            campo("Observaciones legales", dbc.Textarea(id="adm-l-observaciones", rows=4, value=lg.get("observaciones")), wide=True),
            campo("Dictamen *", dictamen_radio("adm-l-dictamen", lg.get("dictamen")), wide=True),
        )),
        html.Div(id="adm-l-msg"),
        acciones(
            dbc.Button([html.I(className="fas fa-file-pdf"), "Descargar dossier para Comité"], id="adm-l-pdf", color="secondary"),
            dbc.Button([html.I(className="fas fa-floppy-disk"), "Guardar revisión"], id="adm-l-guardar", color="secondary"),
            dbc.Button([html.I(className="fas fa-stamp"), "Emitir dictamen"], id="adm-l-emitir", color="primary"),
        ),
    ])


def ver_legal(sol):
    lg = sol.get("legal", {})
    if not lg.get("dictamen"):
        return pendiente("Legal")
    marcados = set(lg.get("checklist") or [])
    return html.Div([
        veredicto("Dictamen de Legal", lg),
        html.Div([
            html.Section([html.H3("Checklist legal", className="sheet__title"),
                          html.Ul([html.Li([html.I(className="fas fa-square-check" if k in marcados else "far fa-square"), t],
                                           className="is-on" if k in marcados else "")
                                   for k, t in store.CHECKLIST_LEGAL], className="adm-checks")], className="sheet__section"),
            html.Section([texto_largo("Observaciones", lg.get("observaciones"))], className="sheet__section"),
        ], className="sheet"),
    ])


# ==========================================================================
# Fase 4 · Comité
# ==========================================================================

def resumen_automatico(sol):
    s, m = sol["solicitud"], store.metricas(sol)
    op, cli = s["operacion"], s["cliente"]
    r = sol.get("riesgos", {})
    return (f"{cli.get('nombre')} solicita {str(op.get('producto') or '').lower()} por {f.eur(op.get('importe'))} "
            f"a {op.get('plazo_meses')} meses para {str(op.get('finalidad') or '').lower()}. "
            f"Garantía pignorada de {f.eur(m['valor_pignorado'])} ({m['n_garantias']} posiciones), valor ajustado "
            f"{f.eur(m['valor_ajustado'])} y LTV {f.pct(m['ltv'])} (propuesto por Riesgos {f.pct(r.get('ltv_propuesto'))}). "
            f"Riesgos y Legal emiten dictamen favorable.")


def form_comite(sol):
    c = sol.get("comite", {})
    m = store.metricas(sol)
    por_defecto = ["dict_riesgos", "dict_legal"] + (["ltv_politica"] if (m["ltv"] or 0) <= store.LTV_MAXIMO_POLITICA else [])
    return html.Div([
        html.Div([veredicto("Riesgos", sol.get("riesgos", {})), veredicto("Legal", sol.get("legal", {}))], className="adm-verdicts"),
        bloque("Resumen ejecutivo", campo("Resumen para el Comité *", dbc.Textarea(
            id="adm-c-resumen", rows=5, value=c.get("resumen_ejecutivo") or resumen_automatico(sol)), wide=True),
            hint="Propuesto automáticamente a partir de la solicitud y los dictámenes; puede editarse."),
        bloque("Validaciones", dbc.Checklist(
            id="adm-c-validaciones", value=c.get("validaciones") or por_defecto, className="adm-checklist",
            options=[{"label": t, "value": k} for k, t in store.VALIDACIONES_COMITE],
        )),
        bloque("Decisión", grid(
            campo("Responsable *", dcc.Dropdown(id="adm-c-responsable", options=RESPONSABLES_COMITE,
                                                value=c.get("responsable") or RESPONSABLES_COMITE[0], clearable=False)),
            campo("Fecha del comité", dcc.DatePickerSingle(id="adm-c-fecha", date=c.get("fecha_comite") or dt.date.today().isoformat(),
                                                           display_format="DD/MM/YYYY", first_day_of_week=1)),
            campo("Decisión *", dictamen_radio("adm-c-dictamen", c.get("dictamen")), wide=True),
        )),
        html.Div(id="adm-c-msg"),
        acciones(
            dbc.Button([html.I(className="fas fa-file-pdf"), "Descargar dossier"], id="adm-c-pdf", color="secondary"),
            dbc.Button([html.I(className="fas fa-gavel"), "Registrar decisión"], id="adm-c-emitir", color="primary"),
        ),
    ])


def ver_comite(sol):
    c = sol.get("comite", {})
    if not c.get("dictamen"):
        return pendiente("Comité")
    validadas = set(c.get("validaciones") or [])
    return html.Div([
        veredicto("Decisión del Comité", c),
        html.Div([
            html.Section([texto_largo("Resumen ejecutivo", c.get("resumen_ejecutivo"))], className="sheet__section"),
            html.Section([html.H3("Validaciones", className="sheet__title"),
                          html.Ul([html.Li([html.I(className="fas fa-square-check" if k in validadas else "far fa-square"), t],
                                           className="is-on" if k in validadas else "")
                                   for k, t in store.VALIDACIONES_COMITE], className="adm-checks"),
                          html.Dl([dato("Responsable", c.get("responsable")),
                                   dato("Fecha del comité", f.fecha(c.get("fecha_comite")))], className="m-0")],
                         className="sheet__section"),
        ], className="sheet"),
    ])


# ==========================================================================
# Fase 5 · Formalización
# ==========================================================================

def resumen_formalizacion(sol):
    s, m = sol["solicitud"], store.metricas(sol)
    return html.Div([
        ficha("Operación aprobada", [
            ("Cliente", s["cliente"].get("nombre")), ("Documento", s["cliente"].get("documento")),
            ("Producto", s["operacion"].get("producto")), ("Importe", f.eur(m["importe"])),
            ("Plazo", f"{s['operacion'].get('plazo_meses') or '—'} meses"),
            ("Tipo de interés", f.pct(s["operacion"].get("tipo_interes"), 2)),
        ]),
        ficha("Garantías y aprobaciones", [
            ("Garantías", f"{m['n_garantias']} posiciones · {f.eur(m['valor_pignorado'])}"),
            ("LTV propuesto por Riesgos", f.pct(sol.get("riesgos", {}).get("ltv_propuesto"))),
            ("Riesgos", sol.get("riesgos", {}).get("dictamen")), ("Legal", sol.get("legal", {}).get("dictamen")),
            ("Comité", f"{sol.get('comite', {}).get('dictamen') or '—'} · {sol.get('comite', {}).get('responsable') or ''}"),
            ("Fecha del comité", f.fecha(sol.get("comite", {}).get("fecha_comite"))),
        ]),
    ], className="sheet")


def form_formalizacion(sol):
    fm = sol.get("formalizacion", {})
    sugerido = fm.get("numero_contrato") or f"PIG-{sol['id'].split('-', 1)[1]}"
    juridica = sol["solicitud"]["cliente"].get("tipo_persona") == "Jurídica"
    return html.Div([
        resumen_formalizacion(sol),
        bloque("Datos de formalización", grid(
            campo("Número de contrato *", dbc.Input(id="adm-f-numero", value=sugerido)),
            campo("Fecha de firma *", dcc.DatePickerSingle(id="adm-f-fecha", date=fm.get("fecha_firma") or dt.date.today().isoformat(),
                                                            display_format="DD/MM/YYYY", first_day_of_week=1)),
            campo("Localidad de firma", dbc.Input(id="adm-f-localidad", value=fm.get("localidad") or store.localidad_oficina(sol))),
        ), hint="Al formalizar se da de alta el contrato en Gestión › Contratos y se vincula el cliente como titular."),
        bloque("Firma ante notario", [
            grid(
                campo("Notario autorizante", dbc.Input(id="adm-f-notario", value=fm.get("notario"), placeholder="D./D.ª nombre y apellidos")),
                campo("Apoderado del banco", dbc.Input(id="adm-f-apoderado", value=fm.get("apoderado_banco"),
                                                       placeholder="D./D.ª nombre y apellidos")),
            ),
            html.Div(grid(
                campo("Representante del cliente", dbc.Input(id="adm-f-representante", value=fm.get("representante"),
                                                             placeholder="D./D.ª nombre y apellidos")),
                campo("Cargo del representante", dbc.Input(id="adm-f-cargo", value=fm.get("cargo_representante"),
                                                           placeholder="Ej. administrador único")),
            ), style={"marginTop": "14px"} if juridica else {"display": "none"}),
        ], hint="Se usan en la póliza de prenda que se descarga tras formalizar. Pueden quedar en blanco y completarse en notaría."),
        html.Div(id="adm-f-msg"),
        acciones(
            dbc.Button([html.I(className="fas fa-file-signature"), "Formalizar y enviar a Contratos"], id="adm-f-formalizar", color="primary"),
        ),
    ])


def ver_formalizacion(sol):
    fm = sol.get("formalizacion", {})
    if sol["estado"] != store.ESTADO_FORMALIZADA:
        return pendiente("Formalización")
    alta_ok = bool(fm.get("contrato_id"))
    return html.Div([
        html.Div(
            [html.I(className="fas fa-circle-check"),
             html.Div([html.Strong(f"Operación formalizada · contrato {fm.get('numero_contrato')}"),
                       html.Span(f"{fm.get('usuario') or ''} · {f.fecha_hora(fm.get('fecha'))}")])],
            className="adm-verdict adm-verdict--ok",
        ),
        resumen_formalizacion(sol),
        bloque("Documento para notaría", [
            html.Dl([
                dato("Fecha de firma", f.fecha(fm.get("fecha_firma"))),
                dato("Localidad", fm.get("localidad") or store.localidad_oficina(sol)),
                dato("Notario autorizante", fm.get("notario")),
                dato("Apoderado del banco", fm.get("apoderado_banco")),
                *([dato("Representante del cliente", " · ".join(x for x in (fm.get("representante"), fm.get("cargo_representante")) if x))]
                  if sol["solicitud"]["cliente"].get("tipo_persona") == "Jurídica" else []),
            ], className="field-grid m-0"),
            acciones(
                dbc.Button([html.I(className="fas fa-file-signature"), "Descargar póliza de prenda (PDF)"],
                           id="adm-f-notaria", color="primary"),
            ),
        ], hint="Póliza por la que el cliente constituye prenda sobre las garantías a favor del banco. Banco y cliente "
                "la firman ante notario. Es un modelo: Asesoría Jurídica y el notario deben revisarlo antes de la firma."),
        bloque("Alta en Contratos", [
            html.P(fm.get("resultado_alta") or "Sin información de alta."),
            acciones(
                dcc.Link([html.I(className="fas fa-file-contract"), " Ir a Contratos"], href="/gestion/contratos", className="btn btn-secondary"),
                dcc.Link([html.I(className="fas fa-user-group"), " Ir a Clientes"], href="/gestion/clientes", className="btn btn-secondary"),
                None if alta_ok else dbc.Button([html.I(className="fas fa-rotate"), "Reintentar alta en Contratos"],
                                                id="adm-f-reintentar", color="primary"),
            ),
            html.Div(id="adm-f-msg-retry"),
        ]),
    ])


# ==========================================================================
# Historial
# ==========================================================================

def ver_historial(sol):
    items = []
    for h in reversed(sol.get("historial", [])):
        items.append(html.Li([
            html.Span(className=f"adm-tl__dot adm-tl__dot--{h['fase']}"),
            html.Div([
                html.Div([html.Strong(h["accion"]),
                          html.Span(store.FASE_LABELS.get(h["fase"], h["fase"]), className="pill")], className="adm-tl__head"),
                html.Div(f"{f.fecha_hora(h['fecha'])} · {h['usuario']}", className="adm-tl__meta"),
                html.P(h["detalle"], className="adm-tl__detail") if h.get("detalle") else None,
            ]),
        ], className="adm-tl__item"))
    return html.Div([
        bloque("Añadir comentario", [
            html.Div([dbc.Input(id="adm-h-comentario", placeholder="Comentario para el expediente"),
                      dbc.Button([html.I(className="fas fa-comment"), "Registrar"], id="adm-h-add", color="secondary")],
                     className="adm-inline"),
            html.Div(id="adm-h-msg"),
        ]),
        html.Ol(items, className="adm-tl"),
    ])


# ==========================================================================
# Layout
# ==========================================================================

def _panel_fase(sol, fase):
    actual = store.fase_actual(sol)
    if fase == "solicitud":
        return form_solicitud(sol) if actual == "solicitud" else ver_solicitud(sol)
    if fase == "riesgos":
        return form_riesgos(sol) if actual == "riesgos" else ver_riesgos(sol)
    if fase == "legal":
        return form_legal(sol) if actual == "legal" else ver_legal(sol)
    if fase == "comite":
        return form_comite(sol) if actual == "comite" else ver_comite(sol)
    if fase == "formalizacion":
        return form_formalizacion(sol) if actual == "formalizacion" else ver_formalizacion(sol)
    return ver_historial(sol)


def _paso_stepper(sol):
    estado = sol["estado"]
    if estado == store.ESTADO_FORMALIZADA:
        return len(store.FASES)
    if estado == store.ESTADO_DENEGADA:
        ultima = next((h["fase"] for h in reversed(sol["historial"]) if "Denegada" in h["accion"]), "riesgos")
        return store.FASES.index(ultima) if ultima in store.FASES else 0
    return store.FASES.index(store.fase_actual(sol))


def layout(id=None, tab=None, **kwargs):
    navbar = navbar_componente(url=INVENTARIO)
    sol = store.obtener(id) if id else None
    if sol is None:
        return html.Div([navbar, html.Div([
            page_header("Solicitud no encontrada", breadcrumb=get_breadcrum(
                ["home", "Solicitudes y admisiones", "Solicitud"], ["/inicio", INVENTARIO, INVENTARIO], "breadcrum-admisiones")),
            empty_state("No existe ninguna solicitud con ese identificador.", icon="fas fa-magnifying-glass"),
            html.Div(dcc.Link("Volver al inventario", href=INVENTARIO, className="btn btn-secondary mt-3")),
        ], className="content")])

    s = sol["solicitud"]
    m = store.metricas(sol)
    actual = store.fase_actual(sol)
    tab = tab if tab in PANES else (actual or ("formalizacion" if sol["estado"] == store.ESTADO_FORMALIZADA else "historial"))
    denegada = sol["estado"] == store.ESTADO_DENEGADA

    def tile(label, value, hint=None, ratio=None):
        meter = None
        if ratio is not None:
            meter = html.Div(html.Span(className="meter__fill" + (" meter__fill--over" if ratio > 1 else ""),
                                       style={"width": f"{min(ratio, 1) * 100:.1f}%"}), className="meter")
        return html.Div([html.Span(label, className="stat__label"), html.Span(value, className="stat__value"),
                         html.Span(hint, className="stat__hint") if hint else None, meter], className="stat")

    content = html.Div([
        dcc.Store(id="adm-sol-id", data=sol["id"]),
        dcc.Location(id="adm-nav", refresh=True),
        dcc.Download(id="adm-download"),
        page_header(
            s["cliente"].get("nombre") or "Nueva solicitud",
            eyebrow=f"Solicitud {sol['id']}",
            subtitle=f"{s['operacion'].get('producto')} · {f.eur(s['operacion'].get('importe'))} · "
                     f"Banquero: {s.get('banquero') or '—'}",
            breadcrumb=get_breadcrum(["home", "Solicitudes y admisiones", sol["id"]], ["/inicio", INVENTARIO, INVENTARIO],
                                     "breadcrum-admisiones"),
            actions=[
                pill_estado(sol["estado"]),
                dbc.Button([html.I(className="fas fa-file-pdf"), "Dossier PDF"], id="adm-pdf", color="secondary"),
                dcc.Link([html.I(className="fas fa-arrow-left"), " Inventario"], href=INVENTARIO, className="btn btn-secondary"),
            ],
        ),
        dbc.Alert([html.I(className="fas fa-circle-xmark me-2"),
                   "Solicitud denegada. El expediente queda cerrado y solo es consultable."],
                  color="danger") if denegada else None,
        stepper([store.FASE_LABELS[fz] for fz in store.FASES], _paso_stepper(sol)),
        html.Div([
            tile("Importe solicitado", f.eur_compacto(m["importe"]), f"{s['operacion'].get('plazo_meses') or '—'} meses"),
            tile("Valor pignorado", f.eur_compacto(m["valor_pignorado"]),
                 f"{m['n_garantias']} garantía" if m["n_garantias"] == 1 else f"{m['n_garantias']} garantías"),
            tile("Valor ajustado", f.eur_compacto(m["valor_ajustado"]), "Tras haircuts"),
            tile("LTV", f.pct(m["ltv"]), f"Máximo de política {f.pct(store.LTV_MAXIMO_POLITICA, 0)}",
                 ratio=(m["ltv"] or 0) / store.LTV_MAXIMO_POLITICA),
            tile("En el estado actual", f"{dias} día" if (dias := store.dias_en_estado(sol)) == 1 else f"{dias} días",
                 f"Desde {f.fecha(sol.get('estado_desde'))}"),
        ], className="grid grid--stats adm-kpis"),
        tabs("adm-tabs", tab, TABS),
        html.Div([
            html.Div(_panel_fase(sol, pane), id=f"adm-pane-{pane}",
                     className="adm-pane" if pane == tab else "adm-pane is-hidden")
            for pane in PANES
        ]),
    ], className="content")
    return html.Div([navbar, content])


# ==========================================================================
# Callbacks
# ==========================================================================

@dash.callback(
    [Output(f"adm-pane-{pane}", "className") for pane in PANES],
    Input("adm-tabs", "value"),
)
def cambiar_tab(tab):
    return ["adm-pane" if pane == tab else "adm-pane is-hidden" for pane in PANES]


# ---------------------------------------------------------------- garantías

@dash.callback(
    Output("adm-g-pct-wrap", "style"),
    Output("adm-g-ind-wrap", "style"),
    Input("adm-g-modalidad", "value"),
)
def modalidad_garantia(modalidad):
    individual = modalidad == "Individual"
    return {"display": "none" if individual else "block"}, {"display": "block" if individual else "none"}


@dash.callback(
    Output("adm-g-haircut", "value"),
    Input("adm-g-tipo", "value"),
    prevent_initial_call=True,
)
def haircut_por_tipo(tipo):
    return store.HAIRCUT_DEFECTO.get(tipo, 20.0)


@dash.callback(
    Output("adm-g-tabla", "data"),
    Output("adm-g-msg", "children"),
    Output("adm-g-identificador", "value"),
    Output("adm-g-descripcion", "value"),
    Output("adm-g-valor", "value"),
    Output("adm-g-titulos", "value"),
    Output("adm-g-precio", "value"),
    Input("adm-g-add", "n_clicks"),
    State("adm-g-tabla", "data"),
    State("adm-g-tipo", "value"),
    State("adm-g-modalidad", "value"),
    State("adm-g-identificador", "value"),
    State("adm-g-descripcion", "value"),
    State("adm-g-valor", "value"),
    State("adm-g-porcentaje", "value"),
    State("adm-g-titulos", "value"),
    State("adm-g-precio", "value"),
    State("adm-g-haircut", "value"),
    prevent_initial_call=True,
)
def anadir_garantia(n, data, tipo, modalidad, ident, desc, valor, porcentaje, titulos, precio, haircut):
    if not n:
        return (no_update,) * 7
    if not ident:
        return no_update, mensaje("Indica la cuenta, cartera o ISIN de la garantía."), *(no_update,) * 5
    if modalidad == "Individual" and not (store.to_float(titulos) > 0 and store.to_float(precio) > 0):
        return no_update, mensaje("En modalidad individual informa nº de títulos y precio."), *(no_update,) * 5
    if modalidad != "Individual" and not store.to_float(valor) > 0:
        return no_update, mensaje("Informa el valor de mercado de la cartera."), *(no_update,) * 5
    fila = store.normalizar_garantia({
        "tipo": tipo, "modalidad": modalidad, "identificador": ident, "descripcion": desc,
        "valor_mercado": valor, "porcentaje": porcentaje, "titulos": titulos, "precio": precio, "haircut": haircut,
    })
    return (data or []) + [fila], None, "", "", None, None, None


@dash.callback(
    Output("adm-g-resumen", "children"),
    Input("adm-g-tabla", "data"),
    Input("adm-s-importe", "value"),
)
def actualizar_resumen_garantias(data, importe):
    return resumen_garantias(data, importe)


# ---------------------------------------------------------------- 1 · solicitud

@dash.callback(
    Output("adm-nav", "href", allow_duplicate=True),
    Output("adm-s-msg", "children"),
    Input("adm-s-guardar", "n_clicks"),
    Input("adm-s-enviar", "n_clicks"),
    State("adm-sol-id", "data"),
    State("adm-s-banquero", "value"), State("adm-s-oficina", "value"),
    State("adm-s-nombre", "value"), State("adm-s-documento", "value"), State("adm-s-tipo-persona", "value"),
    State("adm-s-residencia", "value"), State("adm-s-cliente-desde", "date"),
    State("adm-s-ingresos", "value"), State("adm-s-patrimonio", "value"), State("adm-s-endeudamiento", "value"),
    State("adm-s-rating", "value"),
    State("adm-s-producto", "value"), State("adm-s-importe", "value"), State("adm-s-divisa", "value"),
    State("adm-s-plazo", "value"), State("adm-s-interes", "value"), State("adm-s-finalidad", "value"),
    State("adm-s-detalle-finalidad", "value"),
    State("adm-g-tabla", "data"),
    prevent_initial_call=True,
)
def guardar_solicitud(n_guardar, n_enviar, sol_id, banquero, oficina, nombre, documento, tipo_persona, residencia,
                      cliente_desde, ingresos, patrimonio, endeudamiento, rating, producto, importe, divisa, plazo,
                      interes, finalidad, detalle, garantias):
    if not (n_guardar or n_enviar):
        return no_update, no_update
    enviar = ctx.triggered_id == "adm-s-enviar"
    garantias = [store.normalizar_garantia(g) for g in (garantias or [])]

    if enviar:
        faltan = [nombre_campo for nombre_campo, valor in (
            ("nombre del cliente", nombre), ("documento", documento), ("importe", store.to_float(importe) > 0),
            ("al menos una garantía", bool(garantias))) if not valor]
        if faltan:
            return no_update, mensaje("Para enviar a Riesgos falta: " + ", ".join(faltan) + ".")

    if (store.obtener(sol_id) or {}).get("estado") != store.ESTADO_BORRADOR:
        return no_update, mensaje("La solicitud ya no está en borrador; recarga la página.")
    usuario = _usuario()
    with store.editar(sol_id) as sol:
        s = sol["solicitud"]
        s.update({"banquero": banquero, "oficina": oficina, "garantias": garantias})
        s["cliente"].update({"nombre": nombre, "documento": (documento or "").upper().strip(), "tipo_persona": tipo_persona,
                             "residencia": residencia, "cliente_desde": cliente_desde})
        s["economicos"].update({"ingresos_anuales": ingresos, "patrimonio_financiero": patrimonio,
                                "endeudamiento": endeudamiento, "rating": rating})
        s["operacion"].update({"producto": producto, "importe": importe, "divisa": divisa, "plazo_meses": plazo,
                               "tipo_interes": interes, "finalidad": finalidad, "detalle_finalidad": detalle})
        store.registrar(sol, usuario, "solicitud", "Datos de la solicitud guardados",
                        f"{len(garantias)} garantías · importe {f.eur(importe)}")
        if enviar:
            store.cambiar_estado(sol, store.ESTADO_RIESGOS, usuario, "solicitud", "Solicitud enviada a Riesgos")
    return _url(sol_id, "riesgos" if enviar else "solicitud"), None


# ---------------------------------------------------------------- 2 · riesgos

@dash.callback(
    Output("adm-nav", "href", allow_duplicate=True),
    Output("adm-r-msg", "children"),
    Input("adm-r-guardar", "n_clicks"),
    Input("adm-r-emitir", "n_clicks"),
    State("adm-sol-id", "data"),
    State("adm-r-segmento", "value"), State("adm-r-tipo-op", "value"), State("adm-r-analisis-cliente", "value"),
    State("adm-r-ltv", "value"), State("adm-r-analisis-garantia", "value"), State("adm-r-conclusiones", "value"),
    State("adm-r-dictamen", "value"),
    prevent_initial_call=True,
)
def guardar_riesgos(n_guardar, n_emitir, sol_id, segmento, tipo_op, an_cliente, ltv, an_garantia, conclusiones, dictamen):
    if not (n_guardar or n_emitir):
        return no_update, no_update
    emitir = ctx.triggered_id == "adm-r-emitir"
    if emitir:
        if dictamen not in ("OK", "KO"):
            return no_update, mensaje("Selecciona el dictamen (OK o KO).")
        if not conclusiones:
            return no_update, mensaje("Las conclusiones de Riesgos son obligatorias para emitir el dictamen.")
        if ltv in (None, ""):
            return no_update, mensaje("Indica el LTV propuesto.")
    if (store.obtener(sol_id) or {}).get("estado") != store.ESTADO_RIESGOS:
        return no_update, mensaje("La solicitud ya no está pendiente de Riesgos; recarga la página.")
    usuario = _usuario()
    with store.editar(sol_id) as sol:
        sol["riesgos"] = {
            "segmento": segmento, "tipo_operacion": tipo_op, "analisis_cliente": an_cliente,
            "ltv_propuesto": store.to_float(ltv, None), "analisis_garantia": an_garantia, "conclusiones": conclusiones,
            "dictamen": dictamen if emitir else None, "borrador_dictamen": dictamen,
            "usuario": usuario, "fecha": store._now(),
        }
        if not emitir:
            store.registrar(sol, usuario, "riesgos", "Análisis de Riesgos guardado", "Sin dictamen")
            return _url(sol_id, "riesgos"), None
        if dictamen == "OK":
            store.cambiar_estado(sol, store.ESTADO_LEGAL, usuario, "riesgos", f"Dictamen de Riesgos: OK · LTV propuesto {f.pct(ltv)}")
            return _url(sol_id, "legal"), None
        store.cambiar_estado(sol, store.ESTADO_DENEGADA, usuario, "riesgos", f"Dictamen de Riesgos: KO · {conclusiones}")
        return _url(sol_id, "riesgos"), None


# ---------------------------------------------------------------- 3 · legal

@dash.callback(
    Output("adm-nav", "href", allow_duplicate=True),
    Output("adm-l-msg", "children"),
    Input("adm-l-guardar", "n_clicks"),
    Input("adm-l-emitir", "n_clicks"),
    State("adm-sol-id", "data"),
    State("adm-l-checklist", "value"), State("adm-l-observaciones", "value"), State("adm-l-dictamen", "value"),
    prevent_initial_call=True,
)
def guardar_legal(n_guardar, n_emitir, sol_id, checklist, observaciones, dictamen):
    if not (n_guardar or n_emitir):
        return no_update, no_update
    emitir = ctx.triggered_id == "adm-l-emitir"
    checklist = checklist or []
    if emitir:
        if dictamen not in ("OK", "KO"):
            return no_update, mensaje("Selecciona el dictamen (OK o KO).")
        obligatorios = [t for k, t in store.CHECKLIST_LEGAL if k != "conyuge" and k not in checklist]
        if dictamen == "OK" and obligatorios:
            return no_update, mensaje("Para un dictamen OK falta validar: " + "; ".join(obligatorios) + ".")
        if dictamen == "KO" and not observaciones:
            return no_update, mensaje("Explica en las observaciones el motivo del KO.")
    if (store.obtener(sol_id) or {}).get("estado") != store.ESTADO_LEGAL:
        return no_update, mensaje("La solicitud ya no está pendiente de Legal; recarga la página.")
    usuario = _usuario()
    with store.editar(sol_id) as sol:
        sol["legal"] = {"checklist": checklist, "observaciones": observaciones, "dictamen": dictamen if emitir else None,
                        "borrador_dictamen": dictamen, "usuario": usuario, "fecha": store._now()}
        if not emitir:
            store.registrar(sol, usuario, "legal", "Revisión legal guardada", f"{len(checklist)} de {len(store.CHECKLIST_LEGAL)} puntos validados")
            return _url(sol_id, "legal"), None
        if dictamen == "OK":
            store.cambiar_estado(sol, store.ESTADO_COMITE, usuario, "legal", "Dictamen de Legal: OK · dossier listo para Comité")
            return _url(sol_id, "comite"), None
        store.cambiar_estado(sol, store.ESTADO_DENEGADA, usuario, "legal", f"Dictamen de Legal: KO · {observaciones}")
        return _url(sol_id, "legal"), None


# ---------------------------------------------------------------- 4 · comité

@dash.callback(
    Output("adm-nav", "href", allow_duplicate=True),
    Output("adm-c-msg", "children"),
    Input("adm-c-emitir", "n_clicks"),
    State("adm-sol-id", "data"),
    State("adm-c-resumen", "value"), State("adm-c-validaciones", "value"), State("adm-c-responsable", "value"),
    State("adm-c-fecha", "date"), State("adm-c-dictamen", "value"),
    prevent_initial_call=True,
)
def decision_comite(n, sol_id, resumen, validaciones, responsable, fecha, dictamen):
    if not n:
        return no_update, no_update
    if dictamen not in ("OK", "KO"):
        return no_update, mensaje("Selecciona la decisión del Comité (OK o KO).")
    if not resumen or not responsable:
        return no_update, mensaje("El resumen ejecutivo y el responsable son obligatorios.")
    validaciones = validaciones or []
    if dictamen == "OK" and len(validaciones) < len(store.VALIDACIONES_COMITE):
        pendientes = [t for k, t in store.VALIDACIONES_COMITE if k not in validaciones]
        return no_update, mensaje("Para aprobar deben estar todas las validaciones: falta " + "; ".join(pendientes) + ".")
    if (store.obtener(sol_id) or {}).get("estado") != store.ESTADO_COMITE:
        return no_update, mensaje("La solicitud ya no está pendiente de Comité; recarga la página.")
    usuario = _usuario()
    with store.editar(sol_id) as sol:
        sol["comite"] = {"resumen_ejecutivo": resumen, "validaciones": validaciones, "responsable": responsable,
                         "fecha_comite": fecha, "dictamen": dictamen, "usuario": usuario, "fecha": store._now()}
        if dictamen == "OK":
            store.cambiar_estado(sol, store.ESTADO_FORMALIZACION, usuario, "comite", f"Comité: aprobada · {responsable}")
            return _url(sol_id, "formalizacion"), None
        store.cambiar_estado(sol, store.ESTADO_DENEGADA, usuario, "comite", f"Comité: denegada · {responsable}")
        return _url(sol_id, "comite"), None


# ---------------------------------------------------------------- 5 · formalización

def _alta_contratos(sol_id, usuario):
    from src.services.admisiones.formalizacion import enviar_a_contratos
    sol = store.obtener(sol_id)
    resultado = enviar_a_contratos(sol)
    with store.editar(sol_id) as sol:
        sol["formalizacion"].update({"contrato_id": resultado["contrato_id"], "cliente_id": resultado["cliente_id"],
                                     "resultado_alta": resultado["mensaje"]})
        store.registrar(sol, usuario, "formalizacion",
                        "Alta en Contratos y Clientes" if resultado["ok"] else "Alta en Contratos pendiente",
                        resultado["mensaje"])
    return resultado


@dash.callback(
    Output("adm-nav", "href", allow_duplicate=True),
    Output("adm-f-msg", "children"),
    Input("adm-f-formalizar", "n_clicks"),
    State("adm-sol-id", "data"),
    State("adm-f-numero", "value"), State("adm-f-fecha", "date"), State("adm-f-localidad", "value"),
    State("adm-f-notario", "value"), State("adm-f-apoderado", "value"),
    State("adm-f-representante", "value"), State("adm-f-cargo", "value"),
    prevent_initial_call=True,
)
def formalizar(n, sol_id, numero, fecha, localidad, notario, apoderado, representante, cargo):
    if not n:
        return no_update, no_update
    if not numero or not fecha:
        return no_update, mensaje("El número de contrato y la fecha de firma son obligatorios.")
    if (store.obtener(sol_id) or {}).get("estado") != store.ESTADO_FORMALIZACION:
        return no_update, mensaje("La solicitud ya no está pendiente de formalización; recarga la página.")
    usuario = _usuario()
    with store.editar(sol_id) as sol:
        sol["formalizacion"] = {"numero_contrato": numero.strip(), "fecha_firma": fecha, "localidad": localidad,
                                "notario": notario, "apoderado_banco": apoderado, "representante": representante,
                                "cargo_representante": cargo, "usuario": usuario, "fecha": store._now()}
        store.cambiar_estado(sol, store.ESTADO_FORMALIZADA, usuario, "formalizacion",
                             f"Operación formalizada · contrato {numero.strip()}")
    _alta_contratos(sol_id, usuario)
    return _url(sol_id, "formalizacion"), None


@dash.callback(
    Output("adm-nav", "href", allow_duplicate=True),
    Output("adm-f-msg-retry", "children"),
    Input("adm-f-reintentar", "n_clicks"),
    State("adm-sol-id", "data"),
    prevent_initial_call=True,
)
def reintentar_alta(n, sol_id):
    if not n:
        return no_update, no_update
    resultado = _alta_contratos(sol_id, _usuario())
    if resultado["ok"]:
        return _url(sol_id, "formalizacion"), None
    return no_update, mensaje(resultado["mensaje"], "warning")


# ---------------------------------------------------------------- historial y PDF

@dash.callback(
    Output("adm-nav", "href", allow_duplicate=True),
    Output("adm-h-msg", "children"),
    Input("adm-h-add", "n_clicks"),
    State("adm-sol-id", "data"),
    State("adm-h-comentario", "value"),
    State("adm-tabs", "value"),
    prevent_initial_call=True,
)
def comentar(n, sol_id, comentario, tab):
    if not n:
        return no_update, no_update
    if not (comentario or "").strip():
        return no_update, mensaje("Escribe un comentario.", "warning")
    with store.editar(sol_id) as sol:
        store.registrar(sol, _usuario(), store.fase_actual(sol) or "formalizacion", "Comentario", comentario.strip())
    return _url(sol_id, "historial"), None


def _dossier(sol_id):
    from src.services.admisiones.dossier import generar_dossier
    usuario = _usuario()
    with store.editar(sol_id) as sol:
        store.registrar(sol, usuario, store.fase_actual(sol) or "formalizacion", "Dossier PDF descargado",
                        "Documento para presentar a Comité")
        contenido = generar_dossier(sol, usuario)
    return dcc.send_bytes(contenido, f"Dossier_{sol_id}.pdf")


# Un callback por botón: los de Legal y Comité solo existen en su fase
for _boton in ("adm-pdf", "adm-l-pdf", "adm-c-pdf"):
    @dash.callback(
        Output("adm-download", "data", allow_duplicate=True),
        Input(_boton, "n_clicks"),
        State("adm-sol-id", "data"),
        prevent_initial_call=True,
    )
    def descargar_dossier(n, sol_id):
        return _dossier(sol_id) if n else no_update


@dash.callback(
    Output("adm-download", "data", allow_duplicate=True),
    Input("adm-f-notaria", "n_clicks"),
    State("adm-sol-id", "data"),
    prevent_initial_call=True,
)
def descargar_poliza_notarial(n, sol_id):
    """Póliza de prenda para firmar ante notario. Solo existe el botón con la solicitud formalizada."""
    if not n:
        return no_update
    from src.services.admisiones.notaria import generar_documento_notarial
    with store.editar(sol_id) as sol:
        if sol["estado"] != store.ESTADO_FORMALIZADA:
            raise dash.exceptions.PreventUpdate
        store.registrar(sol, _usuario(), "formalizacion", "Póliza de prenda descargada",
                        "Documento para firma ante notario")
        contenido = generar_documento_notarial(sol)
        numero = (sol.get("formalizacion", {}).get("numero_contrato") or sol_id).replace("/", "-")
    return dcc.send_bytes(contenido, f"Poliza_prenda_{numero}.pdf")
