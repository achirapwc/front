import json
import time
import traceback
from urllib.parse import parse_qs, urlencode, urlparse, urlunparse
from sqlalchemy import and_
import dash
from dash import Input, Output, State, ctx
from flask import current_app

from src.extensions import db
from src.models.notice import Notice
from src.utils.utils import get_url_params
from flask import current_app

avisos_field_mapping = {
    "nombre-aviso": "name",
    "fch-aviso": "date",
    "desc-aviso": "description",
}


@dash.callback(
    Output("modal-delete-aviso", "is_open", allow_duplicate=True),
    Output("url", "href", allow_duplicate=True),
    Input("confirm-delete-aviso", "n_clicks"),
    Input("cancel-delete-aviso", "n_clicks"),
    Input("store-delete-avisos", "data"),
    State("url", "search"),
    prevent_initial_call=True,
)
def close_modal_delet_aviso(confirm_click, cancel_click, data, url): 
    try:
        ctx = dash.callback_context
        trigger_id = ctx.triggered[0]["prop_id"].split(".")[0]
        if trigger_id == "cancel-delete-aviso":
            current_app.logger.info("Cancelando la eliminación del aviso.")
            return False, dash.no_update
        elif trigger_id == "confirm-delete-aviso":
            current_app.logger.info("Confirmando la eliminación del aviso: %s", data)

            params = get_url_params(url)
            id_contrato = int(params["id_contrato"][0])

            filters = [
                Notice.name == data["name"],
                Notice.description == data["description"],
                Notice.contract_id == id_contrato,
            ] 

            if data["date"] is not None and data["date"] != "None" and data["date"] != "":
                filters.append(Notice.date == data["date"])
            with current_app.app_context():
                try:
                    notice_to_delete = db.session.query(Notice).filter(and_(*filters)).first()  
                    if notice_to_delete:
                        db.session.delete(notice_to_delete)
                        db.session.commit()
                        current_app.logger.info("Aviso eliminado exitosamente: %s", notice_to_delete)
                    else:
                        current_app.logger.warning(
                            "No se encontró un aviso para eliminar con los datos: %s", data
                        )
                except Exception as e:
                    db.session.rollback() 
            return False, url
        return dash.no_update, dash.no_update
    except Exception as e:
        current_app.logger.error("Error al cerrar el modal de eliminación de aviso: %s", e)
        return dash.no_update, dash.no_update


# Callbakcs para abrir formularios de añadir o modificar avisos
@dash.callback(
    [Output(id_, "value") for id_ in avisos_field_mapping],
    Output("modal-delete-aviso", "is_open", allow_duplicate=True),
    Output("modal-new-aviso", "is_open", allow_duplicate=True),
    Output("modo-formulario-aviso", "data", allow_duplicate=True),
    Output("store-delete-avisos", "data", allow_duplicate=True),
    Input("btn-add-aviso", "n_clicks"),
    Input({"type": "btn-edit-aviso", "index": dash.dependencies.ALL}, "n_clicks"),
    Input({"type": "btn-delete-aviso", "index": dash.dependencies.ALL}, "n_clicks"),
    State("avisos-accordion", "children"),
    prevent_initial_call=True,
)
def abrir_modal_aviso(n_add, n_edit, n_delete, children_accordion):

    try:
        ctx = dash.callback_context
        if not ctx.triggered:
            raise dash.exceptions.PreventUpdate
        
        trigger_id = ctx.triggered[0]["prop_id"].split(".")[0] 
    
        if trigger_id == "btn-add-aviso":
            if not n_add or n_add <= 0: 
                raise dash.exceptions.PreventUpdate 
            empty_fields = [None] * len(avisos_field_mapping)
            current_app.logger.info("Abrir modal nuevo aviso")
            return (*empty_fields, False, True, "nuevo", dash.no_update) 
        try: 
            trigger_id_dict = json.loads(trigger_id)
        except:
            raise dash.exceptions.PreventUpdate
        
        boton_index = trigger_id_dict["index"]
        boton_type = trigger_id_dict["type"]

        if boton_type == "btn-edit-aviso": 
            if not n_edit or not isinstance(n_edit, list) or not (n_edit[boton_index] and n_edit[boton_index] > 0):
                raise dash.exceptions.PreventUpdate
        
            target_children = children_accordion[boton_index]
            nombre = target_children["props"]["title"]["props"]["children"]
            target_children_dict = target_children["props"]["children"]["props"]["children"]
            fecha = target_children_dict[0]["props"]["children"].replace("Fecha: ", "")
            descripcion = target_children_dict[1]["props"]["children"].replace("Descripción: ", "")

            data_dict = {"name": nombre, "description": descripcion, "date": fecha}
            answer = [nombre, fecha, descripcion]
            current_app.logger.info("Abriendo modal para editar el aviso: %s", data_dict)
            return *answer, False, True, "editar", data_dict
        
        if boton_type == "btn-delete-aviso":
            if not n_delete or not isinstance(n_delete, list) or not (n_delete[boton_index] and n_delete[boton_index] > 0):
                raise dash.exceptions.PreventUpdate
            
            target_children = children_accordion[boton_index]
            nombre = target_children["props"]["title"]["props"]["children"]
            target_children_dict = target_children["props"]["children"]["props"]["children"]
            fecha = target_children_dict[0]["props"]["children"].replace("Fecha: ", "")
            descripcion = target_children_dict[1]["props"]["children"].replace("Descripción: ", "")

            empty_answer = [dash.no_update] * len(avisos_field_mapping)
            data_dict = {"name": nombre, "description": descripcion, "date": fecha}
            current_app.logger.info("Abriendo modal de eliminación para el aviso: %s", data_dict)
            return *empty_answer, True, False, dash.no_update, data_dict
        
        raise dash.exceptions.PreventUpdate

    except Exception as e: 
        current_app.logger.error("Error al abrir modal de aviso: %s", e)
        empty_answer = [dash.no_update] * len(avisos_field_mapping)
        return *empty_answer, False, False, dash.no_update, dash.no_update


