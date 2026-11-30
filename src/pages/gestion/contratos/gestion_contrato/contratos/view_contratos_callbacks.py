import time
from urllib.parse import parse_qs, urlencode, urlparse, urlunparse
import dash
from dash import Input, Output, State, ctx, html
import dash_bootstrap_components as dbc
from src.extensions import db
from src.utils.get_dropdowns_data import (get_status_data,)
from src.utils.mapping_campos import (contract_field_mapping,)
from src.utils.utils import get_url_params
from flask import current_app
from src.pages.gestion.contratos.gestion_contrato.contratos.view_contratos_tab import (get_modal_eliminar_contrato)
from src.models._model_contract import Contract
import pandas as pd
from src.models.repository.contract_repository import ContractRepository
from src.models.client_contract import ClientContract
from src.models.outstanding_balance import OutstandingBalance
from src.models.guarantee import Guarantee
from sqlalchemy.orm import aliased
from sqlalchemy import func, cast, String
from sqlalchemy.sql.sqltypes import Date, DateTime
from types import SimpleNamespace
import datetime as dt
from src.utils.permissions import can_edit
import re
from src.services.contratos_services import update_avales_dispuestos



# Callback para cambiar el estado del contrato
@dash.callback(
    Output("btn-estado-principal", "children", allow_duplicate=True),
    Output("btn-estado-principal", "className", allow_duplicate=True),
    Input("estado-activo", "n_clicks"),
    Input("estado-cerrado", "n_clicks"),
    Input("estado-simulacion", "n_clicks"),
    State("url", "search"),
    prevent_initial_call=True,
)
def actualizar_estado(n_activo, n_cerrado, n_simulacion, url): 
    try:
        if not can_edit():
            raise dash.no_update
            
        trigger = ctx.triggered_id
        params = get_url_params(url)
        id_contrato = params["id_contrato"][0] 

        if trigger in ["estado-activo", "estado-cerrado", "estado-simulacion"]: 

            current_app.logger.info("Actualizando el estado del contrato ID: %s", id_contrato)

              
            contrato = (db.session.query(Contract).filter(Contract.id == id_contrato).first()) 

            status_dict = get_status_data(get_dropdown=False) 
            if trigger == "estado-activo":
                estado = "Activo"
                className = "button-base button-state"
            elif trigger == "estado-cerrado":
                estado = "Cerrado"
                className = "button-base button-cerrado"
            elif trigger == "estado-simulacion":
                estado = "Simulacion"
                className = "button-base button-simulacion" 

            value = status_dict[estado] 
            setattr(contrato, "status_id", value)
            db.session.commit()
            current_app.logger.info("Estado del contrato ID: %s cambiado a '%s'", id_contrato, estado)
            return estado, className
        return dash.no_update, dash.no_update 
    except Exception as e:
        current_app.logger.error("Error al actualizar el estado del contrato ID: %s - %s", id_contrato, e )
        return dash.no_update, dash.no_update 


# Callback para mostrar el modal al hacer click en eliminar contrato
@dash.callback(
    Output("contenedor-modal-elim-contract", "children", allow_duplicate=True),
    Input("btn-delete-contract", "n_clicks"),
    prevent_initial_call=True,
)
def mostrar_modal_elim_contract(n_clicks):
    try:
        if n_clicks and not can_edit():
            raise dash.no_update
        if n_clicks:
            current_app.logger.info("Mostrando el modal de eliminación del contrato.")
            return get_modal_eliminar_contrato()
        return dash.no_update
    except Exception as e:
        current_app.logger.error("Error al intentar mostrar el modal de eliminación de contrato: %s", e)
        return dash.no_update

