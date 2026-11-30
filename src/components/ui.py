"""Piezas de interfaz compartidas por todas las vistas.

Solo contiene presentación: ningún helper accede a datos ni registra callbacks.
Los colores y medidas salen de los tokens de assets/style.css.
"""
import datetime
import re
from typing import Iterable, Optional, Sequence

from dash import dcc, html


SIMULATOR_STEPS = ["Punto de partida", "Instrumentos", "Parámetros y resultados"]
EMPTY_VALUE = "—"
_EMPTY_MARKERS = (None, "", "N/A", "None", "nan", "NaT")
_ISO_DATE = re.compile(r"\d{4}-\d{2}-\d{2}")


# --------------------------------------------------------------------------
# Formato
# --------------------------------------------------------------------------

def format_number(value, decimals=0) -> str:
    """Número en formato español: 1.234,56"""
    text = f"{value:,.{decimals}f}"
    return text.replace(",", "X").replace(".", ",").replace("X", ".")


def format_compact_eur(value) -> str:
    """Importe abreviado para indicadores: 1,8 M€"""
    if abs(value) >= 1_000_000:
        return f"{format_number(value / 1_000_000, 1)} M€"
    if abs(value) >= 1_000:
        return f"{format_number(value / 1_000)} k€"
    return f"{format_number(value)} €"


def format_date(value) -> str:
    """Fecha en dd/mm/aaaa, venga como date o como texto ISO."""
    if isinstance(value, datetime.date):
        return value.strftime("%d/%m/%Y")
    if isinstance(value, str) and _ISO_DATE.fullmatch(value):
        return datetime.date.fromisoformat(value).strftime("%d/%m/%Y")
    return str(value)


def format_value(value) -> str:
    """Texto de un dato de ficha: fechas en dd/mm/aaaa y decimales con coma."""
    if isinstance(value, float):
        return format_number(value, 3).rstrip("0").rstrip(",")
    return format_date(value)


# --------------------------------------------------------------------------
# Cabeceras y contenedores
# --------------------------------------------------------------------------

def page_header(title, subtitle=None, breadcrumb=None, actions=None, eyebrow=None, title_id=None):
    """Cabecera común: migas, título, subtítulo y acciones a la derecha."""
    title_props = {"id": title_id} if title_id else {}
    main = [
        breadcrumb,
        html.P(eyebrow, className="page-header__eyebrow") if eyebrow else None,
        html.H1(title, className="page-header__title", **title_props),
        html.P(subtitle, className="page-header__subtitle") if subtitle else None,
    ]
    return html.Header(
        [
            html.Div([item for item in main if item is not None], className="page-header__main"),
            html.Div(actions, className="page-header__actions") if actions else None,
        ],
        className="page-header",
    )


def panel(children, title=None, hint=None, class_name=""):
    """Tarjeta de contenido con título opcional."""
    head = None
    if title:
        head = html.Div(
            html.Div(
                [
                    html.H2(title, className="panel__title"),
                    html.P(hint, className="panel__hint") if hint else None,
                ]
            ),
            className="panel__head",
        )
    body = children if isinstance(children, list) else [children]
    return html.Section([head, *body], className=f"panel {class_name}".strip())


def empty_state(text, icon="fas fa-inbox"):
    return html.Div([html.I(className=icon), html.P(text)], className="empty-state")


def stepper(steps: Sequence[str], current: int):
    """Pasos de un asistente. `current` empieza en 0."""
    items = []
    for index, label in enumerate(steps):
        state = "is-done" if index < current else "is-current" if index == current else ""
        items.append(
            html.Li(
                [
                    html.Span(html.I(className="fas fa-check") if index < current else index + 1, className="stepper__dot"),
                    html.Span(label),
                ],
                className=f"stepper__item {state}".strip(),
                **({"aria-current": "step"} if index == current else {}),
            )
        )
    return html.Ol(items, className="stepper")


# --------------------------------------------------------------------------
# Pestañas
# --------------------------------------------------------------------------

