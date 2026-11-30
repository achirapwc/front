from typing import Literal, Optional
from dash import html


CONS_FAA_CLASSES = {
    "add" : "fas fa-plus",
    "edit": "fas fa-pen",
    "delete": "fas fa-trash",
    "back": "fas fa-arrow-left",
    "save" : "fas fa-floppy-disk",
    "contracts": "fas fa-file-contract",
    "notifications": "fas fa-bell",
    "see-more":"fas fa-eye",
    "active":"fas fa-circle-check",
    "upload":"fas fa-upload",
    "three-dots": "fas fa-ellipsis-v",
    "upload-cloud":"fas fa-cloud-upload-alt",
    "next":"fas fa-arrow-right",
    "refresh":"fas fa-sync-alt",
    "download": "fas fa-download",
    "play": "fas fa-play",
}


CONS_CLASS_TYPE = {
    "add": "button-add",
    "edit": "button-edit",
    "delete": "button-delete",
    "back": "button-back",
    "save": "button-save",
    "contracts":"button-secondary",
    "notifications":"button-secondary",
    "see-more":"button-back",
    "active":"button-state",
    "simulacion":"button-simulacion",
    "cerrado":"button-cerrado",
    "upload":"button-secondary",
    "upload-cloud":"button-blue",
    "next":"button-save",
    "refresh": "button-back",

}

# Tipos que muestran icono por defecto. El resto solo lo muestra si se pide con `icon`.
CONS_DEFAULT_ICON_TYPES = {"add", "edit", "delete", "back", "save", "upload", "upload-cloud", "refresh"}


def get_button(id : str, text : str, type: Literal["add", "edit", "delete", "back", "save", "contracts", "refresh",
                                                   "notifications", "see-more", "active", "upload", "upload-cloud", "next",
                                                   "simulacion"], style:dict = None, disabled: bool = False,
               icon: Optional[str] = None):
    """Botón común. `icon` es una clave de CONS_FAA_CLASSES y sustituye al icono por defecto del tipo."""

    if text == "Activo":
        type = "active"
    if text == "Cerrado":
        type = "cerrado"
    if text == "Simulacion":
        type = "simulacion"

    classname = "button-base" + " " +  CONS_CLASS_TYPE[type]

    icon_key = icon or (type if type in CONS_DEFAULT_ICON_TYPES else None)
    children = [html.Span(text)]
    if icon_key:
        children.insert(0, html.I(className=CONS_FAA_CLASSES[icon_key], **{"aria-hidden": "true"}))

    return html.Button(children= children, id = id, className=classname, style= style, disabled=disabled)



def icon_button(id : str, type: Literal["three-dots", "edit", "delete", "back", "save", "contracts", "notifications", "see-more", "active", "upload"]):
    icon = CONS_FAA_CLASSES[type]
    return html.Button(children= [
        html.I(className=icon)
        ], id = id, className="button-icon")