# Callback para quitar el boton de elminar contrato
@dash.callback(
    Output("contenedor-modal-elim-contract", "children", allow_duplicate=True),
    Input("btn-cancelar-eliminar-contract", "n_clicks"),
    prevent_initial_call=True,
)
def cerrar_modal_eliminar_contrato(n_cancelar):
    """Cerrar modal de eliminación"""
    current_app.logger.info("Intento de cerrar el modal de eliminación.")
    try:
        if n_cancelar:
            current_app.logger.info("Botón de cancelación clickeado, cerrando modal de eliminación." )
            return []
        current_app.logger.info("Prevent update: botón de cancelación no clickeado.")
        raise dash.no_update
    except Exception as e:
        current_app.logger.exception("Error al intentar cerrar el modal de eliminación: %s", str(e))
        raise dash.no_update
    
@dash.callback(
    Output("contenedor-modal-elim-contract", "children", allow_duplicate=True),
    Output("url", "href", allow_duplicate=True),
    Input("btn-confirmar-eliminar-contract", "n_clicks"), 
    State("url", "search"),
    prevent_initial_call=True,
)
def eliminar_contract(n_confirmar, url):
    """Confirmar y ejecutar eliminación de contrato"""
    current_app.logger.info("Intento de confirmar y ejecutar eliminación de contrato.")

    if not n_confirmar:
        current_app.logger.info("Prevent update: Eliminación no confirmada o no hay filas seleccionadas.")
        raise dash.no_update 
    if n_confirmar and not can_edit():
        raise dash.no_update
    
    try:
        with current_app.app_context(): 
            try:       
                params = get_url_params(url)
                id_contrato = params["id_contrato"][0]   
                current_app.logger.info("ID del contrato a eliminar: %s", id_contrato)
                with current_app.app_context():
                    session = db.session
                    repository = ContractRepository(session)
                    contrato = repository.find_contract_by_id(id_contrato) 

                    if contrato: 
                        current_app.logger.info("Contrato encontrado. Iniciando eliminación de registros relacionados.")

                        # Eliminar registros relacionados
                        session.query(ClientContract).filter(ClientContract.contract_id == contrato.id).delete(synchronize_session=False)
                        session.commit() 
                        current_app.logger.info("Registros de ClientContract eliminados para contrato ID: %s",contrato.id,) 

                        session.query(OutstandingBalance).filter(OutstandingBalance.contract_id == contrato.id).delete(synchronize_session=False)
                        session.commit() 
                        current_app.logger.info("Registros de OutstandingBalance eliminados para contrato ID: %s",contrato.id,) 
        
                        session.query(Guarantee).filter(Guarantee.contract_id == contrato.id).delete(synchronize_session=False)
                        session.commit() 
                        current_app.logger.info( "Registros de Guarantee eliminados para contrato ID: %s",contrato.id,) 

                        # Eliminar el contrato
                        repository.delete(contrato)
                        current_app.logger.info("Contrato eliminado satisfactoriamente: %s", id_contrato) 
                        return [], "/gestion/contratos"
            except Exception as e:
                db.session.rollback() 



    except Exception as e:
        current_app.logger.exception("Error eliminando contrato: %s", e)
        return [], dash.no_update 

    current_app.logger.info("No se realizó eliminación alguna.")
    return dash.no_update, dash.no_update 


# Callback para mostrar el modal al hacer click en editar contrato
@dash.callback(
    Output("modal-view-contrato", "is_open", allow_duplicate=True), 
    Output("vista-titulo-modal-contrato", "children", allow_duplicate=True),
    Input("btn-edit-contract", "n_clicks"),
    State("url", "pathname"),
    prevent_initial_call=True,
)
def mostrar_modal_modif_contract(n_clicks, pathname): 
    try:
        if pathname != "/gestion/contratos/view-contract": 
            raise dash.no_update
        if n_clicks: 
            if not can_edit():
                raise dash.no_update
            current_app.logger.info("Abriendo el modal de edición para el contrato.")
            return True, "Editar contrato" 
        return False, dash.no_update
    except Exception as e:
        current_app.logger.error("Error al intentar mostrar el modal de edición de contrato: %s", e)
        return False, dash.no_update

