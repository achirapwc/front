import dash_bootstrap_components as dbc

from dash import  html

from src.components.Button.button import get_button
from flask import current_app
import src.pages.gestion.contratos.gestion_contrato.avisos.view_avisos_callbacks

from src.utils.permissions import can_edit
from src.components.ui import empty_state


# Contenido de la pestaña "Avisos"
def avisos_contrato_layout(avisos_data):
    avisos_acordeon = []
    if avisos_data is None or avisos_data.empty:
        current_app.logger.warning("No hay avisos disponibles para este contrato.")
        return html.Div(
            empty_state("No hay avisos disponibles para este contrato.", icon="fas fa-bell"),
            id="avisos-accordion",
        )

    for index, aviso in avisos_data.iterrows():
        botones_acciones = html.Div(
            [
                get_button(
                    text="Editar",
                    id={"type": "btn-edit-aviso", "index": index},
                    type="edit",
                    disabled=(not can_edit())
                ),
                get_button(
                    text="Eliminar",
                    id={"type": "btn-delete-aviso", "index": index},
                    type="delete",
                    disabled=(not can_edit())
                ),
            ],
            className="row-actions",
        )

# OJO: abrir_modal_aviso (view_avisos_callbacks.py) reconstruye los datos leyendo este árbol de
# componentes por posición y por el texto "Etiqueta: valor". No cambies el orden ni el tipo de
# estos html.P sin adaptar antes ese callback: el aspecto se ajusta con la clase .kv-list.
        avisos_acordeon.append(
            dbc.AccordionItem(
                title=html.Div(f"{aviso['NOMBRE']}"),
                children=html.Div(
                    [
                        html.P(f"Fecha: {aviso['FECHA']}"),
                        html.P(f"Descripción: {aviso['DESCRIPCION']}"),
                        botones_acciones,
                    ],
                    className="kv-list",
                ),
            )
        )

    current_app.logger.info(
        "Se ha creado el desplegable de avisos para %d avisos.", len(avisos_acordeon)
    )
    return dbc.Accordion(
        avisos_acordeon, always_open=True, flush=True, id="avisos-accordion"
    )


def get_modal_delete_aviso():
    return dbc.Modal(
        [
            dbc.ModalHeader(dbc.ModalTitle("Confirmar eliminación")),
            dbc.ModalBody("¿Estás seguro de que quieres eliminar este aviso?."),
            dbc.ModalFooter(
                [
                    get_button(
                        id="confirm-delete-aviso", text="Eliminar", type="delete"
                    ),
                    get_button(id="cancel-delete-aviso", text="Cancelar", type="back"),
                ]
            ),
        ],
        id="modal-delete-aviso",
        is_open=False,
        backdrop="static",
        centered=True,
    )


