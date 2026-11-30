

from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Date, SmallInteger, BigInteger
from datetime import datetime
from src.extensions import db

class ContractAud(db.Model):
    """Tabla de auditoría de contratos - Modelo completo"""
    __tablename__ = 'contract_aud'
    
    # ============================================
    # CLAVE PRIMARIA COMPUESTA
    # ============================================
    id = Column(BigInteger, primary_key=True, nullable=False)
    rev = Column(Integer, primary_key=True, nullable=False)
    
    # ============================================
    # TIPO DE OPERACIÓN
    # ============================================
    revtype = Column(SmallInteger, nullable=True)
    
    # ============================================
    # CAMPOS MONETARIOS
    # ============================================
    amount_granted_currency = Column(Float, nullable=True)
    amount_granted_euros = Column(Float, nullable=True)
    bonuses_investment_product_pension_fund = Column(Float, nullable=True)
    bonuses_life_insurance = Column(Float, nullable=True)
    bonuses_other = Column(Float, nullable=True)
    bonuses_payroll_recurring_income = Column(Float, nullable=True)
    bonuses_step_up_clause = Column(Float, nullable=True)
    change_of_conditions_fee = Column(Float, nullable=True)
    commission = Column(Float, nullable=True)
    initial_annual_interest_rate = Column(Float, nullable=True)
    interest_rate_cap = Column(Float, nullable=True)
    interest_rate_floor = Column(Float, nullable=True)
    maintenance_commission = Column(Float, nullable=True)
    margin_call = Column(Float, nullable=True)
    maximum_allowable_drop = Column(Float, nullable=True)
    non_availability_fee = Column(Float, nullable=True)
    opening_commission = Column(Float, nullable=True)
    partial_cancellation_fee = Column(Float, nullable=True)
    portfolio_amount_under_step_up = Column(Float, nullable=True)
    principal_balloon = Column(Float, nullable=True)
    spread = Column(Float, nullable=True)
    stop_out = Column(Float, nullable=True)
    study_commission = Column(Float, nullable=True)
    total_cancellation_fee = Column(Float, nullable=True)
    valuation_limit_in_euro = Column(Float, nullable=True)
    value_of_annual_interest_rate = Column(Float, nullable=True)
    
    # ============================================
    # FECHAS
    # ============================================
    approval_date = Column(Date, nullable=True)
    created_date = Column(DateTime, nullable=True)
    date_of_the_next_commission = Column(Date, nullable=True)
    date_of_the_next_instalment_of_principal = Column(Date, nullable=True)
    date_of_the_next_interest_payment = Column(Date, nullable=True)
    date_of_the_next_maintenance_commission = Column(Date, nullable=True)
    date_of_the_next_non_disposition_commission = Column(Date, nullable=True)
    end_date_of_the_initial_interest_rate = Column(Date, nullable=True)
    expiry_date = Column(Date, nullable=True)
    formalization_date = Column(Date, nullable=True)
    modified_date = Column(DateTime, nullable=True)
    next_repricing_date = Column(Date, nullable=True)
    next_tacit_renewal_date = Column(Date, nullable=True)
    request_date = Column(Date, nullable=True)
    notary_sign_date = Column(Date, nullable=True)
    
    # ============================================
    # CAMPOS DE TEXTO
    # ============================================
    approval_user = Column(String(255), nullable=True)
    banker = Column(String(255), nullable=True)
    contract_number = Column(String(255), nullable=True)
    credit_proposal = Column(String(255), nullable=True)
    office = Column(String(255), nullable=True)
    operation_currency = Column(String(255), nullable=True)
    operation_destination = Column(String(255), nullable=True)
    pdf_contract = Column(String(255), nullable=True)
    reference_index = Column(String(255), nullable=True)
    risky_sub_product = Column(String(255), nullable=True)
    source_system = Column(String(255), nullable=True)
    formalization_user = Column(String(255), nullable=True)
    
    # ============================================
    # CAMPOS NUMÉRICOS ENTEROS
    # ============================================
    deadline = Column(Integer, nullable=True)
    sequence = Column(Integer, nullable=True)
    
    # ============================================
    # CAMPOS BOOLEANOS
    # ============================================
    operation_without_maturity = Column(Boolean, nullable=True)
    
    # ============================================
    # FOREIGN KEYS (IDs de relaciones)
    # ============================================
    deadline_unit_id = Column(BigInteger, nullable=True)
    depreciation_rate_id = Column(BigInteger, nullable=True)
    guarantee_type_id = Column(BigInteger, nullable=True)
    interest_rate_mode_id = Column(BigInteger, nullable=True)
    interest_instalments_periodicity_id = Column(BigInteger, nullable=True)
    principal_repayments_periodicity_id = Column(BigInteger, nullable=True)
    periodicity_of_the_guarantee_commission_id = Column(BigInteger, nullable=True)
    maintenance_fee_periodicity_id = Column(BigInteger, nullable=True)
    availability_commission_periodicity_id = Column(BigInteger, nullable=True)
    rating_frequency_id = Column(BigInteger, nullable=True)
    periodicity_id = Column(BigInteger, nullable=True)
    risky_product_id = Column(BigInteger, nullable=True)
    status_id = Column(BigInteger, nullable=True)
    tactical_renewal_periodicity_id = Column(BigInteger, nullable=True)
    
    def __repr__(self):
        return f'<ContractAud(id={self.id}, rev={self.rev}, revtype={self.operation_type}, contract_number={self.contract_number})>'
    
    @property
    def operation_type(self):
        """Retorna el tipo de operación en texto"""
        return {
            0: 'INSERT',
            1: 'UPDATE',
            2: 'DELETE'
        }.get(self.revtype, 'UNKNOWN')
    
    @property
    def operation_type_es(self):
        """Retorna el tipo de operación en español"""
        return {
            0: 'Creación',
            1: 'Modificación',
            2: 'Eliminación'
        }.get(self.revtype, 'Desconocido')
    
    @property
    def operation_icon(self):
        """Retorna un icono para el tipo de operación"""
        return {
            0: '➕',
            1: '✏️',
            2: '🗑️'
        }.get(self.revtype, '❓')