def dash_date_value(raw): 
    if raw is None:
        return ""
    s = str(raw).strip()
    if not s:
        return ""
 
    s = s.split(" ")[0]

    try: 
        y = int(s[:4])
        if y < 1 or y > 9999:
            return ""
        # valida fecha real
        dt.date.fromisoformat(s)
        return s
    except Exception:
        return ""
    
def obtener_contrato_safe_por_mapping(id_contrato: int, mapping: dict): 
    attrs = sorted({a for a in mapping.values() if a})

    cols = []
    for attr in attrs:
        col = getattr(Contract, attr)
        # Si el tipo es Date/DateTime, castea a string (Postgres no intentará convertir a datetime Python)
        if isinstance(col.property.columns[0].type, (Date, DateTime)):
            cols.append(cast(col, String).label(attr))
        else:
            cols.append(col.label(attr))

    row = (
        db.session.query(*cols)
        .filter(Contract.id == id_contrato)
        .one_or_none()
    )
    if row is None:
        return None

    return SimpleNamespace(**row._asdict())


prefix = 'vista-'
# Callback para rellenar los campos al clickar sobre modificar
@dash.callback(
    [Output(f"{prefix}{id_}", "value", allow_duplicate=True) for id_ in contract_field_mapping],
    Input("modal-view-contrato", "is_open"),
    State("url", "search"),
    prevent_initial_call=True,
)
def rellenar_campos_al_modificar(is_open, url): 
    try:
        if not is_open:
            return ["dash.no_update"] * len(contract_field_mapping) 

        params = get_url_params(url)
        id_contrato = int(params["id_contrato"][0]) 
        with current_app.app_context():
            contrato = obtener_contrato_safe_por_mapping(id_contrato, contract_field_mapping)

            if contrato is None:
                current_app.logger.warning("No se encontró ningún contrato con ID: %d", id_contrato)
                return [""] * len(contract_field_mapping)
            
            outstanding_alias = aliased(OutstandingBalance)
            latest_outstanding_balance_subq = (
            db.session.query(OutstandingBalance.contract_id, 
                                func.max(OutstandingBalance.id).label("max_id")).group_by(OutstandingBalance.contract_id).subquery())
            subquery = (db.session.query(latest_outstanding_balance_subq.c.contract_id, 
                                        latest_outstanding_balance_subq.c.max_id,
                                            outstanding_alias.outstanding_balance,
                                        ).outerjoin(outstanding_alias, latest_outstanding_balance_subq.c.max_id == outstanding_alias.id).subquery()) 
            df_dispuesto = pd.read_sql(
                    db.session.query(subquery.c.contract_id, subquery.c.outstanding_balance).filter(subquery.c.contract_id == id_contrato).statement,
                    db.session.connection()) 
            if not df_dispuesto.empty:
                dispuesto = df_dispuesto.at[0, 'outstanding_balance']
            else:
                dispuesto = None

            campos_redondear = []
            campos_porcentaje = ['input-diferencial', 'input-diferencial-mixta',
                                'input-tipo-fijo', 'input-tipo-inicial-variable', 'input-tipo-mixta',
                                'input-tipo-variable', 'input-tipo-inicial',
                                'com-apertura', 'com-estudio', 'com-mantenimiento', 'com-no-disp', 'com-cambio', 'com-cancparcial', 'com-canctotal', 
                                'margin-call', 'stop-out', 
                                'input-techo', 'input-suelo', 'input-techo-mixta', 'input-suelo-mixta', 
                                'bon-seguro', 'bon-fondo', 'bon-normina', 'bon-otros', 'step-up', 'bajada-step-up', 'principal-ballon'] 
            
            dash_ids_fecha = {dash_id for dash_id, attr in contract_field_mapping.items()
                    if isinstance(attr, str) and attr.endswith("_date")}
            
                
            valores = []
            for dash_id, attr_name in contract_field_mapping.items():
                try:
                    if dash_id == 'dispuesto':
                        valor = dispuesto
                    else:
                        valor = getattr(contrato, attr_name)
                        
                        if dash_id == "switch-sin-vencimiento":
                            if valor is True:
                                valor = ["sin_vencimiento"]
                            else:
                                valor = []

                        if dash_id in dash_ids_fecha:
                            valor = dash_date_value(valor)
                    
                    if dash_id in campos_redondear:
                        if valor is not None:
                            valor = round(float(valor), 3)

                    if dash_id in campos_porcentaje:
                        if valor is not None:
                            valor = round(float(valor)*100, 3) 
                    valores.append(valor if valor is not None else "")

                except Exception as e:
                    current_app.logger.error("Error obteniendo el atributo '%s' del contrato: %s", attr_name, e)
                    valores.append("")
            current_app.logger.info("Datos de contrato cargados exitosamente para ID: %d", id_contrato) 
            return valores

    except Exception as e: 
        current_app.logger.error("Error al rellenar los campos del contrato: %s", e)
        return [""] * len(contract_field_mapping)
 
 