# Callback para actualizar el titulo del modal de Modificar / Añadir
@dash.callback(
    Output("titulo-modal-aviso", "children", allow_duplicate=True),
    Input("modo-formulario-aviso", "data"),
    prevent_initial_call=True,
)
def actualizar_titulo_modal(modo):
    try:
        if modo == "editar":
            current_app.logger.info("El modal está en modo de edición.")
            return "Modificar Aviso"
        current_app.logger.info("El modal está en modo de añadir.")
        return "Añadir Aviso"
    except Exception as e:
        current_app.logger.error("Error al actualizar el título del modal de aviso: %s", e)
        return "Añadir Aviso"


# Callback para añadir un nuevo aviso
@dash.callback(
    Output("modal-new-aviso", "is_open", allow_duplicate=True),
    Output("url", "href", allow_duplicate=True),
    Output("tabs-store", "data", allow_duplicate=True),
    Input("btn-añadir-aviso", "n_clicks"),
    Input("btn-canc-añadir-aviso", "n_clicks"),
    State("modo-formulario-aviso", "data"),
    State("store-delete-avisos", "data"),
    State("url", "search"),
    State("url", "href"),
    State("otro-aviso", "value"),
    *[State(id_, "value") for id_ in avisos_field_mapping],
    prevent_initial_call=True,
)
def close_modal_cancel_conf_aviso(
    confirm_click, cancel_click, modo, data_dict, url, current_url, aviso_otro, *values): 
    
    try:
        trigger_id = ctx.triggered[0]["prop_id"].split(".")[0]
        if cancel_click:
            current_app.logger.info("Cancelando la creación/edición del aviso.")
            return False, dash.no_update, dash.no_update
        if not confirm_click:
            raise dash.exceptions.PreventUpdate 

        params = get_url_params(url)
        id_contrato = int(params["id_contrato"][0])
        contrato_info = dict(zip(avisos_field_mapping.keys(), values))
        contract_kwargs = {
            model_field: contrato_info[component_id]
            for component_id, model_field in avisos_field_mapping.items()
            if model_field is not None
        }
        contract_kwargs["contract_id"] = id_contrato 
        with current_app.app_context():
            try:
                if modo == "nuevo":
                    if aviso_otro:
                        contract_kwargs['name'] = aviso_otro
                    aviso = Notice(**contract_kwargs)
                    db.session.add(aviso)
                    current_app.logger.info("Nuevo aviso creado con información: %s", contract_kwargs)
                if modo == "editar":
                    aviso = (
                        db.session.query(Notice)
                        .filter(
                            Notice.name == data_dict["name"],
                            Notice.date == data_dict["date"],
                            Notice.description == data_dict["description"],
                        )
                        .first()
                    )
                    campos_actualizados = set()
                    if aviso:
                        for component_id, model_field in avisos_field_mapping.items():
                            if model_field is not None:
                                value = contrato_info.get(component_id)
                                if model_field == "name" and aviso_otro:
                                    value = aviso_otro
                                else:
                                    value = None if value == "" else value
                                setattr(aviso, model_field, value)
                                campos_actualizados.add(model_field)
                        current_app.logger.info("Aviso ID %d actualizado con nueva información.", aviso.id)
                    else:
                        current_app.logger.warning(
                            "No se encontró el aviso a editar con los datos proporcionados: %s",
                            data_dict,
                        )

                parsed_url = urlparse(current_url)
                query_params = parse_qs(parsed_url.query)
                query_params["_"] = int(time.time())   
                new_query = urlencode(query_params, doseq=True)
                forced_url = urlunparse(parsed_url._replace(query=new_query))

                db.session.commit()
                current_app.logger.info("El aviso ha sido guardado.")
                
            except Exception as e:
                current_app.logger.error("Error al guardar el aviso: %s", e)
                db.session.rollback() 

        return False, forced_url, "avisos"  

    except Exception as e: 
        current_app.logger.error("Error al guardar el aviso: %s", e)
        return False, dash.no_update, dash.no_update   