# ============================================
# FUNCIONES AUXILIARES PARA CONSULTAS
# ============================================

def get_contract_history(contract_id, limit=None):
    """
    Obtiene el historial completo de auditoría de un contrato
    
    Args:
        contract_id: ID del contrato
        limit: Número máximo de registros a retornar
    
    Returns:
        Lista de objetos ContractAud ordenados por rev descendente
    """
    query = ContractAud.query.filter_by(id=contract_id)\
        .order_by(ContractAud.rev.desc())
    
    if limit:
        query = query.limit(limit)
    
    return query.all()


def get_new_contracts(days=7):
    """
    Obtiene los contratos creados en los últimos N días
    
    Args:
        days: Número de días hacia atrás
    
    Returns:
        Lista de ContractAud con revtype=0 (INSERT)
    """
    from datetime import timedelta
    cutoff = datetime.utcnow() - timedelta(days=days)
    
    return ContractAud.query.filter(
        ContractAud.revtype == 0,
        ContractAud.created_date >= cutoff
    ).order_by(ContractAud.created_date.desc()).all()


def get_contracts_baja(days=7):
    """
    Obtiene los contratos dados de baja en los últimos N días
    Similar a tu vista materializada 'contratos_baja'
    
    Args:
        days: Número de días hacia atrás
    
    Returns:
        Lista de contratos dados de baja
    """
    from datetime import timedelta
    cutoff = datetime.utcnow() - timedelta(days=days)
    
    return ContractAud.query.filter(
        ContractAud.revtype == 1,  # UPDATE
        ContractAud.status_id == 2,  # Asumiendo que 2 es el estado "baja"
        ContractAud.modified_date >= cutoff
    ).order_by(ContractAud.modified_date.desc()).all()