def _is_date_like_column(model, field_name: str) -> bool:
    """True si el campo del modelo es Date/DateTime."""
    col = getattr(model, field_name).property.columns[0]
    return isinstance(col.type, (Date, DateTime))

def _parse_date_for_db(value):
    """
    Convierte:
      - 'YYYY-MM-DD' -> datetime.date
      - ''/None/dash.no_update -> None
      - inválido (incluye años tipo 32026) -> None
    """
    if value in (None, "", dash.no_update):
        return None
    try:
        s = str(value).strip().split(" ")[0]
        y = int(s[:4])
        if y < 1 or y > 9999:
            return None
        return dt.date.fromisoformat(s)
    except Exception:
        return None
    
BAD_CHARS_RE = re.compile(r"[<>\"'\\/]")

STRICT_TEXT_FIELDS = {
    "source_system": 30,
    "contract_number": 40,
    "risky_sub_product": 60,
    "operation_destination": 300,
    "operation_currency": 3,
    "banker": 80,
    "office": 80,
    "approval_user": 80,
    "formalization_user": 80,
    "reference_index": 50,
}

FIELD_PATTERNS = {
    "source_system": re.compile(r"^[A-Za-z0-9 _.-]+$"),
    "contract_number": re.compile(r"^[A-Za-z0-9 _.-]+$"),
    "risky_sub_product": re.compile(r"^[A-Za-z0-9 ÁÉÍÓÚÜÑáéíóúüñ().,_-]+$"),
    "operation_destination": re.compile(r"^[A-Za-z0-9 ÁÉÍÓÚÜÑáéíóúüñ().,_-]+$"),
    "operation_currency": re.compile(r"^[A-Za-z]{3}$"),
    "banker": re.compile(r"^[A-Za-z0-9 ÁÉÍÓÚÜÑáéíóúüñ().,_-]+$"),
    "office": re.compile(r"^[A-Za-z0-9 ÁÉÍÓÚÜÑáéíóúüñ().,_-]+$"),
    "approval_user": re.compile(r"^[A-Za-z0-9 ÁÉÍÓÚÜÑáéíóúüñ().,_-]+$"),
    "formalization_user": re.compile(r"^[A-Za-z0-9 ÁÉÍÓÚÜÑáéíóúüñ().,_-]+$"),
    "reference_index": re.compile(r"^[A-Za-z0-9 ÁÉÍÓÚÜÑáéíóúüñ().,_-]+$"),
}

def _clean_str(v):
    if v is None or v is dash.no_update:
        return v
    if isinstance(v, str):
        v = v.strip()
        return v if v != "" else None
    return v

def _validate_text_field(field: str, val: str):
    max_len = STRICT_TEXT_FIELDS.get(field)
    if max_len and len(val) > max_len:
        return f"El campo '{field}' excede {max_len} caracteres."

    if BAD_CHARS_RE.search(val):
        return f"El campo '{field}' contiene caracteres no permitidos."

    pat = FIELD_PATTERNS.get(field)
    if pat and not pat.fullmatch(val):
        return f"El campo '{field}' tiene un formato inválido."

    return None