def tabs(tab_id: str, value: str, items: Sequence[tuple]):
    """dcc.Tabs con el estilo común. `items` es una lista de (etiqueta, valor)."""
    return dcc.Tabs(
        id=tab_id,
        value=value,
        className="sgr-tabs",
        parent_className="sgr-tabs-parent",
        children=[
            dcc.Tab(
                label=label,
                value=tab_value,
                className="sgr-tab",
                selected_className="sgr-tab--selected",
            )
            for label, tab_value in items
        ],
    )


# --------------------------------------------------------------------------
# Tablas
# --------------------------------------------------------------------------

STATUS_TEXT_COLORS = {
    "Activo": "var(--success)",
    "Simulacion": "var(--warning)",
    "Cerrado": "var(--text-3)",
}


def table_props(numeric_columns: Iterable[str] = (), status_column: Optional[str] = None, extra_conditional=()):
    """Props de estilo de dash_table.DataTable.

    DataTable aplica estos valores en línea, por eso no pueden vivir en el CSS.
    `numeric_columns` se alinean a la derecha y `status_column` colorea el estado.
    """
    conditional = [
        {"if": {"state": state}, "backgroundColor": "var(--surface-sunken)", "border": "1px solid var(--line)"}
        for state in ("active", "selected")
    ]
    conditional.extend(extra_conditional)
    if status_column:
        for status, color in STATUS_TEXT_COLORS.items():
            conditional.append(
                {
                    "if": {"column_id": status_column, "filter_query": f'{{{status_column}}} = "{status}"'},
                    "color": color,
                    "fontWeight": 600,
                }
            )
    return {
        "style_as_list_view": True,
        "style_table": {"overflowX": "auto"},
        "style_header": {
            "backgroundColor": "var(--surface-sunken)",
            "borderBottom": "1px solid var(--line)",
            "borderTop": "0",
            "color": "var(--text-2)",
            "fontSize": "13px",
            "fontWeight": 600,
            "padding": "11px 14px",
        },
        "style_cell": {
            "backgroundColor": "var(--surface)",
            "borderBottom": "1px solid var(--line)",
            "borderTop": "0",
            "color": "var(--text)",
            "fontFamily": "var(--font-ui)",
            "fontSize": "14px",
            "padding": "11px 14px",
            "textAlign": "left",
        },
        "style_cell_conditional": [
            {"if": {"column_id": column}, "textAlign": "right"} for column in numeric_columns
        ],
        "style_data_conditional": conditional,
    }


# --------------------------------------------------------------------------
# Fichas (pares etiqueta / valor)
# --------------------------------------------------------------------------

def _is_empty(value) -> bool:
    try:
        return value in _EMPTY_MARKERS or value != value  # value != value detecta NaN
    except (TypeError, ValueError):
        return False


def field(label, value, suffix=""):
    """Par etiqueta / valor. Los valores vacíos se muestran atenuados."""
    empty = _is_empty(value)
    return html.Div(
        [
            html.Dt(label, className="field__label"),
            html.Dd(
                EMPTY_VALUE if empty else f"{format_value(value)}{suffix}",
                className="field__value field__value--empty" if empty else "field__value",
            ),
        ],
        className="field",
    )


def sheet_section(title, fields):
    return html.Section(
        [html.H3(title, className="sheet__title"), html.Dl(fields, className="m-0")],
        className="sheet__section",
    )


def sheet(sections: Sequence[tuple]):
    """Ficha completa. `sections` es una lista de (título, [field, ...])."""
    return html.Div([sheet_section(title, fields) for title, fields in sections], className="sheet")


def field_grid(fields):
    """Pares en rejilla, para los detalles dentro de un acordeón."""
    return html.Dl(fields, className="field-grid m-0")


# --------------------------------------------------------------------------
# Indicadores
# --------------------------------------------------------------------------

def stat_tile(label, value, hint=None, ratio=None):
    """Indicador con valor destacado. `ratio` (0-1) añade un medidor."""
    meter = None
    if ratio is not None:
        width = max(0.0, min(float(ratio), 1.0)) * 100
        meter = html.Div(
            html.Span(className="meter__fill", style={"width": f"{width:.1f}%"}),
            className="meter",
        )
    return html.Div(
        [
            html.Span(label, className="stat__label"),
            html.Span(value, className="stat__value"),
            html.Span(hint, className="stat__hint") if hint else None,
            meter,
        ],
        className="stat",
    )
