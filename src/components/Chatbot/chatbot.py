"""Asistente flotante de la herramienta.

Todo es Dash del lado servidor: la apertura del panel, el envío y el pintado de los
mensajes se resuelven con callbacks de Python y el desplazamiento al último mensaje
con CSS (column-reverse). El historial vive en `chat-store` (layout raíz, sesión),
así que se conserva al navegar entre páginas.
"""
import dash
from dash import ALL, Input, Output, State, ctx, dcc, html, no_update

from src.services.chatbot.engine import SUGERENCIAS, responder

MAX_MENSAJES = 40
BIENVENIDA = {
    "role": "bot",
    "text": "¡Hola! Soy el asistente de SGR (demo). Pregúntame por el workflow de admisión, el estado de una "
            "solicitud o conceptos como LTV o haircut.",
    "links": [],
}


def chatbot_widget():
    return html.Div(
        [
            html.Button(
                [html.I(className="fas fa-comment-dots"), html.Span("Asistente")],
                id="chat-launcher", n_clicks=0, className="chat-launcher",
                title="Abrir el asistente", **{"aria-label": "Abrir el asistente"},
            ),
            html.Section(
                [
                    html.Header(
                        [
                            html.Span(className="chat-mark", **{"aria-hidden": "true"}),
                            html.Div([html.Strong("Asistente SGR"), html.Span("Demo · respuestas basadas en reglas")],
                                     className="chat-title"),
                            html.Button(html.I(className="fas fa-xmark"), id="chat-close", n_clicks=0,
                                        className="chat-close", title="Cerrar", **{"aria-label": "Cerrar el asistente"}),
                        ],
                        className="chat-head",
                    ),
                    html.Div(id="chat-messages", className="chat-messages", **{"aria-live": "polite"}),
                    html.Div(
                        [html.Button(texto, id={"type": "chat-sug", "index": i}, n_clicks=0, className="chat-sug")
                         for i, texto in enumerate(SUGERENCIAS)],
                        className="chat-sugs",
                    ),
                    html.Div(
                        [
                            dcc.Input(id="chat-input", type="text", placeholder="Escribe tu pregunta…", n_submit=0,
                                      autoComplete="off", className="chat-input", debounce=False),
                            html.Button(html.I(className="fas fa-paper-plane"), id="chat-send", n_clicks=0,
                                        className="chat-send", title="Enviar", **{"aria-label": "Enviar"}),
                        ],
                        className="chat-compose",
                    ),
                ],
                id="chat-panel",
                className="chat-panel",
                **{"aria-label": "Asistente"},
            ),
        ],
        className="chat",
    )


def _burbuja(msg):
    if msg["role"] == "user":
        return html.Div(html.Div(msg["text"], className="chat-bubble"), className="chat-msg chat-msg--user")
    links = [dcc.Link(label, href=href, className="chat-link") for label, href in msg.get("links") or []]
    return html.Div(
        html.Div([dcc.Markdown(msg["text"], className="chat-md", link_target="_self"),
                  html.Div(links, className="chat-links") if links else None], className="chat-bubble"),
        className="chat-msg chat-msg--bot",
    )


def _pintar(mensajes):
    # column-reverse en CSS: el último mensaje va primero en el DOM y queda abajo, siempre visible
    return [_burbuja(m) for m in reversed([BIENVENIDA] + mensajes)]


@dash.callback(
    Output("chat-store", "data"),
    Output("chat-messages", "children"),
    Output("chat-input", "value"),
    Output("chat-panel", "className"),
    Input("chat-launcher", "n_clicks"),
    Input("chat-close", "n_clicks"),
    Input("chat-send", "n_clicks"),
    Input("chat-input", "n_submit"),
    Input({"type": "chat-sug", "index": ALL}, "n_clicks"),
    State("chat-input", "value"),
    State("chat-store", "data"),
)
def conversar(_abrir, _cerrar, _enviar, _submit, _sugs, texto, data):
    data = data or {}
    mensajes = data.get("messages") or []
    abierto = bool(data.get("open"))
    # En la carga inicial Dash puede informar un disparador con n_clicks = 0: solo cuenta un clic real
    trigger = ctx.triggered_id if any(t.get("value") for t in ctx.triggered) else None
    pregunta = None

    if trigger == "chat-launcher":
        abierto = not abierto
    elif trigger == "chat-close":
        abierto = False
    elif trigger in ("chat-send", "chat-input"):
        pregunta = (texto or "").strip()
    elif isinstance(trigger, dict):
        pregunta = SUGERENCIAS[trigger["index"]]
        abierto = True

    if pregunta:
        respuesta = responder(pregunta)
        mensajes = (mensajes + [{"role": "user", "text": pregunta, "links": []},
                                {"role": "bot", "text": respuesta["text"], "links": respuesta["links"]}])[-MAX_MENSAJES:]

    nuevo = {"open": abierto, "messages": mensajes}
    clase = "chat-panel is-open" if abierto else "chat-panel"
    return (nuevo if nuevo != data else no_update), _pintar(mensajes), ("" if pregunta else no_update), clase