def _normalize_and_validate_value(model_field, value):
    value = _clean_str(value)

    if model_field == "currency" and isinstance(value, str):
        value = value.upper()

    if isinstance(value, str) and model_field in STRICT_TEXT_FIELDS:
        err = _validate_text_field(model_field, value)
        if err:
            return None, err

    return value, None

@dash.callback(
    Output("popup-fail-new-contract", "is_open", allow_duplicate=True),
    Output("modal-view-contrato", "is_open", allow_duplicate=True),
    Output("url", "href", allow_duplicate=True),
    Output("contenedor-modal-editar-view-contrato", "children", allow_duplicate=True),
    Input("btn-confirmar-editar-view-contrato", "n_clicks"),
    State("modal-view-contrato", "is_open"),
    State("url", "search"),
    State("url", "href"),
    State(f"{prefix}banquero-otro", "value"),
    State(f"{prefix}oficina-otro", "value"),
    State(f"{prefix}uaprobacion-otro", "value"),
    State(f"{prefix}uformalizacion-otro", "value"),
    State(f"{prefix}indice-referencia-otro", "value"),
    State(f"{prefix}indice-referencia-mixta-otro", "value"),
    *[State(f"{prefix}{id_}", "value") for id_ in contract_field_mapping],
    prevent_initial_call=True,
)
def guardar_contrato(
    n_clicks,
    is_modal_open,
    url,
    current_href,
    banquero_valor_otro,
    oficina_otro,
    uaprobacion_otro,
    uformalizacion_otro,
    indice_otro,
    indice_mixta_otro,
    *values,
): 

    if not is_modal_open or not n_clicks:
        raise dash.no_update

    try:
        contrato_info = dict(zip(contract_field_mapping.keys(), values))

        params = get_url_params(url)
        id_contrato = int(params["id_contrato"][0])

        campos_dividir = [
            'spread', 'value_of_annual_interest_rate', 'opening_commission', 'study_commission',
            'maintenance_commission', 'non_availability_fee', 'change_of_conditions_fee',
            'partial_cancellation_fee', 'total_cancellation_fee', 'margin_call', 'stop_out',
            'initial_annual_interest_rate', 'interest_rate_floor', 'interest_rate_cap',
            'bonuses_life_insurance', 'bonuses_investment_product_pension_fund',
            'bonuses_payroll_recurring_income', 'bonuses_other',
            'bonuses_step_up_clause', 'maximum_allowable_drop', 'principal_balloon',
        ]
 
        tipo_interes = contrato_info.get('dropdown-tipo-interes')
        campos_tipo_interes = {
            1: ['dropdown-indice-referencia', 'input-diferencial', 'periodicidad-reprecio',
                'input-tipo-inicial-variable', "fch-fin-intinicial-variable", 'input-tipo-variable',
                'fch-reprecio', 'input-suelo', 'input-techo', 'input-tipo-inicial', "fch-fin-intinicial",
                'dropdown-indice-referencia-mixta', 'input-diferencial-mixta', "periodicidad-reprecio-mixta",
                'fch-reprecio-mixta', 'input-suelo-mixta', 'input-techo-mixta', 'input-tipo-mixta'],
            2: ['input-tipo-fijo', 'dropdown-indice-referencia-mixta', 'input-diferencial-mixta', "periodicidad-reprecio-mixta",
                'fch-reprecio-mixta', 'input-suelo-mixta', 'input-techo-mixta', 'input-tipo-mixta',
                'input-tipo-inicial', "fch-fin-intinicial"],
            3: ['input-tipo-fijo', 'dropdown-indice-referencia', 'input-diferencial', 'periodicidad-reprecio',
                'fch-reprecio', 'input-suelo', 'input-techo',
                'input-tipo-inicial-variable', "fch-fin-intinicial-variable", 'input-tipo-variable'],
            4: ['input-tipo-fijo', 'dropdown-indice-referencia', 'input-diferencial', 'periodicidad-reprecio',
                'fch-reprecio', 'input-suelo', 'input-techo', 'input-tipo-inicial', "fch-fin-intinicial",
                'dropdown-indice-referencia-mixta', 'input-diferencial-mixta', "periodicidad-reprecio-mixta",
                'fch-reprecio-mixta', 'input-suelo-mixta', 'input-techo-mixta', 'input-tipo-mixta',
                'input-tipo-inicial-variable', "fch-fin-intinicial-variable", 'input-tipo-variable'],
        }

        campos_a_excluir_tipo_interes = campos_tipo_interes.get(tipo_interes, [])
        contract_field_mapping_filtrado = {
            k: v for k, v in contract_field_mapping.items()
            if k not in campos_a_excluir_tipo_interes and v is not None
        }

        tipo_amortizacion = contrato_info.get('tipo-amortizacion')
        campos_tipo_amortizacion = {
            1: ['principal-ballon', 'periodicidad-interes-fr', 'periodicidad-principal-fr', 'fch-principal-fr', 'fch-intereses-fr'],
            2: ['periodicidad-interes', 'periodicidad-principal', 'fch-principal', 'fch-intereses'],
            3: ['periodicidad-interes', 'periodicidad-principal', 'fch-principal', 'fch-intereses'],
        }

        campos_a_excluir_tipo_amortizacion = campos_tipo_amortizacion.get(tipo_amortizacion, [])
        contract_field_mapping_filtrado_fin = {
            k: v for k, v in contract_field_mapping_filtrado.items()
            if k not in campos_a_excluir_tipo_amortizacion and v is not None
        }
 
        updates = {}
        campos_actualizados = set() 
        current_app.logger.info("Actualizando el contrato ID: %d", id_contrato)

        for component_id, model_field in contract_field_mapping_filtrado_fin.items():
            value = contrato_info.get(component_id)

            # switches / overrides
            if model_field == "operation_without_maturity": 
                value = bool(value)

            elif model_field == "banker" and banquero_valor_otro not in (None, "", dash.no_update):
                value = banquero_valor_otro

            elif model_field == "office" and oficina_otro not in (None, "", dash.no_update):
                value = oficina_otro

            elif model_field == "approval_user" and uaprobacion_otro not in (None, "", dash.no_update):
                value = uaprobacion_otro

            elif model_field == "formalization_user" and uformalizacion_otro not in (None, "", dash.no_update):
                value = uformalizacion_otro

            # índice referencia: prioriza "mixta" si viene
            elif model_field == "reference_index":
                if indice_mixta_otro not in (None, "", dash.no_update):
                    value = indice_mixta_otro
                elif indice_otro not in (None, "", dash.no_update):
                    value = indice_otro

            # porcentajes -> dividir
            elif model_field in campos_dividir and value not in (None, "", dash.no_update) and model_field not in campos_actualizados:
                try:
                    value = float(value) / 100
                except (ValueError, TypeError):
                    return True, True, dash.no_update, html.Div(
                        f"El campo '{model_field}' debe ser numérico.",
                        className="text-danger"
                    )
            else:
                value = None if value in ("", dash.no_update) else value 
 
            value, err = _normalize_and_validate_value(model_field, value)
            if err:
                return True, True, dash.no_update, html.Div(err, className="text-danger")
                
            # fechas -> datetime.date o None
            if _is_date_like_column(Contract, model_field):
                value = _parse_date_for_db(value)

            updates[model_field] = value
            campos_actualizados.add(model_field)

        # UPDATE directo (no materializa filas, no peta por fechas corruptas)
        rows = (
            db.session.query(Contract)
            .filter(Contract.id == id_contrato)
            .update(updates, synchronize_session=False)
        )

        if rows == 0:
            current_app.logger.warning("No se encontró contrato con ID: %d para guardar cambios.", id_contrato)
            return True, True, dash.no_update, dash.no_update

        db.session.commit()

        # En el caso de los avales, se añade su dispuesto
        try:
            current_app.logger.info("Attempting upload of additional fields in contract")
            update_avales_dispuestos(contract_info=contrato_info)
        except Exception as e:
            current_app.logger.error(f"Failed adding outstanding balance to guarantee: {e}")


        # forzar refresh de url (igual que lo hacías)
        parsed_url = urlparse(current_href)
        query_params = parse_qs(parsed_url.query)
        query_params["_"] = int(time.time())
        new_query = urlencode(query_params, doseq=True)
        forced_url = urlunparse(parsed_url._replace(query=new_query))

        return False, False, forced_url, []

    except Exception as e: 
        current_app.logger.error("Error al guardar el contrato: %s", e)
        return True, True, dash.no_update, dash.no_update
 
