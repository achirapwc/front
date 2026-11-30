"""Solicitudes y admisiones: inventario del workflow de admisión de préstamos pignorados."""
import dash
import dash_bootstrap_components as dbc
from dash import ALL, Input, Output, State, ctx, dash_table, dcc, html, no_update
from dash.dash_table.Format import Format, Scheme

from src.components.Breadcrum.breadcrum import get_breadcrum
from src.components.Navbar.navbar import get_user_display, navbar_componente
from src.components.ui import page_header, table_props
from src.services.admisiones import formato as f
from src.services.admisiones import store

TARGET_VIEW = "/admisiones"
DETALLE_VIEW = "/admisiones/solicitud"
dash.register_page(__name__, path=TARGET_VIEW, title="Solicitudes y admisiones")

BREADCRUMB_NAMES = ["home", "Admisión", "Solicitudes y admisiones"]
BREADCRUMB_URLS = ["/inicio", TARGET_VIEW, TARGET_VIEW]

FASES_PIPELINE = [
    (store.ESTADO_BORRADOR, "Solicitud", "fas fa-pen-to-square"),
    (store.ESTADO_RIESGOS, "Riesgos", "fas fa-scale-balanced"),
    (store.ESTADO_LEGAL, "Legal", "fas fa-gavel"),
    (store.ESTADO_COMITE, "Comité", "fas fa-people-group"),
    (store.ESTADO_FORMALIZACION, "Formalización", "fas fa-file-signature"),
]

ESTADO_COLORES = {
    store.ESTADO_BORRADOR: ("var(--line)", "var(--text-2)"),
    store.ESTADO_RIESGOS: ("var(--info-soft)", "var(--info)"),
    store.ESTADO_LEGAL: ("var(--info-soft)", "var(--info)"),
    store.ESTADO_COMITE: ("var(--warning-soft)", "var(--warning)"),
    store.ESTADO_FORMALIZACION: ("var(--warning-soft)", "var(--warning)"),
    store.ESTADO_FORMALIZADA: ("var(--success-soft)", "var(--success)"),
    store.ESTADO_DENEGADA: ("var(--danger-soft)", "var(--danger)"),
}


def _numero(decimales):
    """Formato numérico español para DataTable: 1.234.567,8"""
    return (Format(precision=decimales, scheme=Scheme.fixed)
            .group(True).group_delimiter(".").decimal_delimiter(","))


def _filas(solicitudes):
    filas = []
    for sol in solicitudes:
        s = sol["solicitud"]
        m = store.metricas(sol)
        filas.append({
            "id": f"[{sol['id']}]({DETALLE_VIEW}?id={sol['id']})",
            "id_raw": sol["id"],
            "cliente": s["cliente"].get("nombre") or "(sin nombre)",
            "banquero": s.get("banquero") or "",
            "producto": s["operacion"].get("producto") or "",
            "importe": m["importe"],
            "ltv": round(m["ltv"], 1) if m["ltv"] is not None else None,
            "estado": sol["estado"],
            "dias": store.dias_en_estado(sol),
            "actualizada": f.fecha_hora(sol.get("actualizada")),
            "actualizada_iso": sol.get("actualizada") or "",
        })
    return filas


def _pipeline(solicitudes):
    tarjetas = []
    for estado, etiqueta, icono in FASES_PIPELINE:
        grupo = [s for s in solicitudes if s["estado"] == estado]
        importe = sum(store.metricas(s)["importe"] for s in grupo)
        tarjetas.append(
            html.Button(
                [
                    html.Span([html.I(className=icono), etiqueta], className="adm-pipe__label"),
                    html.Span(len(grupo), className="adm-pipe__count"),
                    html.Span(f.eur_compacto(importe) if grupo else "Sin solicitudes", className="adm-pipe__hint"),
                ],
                id={"type": "adm-pipe", "estado": estado},
                n_clicks=0,
                className="adm-pipe__item",
                title=f"Filtrar por «{estado}»",
            )
        )
    return html.Div(tarjetas, className="adm-pipe")


def _resumen(solicitudes):
    en_curso = [s for s in solicitudes if s["estado"] in store.ESTADOS_EN_CURSO]
    formalizadas = [s for s in solicitudes if s["estado"] == store.ESTADO_FORMALIZADA]
    denegadas = [s for s in solicitudes if s["estado"] == store.ESTADO_DENEGADA]
    importe_curso = sum(store.metricas(s)["importe"] for s in en_curso)
    importe_form = sum(store.metricas(s)["importe"] for s in formalizadas)
    cerradas = len(formalizadas) + len(denegadas)
    tasa = (len(formalizadas) / cerradas * 100) if cerradas else None

    def tile(label, value, hint):
        return html.Div(
            [html.Span(label, className="stat__label"), html.Span(value, className="stat__value"),
             html.Span(hint, className="stat__hint")],
            className="stat",
        )

    return html.Div(
        [
            tile("En curso", len(en_curso), f"{f.eur_compacto(importe_curso)} en tramitación"),
            tile("Formalizadas", len(formalizadas), f"{f.eur_compacto(importe_form)} enviados a Contratos"),
            tile("Denegadas", len(denegadas), "KO en Riesgos, Legal o Comité"),
            tile("Tasa de aprobación", f.pct(tasa, 0), "Sobre solicitudes cerradas"),
        ],
        className="grid grid--stats",
    )