def get_cambio_limites(contract_id=None):
    """
    Obtiene cambios en los límites de contratos
    Similar a tu vista materializada 'cambio_de_limites'
    
    Args:
        contract_id: ID del contrato (opcional, si None devuelve todos)
    
    Returns:
        Lista de diccionarios con cambios de límites
    """
    from sqlalchemy import func, and_
    from sqlalchemy.sql.expression import case
    
    query = db.session.query(
        ContractAud.id,
        ContractAud.contract_number,
        ContractAud.amount_granted_euros,
        ContractAud.modified_date,
        ContractAud.rev,
        func.lag(ContractAud.amount_granted_euros).over(
            partition_by=ContractAud.id,
            order_by=ContractAud.rev
        ).label('limite_anterior')
    ).filter(
        ContractAud.revtype.in_([0, 1])  # INSERT o UPDATE
    )
    
    if contract_id:
        query = query.filter(ContractAud.id == contract_id)
    
    results = query.all()
    
    # Filtrar solo los que tienen cambios reales
    cambios = []
    for row in results:
        if row.limite_anterior is not None and row.limite_anterior != row.amount_granted_euros:
            cambios.append({
                'contract_id': row.id,
                'contract_number': row.contract_number,
                'limite_anterior': row.limite_anterior,
                'limite_actual': row.amount_granted_euros,
                'diferencia': row.amount_granted_euros - row.limite_anterior,
                'modified_date': row.modified_date,
                'rev': row.rev
            })
    
    return cambios


def compare_contract_versions(contract_id, rev1, rev2):
    """
    Compara dos versiones de un contrato
    
    Args:
        contract_id: ID del contrato
        rev1: Número de revisión antigua
        rev2: Número de revisión nueva
    
    Returns:
        Diccionario con las diferencias entre ambas versiones
    """
    version1 = ContractAud.query.filter_by(id=contract_id, rev=rev1).first()
    version2 = ContractAud.query.filter_by(id=contract_id, rev=rev2).first()
    
    if not version1 or not version2:
        return None
    
    changes = {}
    
    # Lista de campos importantes a comparar
    fields_to_compare = [
        'amount_granted_euros',
        'status_id',
        'initial_annual_interest_rate',
        'spread',
        'expiry_date',
        'margin_call',
        'commission',
        'maintenance_commission',
        'operation_without_maturity',
        'deadline',
        'reference_index',
        'interest_rate_cap',
        'interest_rate_floor'
    ]
    
    for field in fields_to_compare:
        old_value = getattr(version1, field)
        new_value = getattr(version2, field)
        
        if old_value != new_value:
            changes[field] = {
                'old': old_value,
                'new': new_value,
                'field_name_es': field.replace('_', ' ').title()
            }
    
    return changes


def get_latest_version(contract_id):
    """
    Obtiene la última versión auditada de un contrato
    
    Args:
        contract_id: ID del contrato
    
    Returns:
        Objeto ContractAud con la última revisión
    """
    return ContractAud.query.filter_by(id=contract_id)\
        .order_by(ContractAud.rev.desc())\
        .first()


def get_field_history(contract_id, field_name):
    """
    Obtiene el historial de cambios de un campo específico
    
    Args:
        contract_id: ID del contrato
        field_name: Nombre del campo a rastrear
    
    Returns:
        Lista de diccionarios con el historial del campo
    """
    audits = ContractAud.query.filter_by(id=contract_id)\
        .order_by(ContractAud.rev).all()
    
    history = []
    for audit in audits:
        value = getattr(audit, field_name, None)
        history.append({
            'rev': audit.rev,
            'value': value,
            'modified_date': audit.modified_date,
            'revtype': audit.operation_type
        })
    
    return history


def get_contracts_with_recent_changes(field_name, days=7):
    """
    Obtiene contratos que han tenido cambios en un campo específico
    
    Args:
        field_name: Nombre del campo
        days: Número de días hacia atrás
    
    Returns:
        Lista de contratos con cambios recientes en ese campo
    """
    from datetime import timedelta
    cutoff = datetime.utcnow() - timedelta(days=days)
    
    return ContractAud.query.filter(
        ContractAud.revtype == 1,  # Solo UPDATE
        ContractAud.modified_date >= cutoff
    ).order_by(ContractAud.modified_date.desc()).all()