@dash.callback(
    Output("modal-view-contrato", "is_open", allow_duplicate=True),
    Input("btn-cerrar-modal-view-contrato", "n_clicks"),
    State("modal-view-contrato", "is_open"),
    prevent_initial_call=True,
)
def cerrar_modal_view(n_cerrar, is_open):
    """Cerrar modal de contrato"""
    if n_cerrar:
        current_app.logger.info("Cerrando modal de contrato de la vista.")
        return False
    return is_open

# Callback para interactuar con el boton de eliminacion
@dash.callback(
    Output("modal-delete-contract", "is_open", allow_duplicate=True),
    Output("url", "href"),   
    Input("btn-confirmar-eliminar-contract", "n_clicks"),
    Input("btn-cancelar-eliminar-contract", "n_clicks"),
    State("url", "search"),
    prevent_initial_call=True,
)
def eliminar_contrato(n_clicks_delete, n_clicks_cancelar, url):
    try:
        if n_clicks_cancelar:
            current_app.logger.info("Eliminación de contrato cancelada.")
            return False, dash.no_update

        if not n_clicks_delete:
            return dash.no_update, dash.no_update

        params = get_url_params(url)
        id_contrato = int(params["id_contrato"][0])
        current_app.logger.info("Eliminando contrato ID: %d", id_contrato)
        with current_app.app_context():
            try:
                contrato = db.session.query(Contract).filter(Contract.id == id_contrato).first()
                if contrato:
                    db.session.delete(contrato)
                    db.session.commit()
                    current_app.logger.info("Contrato ID: %d eliminado exitosamente.", id_contrato)
                else:
                    current_app.logger.warning(
                        "No se encontró contrato con ID: %d para eliminar.", id_contrato
                    )
            except Exception as e:
                db.session.rollback() 
                current_app.logger.error("Error al eliminar contrato ID: %d - %s", id_contrato, e)

        return False, "/gestion/contratos"
    except Exception as e:
        current_app.logger.error("Error al eliminar contrato ID: %d - %s", id_contrato, e)
        return False, dash.no_update