def layout(**kwargs):
    solicitudes = store.listar()
    banqueros = sorted({s["solicitud"].get("banquero") for s in solicitudes if s["solicitud"].get("banquero")})
    props = table_props(numeric_columns=["importe", "ltv", "dias"])
    conditional = props.pop("style_data_conditional")
    for estado, (fondo, color) in ESTADO_COLORES.items():
        conditional.append({
            "if": {"column_id": "estado", "filter_query": f'{{estado}} = "{estado}"'},
            "backgroundColor": fondo, "color": color, "fontWeight": 600,
        })
    conditional.append({"if": {"column_id": "dias", "filter_query": "{dias} > 7"}, "color": "var(--danger)", "fontWeight": 600})

    content = html.Div(
        html.Div(
        [
            dcc.Location(id="adm-inv-nav", refresh=True),
            page_header(
                "Solicitudes y admisiones",
                eyebrow="Workflow de admisión",
                subtitle="Inventario de solicitudes de préstamos pignorados: de la petición del banquero a la "
                         "formalización, pasando por Riesgos, Legal y Comité.",
                breadcrumb=get_breadcrum(BREADCRUMB_NAMES, BREADCRUMB_URLS, "breadcrum-admisiones"),
                actions=[
                    dbc.Button([html.I(className="fas fa-plus"), "Nueva solicitud"], id="adm-nueva", color="primary"),
                ],
            ),
            _resumen(solicitudes),
            html.H2("Solicitudes por fase", className="section-title"),
            _pipeline(solicitudes),
            html.Section(
                [
                    html.Div(
                        [
                            html.Div(
                                [html.H2("Inventario", className="panel__title"),
                                 html.P(id="adm-inv-contador", className="panel__hint")],
                            ),
                            html.Div(
                                [
                                    dbc.Input(id="adm-inv-buscar", placeholder="Buscar por ID, cliente o banquero",
                                              type="search", debounce=True, className="adm-filter__search"),
                                    dcc.Dropdown(id="adm-inv-estado", options=store.ESTADOS, multi=True,
                                                 placeholder="Estado", className="adm-filter__dd"),
                                    dcc.Dropdown(id="adm-inv-banquero", options=banqueros, multi=True,
                                                 placeholder="Banquero", className="adm-filter__dd"),
                                    dbc.Button([html.I(className="fas fa-xmark"), "Limpiar"], id="adm-inv-limpiar",
                                               color="secondary", outline=True),
                                ],
                                className="adm-filter",
                            ),
                        ],
                        className="panel__head adm-inv-head",
                    ),
                    dash_table.DataTable(
                        id="adm-inv-tabla",
                        columns=[
                            {"name": "Solicitud", "id": "id", "presentation": "markdown"},
                            {"name": "Cliente", "id": "cliente"},
                            {"name": "Banquero", "id": "banquero"},
                            {"name": "Producto", "id": "producto"},
                            {"name": "Importe (€)", "id": "importe", "type": "numeric", "format": _numero(0)},
                            {"name": "LTV (%)", "id": "ltv", "type": "numeric", "format": _numero(1)},
                            {"name": "Estado", "id": "estado"},
                            {"name": "Días en estado", "id": "dias", "type": "numeric"},
                            {"name": "Última actualización", "id": "actualizada"},
                        ],
                        data=_filas(solicitudes),
                        sort_action="native",
                        page_action="native",
                        page_size=12,
                        markdown_options={"link_target": "_self"},
                        style_data_conditional=conditional,
                        **props,
                    ),
                ],
                className="panel adm-inv",
            ),
        ],),
        className="content",
    )
    return html.Div([navbar_componente(url=TARGET_VIEW), content])


@dash.callback(
    Output("adm-inv-tabla", "data"),
    Output("adm-inv-contador", "children"),
    Input("adm-inv-buscar", "value"),
    Input("adm-inv-estado", "value"),
    Input("adm-inv-banquero", "value"),
)
def filtrar(texto, estados, banqueros):
    filas = _filas(store.listar())
    if texto:
        t = texto.strip().lower()
        filas = [r for r in filas if t in r["id_raw"].lower() or t in r["cliente"].lower() or t in r["banquero"].lower()]
    if estados:
        filas = [r for r in filas if r["estado"] in estados]
    if banqueros:
        filas = [r for r in filas if r["banquero"] in banqueros]
    total = len(filas)
    return filas, f"{total} solicitud{'es' if total != 1 else ''}"


@dash.callback(
    Output("adm-inv-estado", "value"),
    Output("adm-inv-buscar", "value"),
    Output("adm-inv-banquero", "value"),
    Input({"type": "adm-pipe", "estado": ALL}, "n_clicks"),
    Input("adm-inv-limpiar", "n_clicks"),
    prevent_initial_call=True,
)
def filtrar_por_fase(_clicks, _limpiar):
    trigger = ctx.triggered_id
    if trigger == "adm-inv-limpiar":
        return None, "", None
    if isinstance(trigger, dict) and ctx.triggered[0]["value"]:
        return [trigger["estado"]], no_update, no_update
    return no_update, no_update, no_update


@dash.callback(
    Output("adm-inv-nav", "href"),
    Input("adm-nueva", "n_clicks"),
    prevent_initial_call=True,
)
def nueva_solicitud(n_clicks):
    if not n_clicks:
        return no_update
    usuario, _ = get_user_display()
    sol_id = store.crear(usuario)
    return f"{DETALLE_VIEW}?id={sol_id}&tab=solicitud"


@dash.callback(
    Output("url", "href", allow_duplicate=True),
    Input({"type": "breadcrum-admisiones", "index": ALL}, "n_clicks"),
    State({"type": "breadcrum-admisiones", "index": ALL}, "title"),
    prevent_initial_call=True,
)
def navegar_breadcrumb(n_clicks, hrefs):
    trigger = ctx.triggered_id
    if not trigger or not any(n_clicks):
        return no_update
    return hrefs[trigger["index"]]