# ==================== CALLBACKS DE FORMULARIO CONDICIONAL ====================
@dash.callback(
    Output(f"{prefix}fecha-vencimiento-container", "style"),
    Input(f"{prefix}switch-sin-vencimiento", "value"),
)
def toggle_fecha_vencimiento(switch_value):
    """Mostrar/ocultar fecha de vencimiento"""
    current_app.logger.info("Cambiando visualización de fecha de vencimiento. Valor del switch: %s",switch_value,)
    try:
        if "sin_vencimiento" in switch_value:
            current_app.logger.info("Ocultando componente de fecha de vencimiento.")
            return {"display": "none"}
        current_app.logger.info("Mostrando componente de fecha de vencimiento.")
        return {"display": "block"}
    except Exception as e:
        current_app.logger.exception("Error al cambiar visualización de fecha de vencimiento: %s", str(e))
        return {"display": "block"}


@dash.callback(
    Output(f"{prefix}campo-fijo", "style"),
    Output(f"{prefix}campo-variable", "style"),
    Output(f"{prefix}campo-mixta", "style"),
    Input(f"{prefix}dropdown-tipo-interes", "value"),
)
def mostrar_campos_tipo_interes(tipo):
    """Mostrar campos según tipo de interés"""
    current_app.logger.info("Valor seleccionado en 'dropdown-tipo-interes': %s", tipo)

    try:
        estilos = {"display": "none"}
        if tipo == 1:
            current_app.logger.info("Mostrando campo fijo.")
            return {"display": "block"}, estilos, estilos
        elif tipo == 2:
            current_app.logger.info("Mostrando campo variable.")
            return estilos, {"display": "block"}, estilos
        elif tipo == 3:
            current_app.logger.info("Mostrando campo mixta.")
            return estilos, estilos, {"display": "block"}
        else:
            current_app.logger.info("No hay tipo de interés seleccionado, ocultando todos los campos.")
            return estilos, estilos, estilos
    except Exception as e:
        current_app.logger.exception("Error al mostrar campos según tipo de interés: %s", str(e))
        return estilos, estilos, estilos
    

@dash.callback(
    Output(f"{prefix}campo-vencimiento", "style"),
    Output(f"{prefix}campo-francesa", "style"),
    Input(f"{prefix}tipo-amortizacion", "value"),
)
def mostrar_campos_tipo_amortizacion(tipo):
    """Mostrar campos según tipo de amortización"""
    current_app.logger.info("Valor seleccionado en 'tipo-amortizacion': %s", tipo)

    try:
        estilos = {"display": "none"}
        if tipo == 1:
            current_app.logger.info("Mostrando campo de vencimiento.")
            return {"display": "block"}, estilos
        elif tipo in [2, 3]:
            current_app.logger.info("Mostrando campo francesa.")
            return estilos, {"display": "block"}
        else:
            current_app.logger.info("No hay tipo de amortización seleccionado; ocultando todos los campos.")
            return estilos, estilos
    except Exception as e:
        current_app.logger.exception("Error al mostrar campos según tipo de amortización: %s", str(e))
        return estilos, estilos
    

# # ==================== CALLBACKS DE EDICION ====================
def get_modal_edit_view_contract():
    """Modal de confirmación para editar contrato""" 
    return dbc.Modal(
        [
            dbc.ModalHeader(html.Strong("Editar contrato")),
            dbc.ModalBody("¿Estás seguro de que quieres editar este contrato?"),
            dbc.ModalFooter(
                [
                    dbc.Button("No", id="btn-cancelar-editar-view-contrato", color="secondary", className="me-2",),
                    dbc.Button( "Sí", id="btn-confirmar-editar-view-contrato", color="primary"),
                ]
            ),
        ], id="modal-confirmar-view-edicion", centered=True, is_open=True,
    ) 

@dash.callback(
    Output("contenedor-modal-editar-view-contrato", "children", allow_duplicate=True),
    Input("btn-guardar-contrato-view-contract", "n_clicks"),
    prevent_initial_call=True,
)
def mostrar_modal_editar(n_clicks):
    """Mostrar modal de confirmación de edición"""
    current_app.logger.info("Intento de mostrar el modal de confirmación de edición.") 
    try:
        if n_clicks: 
            current_app.logger.info("Botón de edición clickeado, mostrando modal de confirmación.")
            return get_modal_edit_view_contract()
        current_app.logger.info("Prevent update: botón de edición no clickeado.")
        return dash.no_update
    except Exception as e:
        current_app.logger.exception("Error al intentar mostrar el modal de edición: %s", str(e))
        return dash.no_update


@dash.callback(
    Output("contenedor-modal-editar-view-contrato", "children", allow_duplicate=True),
    Input("btn-cancelar-editar-view-contrato", "n_clicks"),
    prevent_initial_call=True,
)
def cerrar_modal_eliminar(n_cancelar):
    """Cerrar modal de edición"""
    current_app.logger.info("Intento de cerrar el modal de edición.")

    try:
        if n_cancelar:
            current_app.logger.info("Botón de cancelación clickeado, cerrando modal de edición.")
            return []
        current_app.logger.info("Prevent update: botón de cancelación no clickeado.")
        raise dash.no_update
    except Exception as e:
        current_app.logger.exception("Error al intentar cerrar el modal de edición: %s", str(e))
        raise dash.no_update