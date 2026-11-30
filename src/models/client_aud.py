from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Date, SmallInteger, BigInteger
from datetime import datetime
from src.extensions import db

class ClientAud(db.Model):
    """Tabla de auditoría de clientes - Modelo completo"""
    __tablename__ = 'client_aud'
    __table_args__ = {'schema': 'auger'}
    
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
    # CAMPOS DE IDENTIFICACIÓN
    # ============================================
    client_name = Column(String(255), nullable=True)
    first_surname = Column(String(255), nullable=True)
    second_surname = Column(String(255), nullable=True)
    code = Column(String(255), nullable=True)
    document_number = Column(String(255), nullable=True)
    
    # ============================================
    # CAMPOS DE CLASIFICACIÓN
    # ============================================
    accounting_sector = Column(String(255), nullable=True)
    activity_sector = Column(String(255), nullable=True)
    country_of_residence = Column(String(255), nullable=True)
    source_system = Column(String(255), nullable=True)
    
    # ============================================
    # CAMPOS MONETARIOS
    # ============================================
    annualfteeemployment = Column(Float, nullable=True)
    assets_in_euro = Column(Float, nullable=True)
    income_amount = Column(Float, nullable=True)
    life_insurance_premium_amount = Column(Float, nullable=True)
    pension_funds = Column(Float, nullable=True)
    turnover_in_euros = Column(Float, nullable=True)
    
    # ============================================
    # CAMPOS DE RATING
    # ============================================
    long_term_rating = Column(String(255), nullable=True)
    short_term_rating = Column(String(255), nullable=True)
    long_term_rating_agency = Column(String(255), nullable=True)
    short_term_rating_agency = Column(String(255), nullable=True)
    
    # ============================================
    # FECHAS
    # ============================================
    created_date = Column(DateTime, nullable=True)
    modified_date = Column(DateTime, nullable=True)
    start_date = Column(Date, nullable=True)
    end_date = Column(Date, nullable=True)
    date_of_annual_accounts = Column(Date, nullable=True)
    date_of_the_long_term_rating = Column(Date, nullable=True)
    date_of_the_short_term_rating = Column(Date, nullable=True)
    
    # ============================================
    # CAMPOS BOOLEANOS
    # ============================================
    is_active = Column(Boolean, nullable=True)
    
    # ============================================
    # FOREIGN KEYS (IDs de relaciones)
    # ============================================
    document_type_id = Column(BigInteger, nullable=True)
    rating_id = Column(BigInteger, nullable=True)
    short_rating_id = Column(BigInteger, nullable=True)
    
    def __repr__(self):
        return f'<ClientAud(id={self.id}, rev={self.rev}, revtype={self.operation_type}, name={self.full_name})>'
    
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
    
    @property
    def full_name(self):
        """Retorna el nombre completo del cliente"""
        if self.client_name:
            return self.client_name
        
        parts = [self.first_surname, self.second_surname]
        return ' '.join(filter(None, parts)) or 'Sin nombre'
    
    @property
    def is_company(self):
        """Determina si es una empresa o persona física"""
        return bool(self.client_name)


# ============================================
# FUNCIONES AUXILIARES PARA CONSULTAS
# ============================================

def get_client_history(client_id, limit=None):
    """
    Obtiene el historial completo de auditoría de un cliente
    
    Args:
        client_id: ID del cliente
        limit: Número máximo de registros a retornar
    
    Returns:
        Lista de objetos ClientAud ordenados por rev descendente
    """
    query = ClientAud.query.filter_by(id=client_id)\
        .order_by(ClientAud.rev.desc())
    
    if limit:
        query = query.limit(limit)
    
    return query.all()


def get_new_clients(days=7):
    """
    Obtiene los clientes creados en los últimos N días
    
    Args:
        days: Número de días hacia atrás
    
    Returns:
        Lista de ClientAud con revtype=0 (INSERT)
    """
    from datetime import timedelta
    cutoff = datetime.utcnow() - timedelta(days=days)
    
    return ClientAud.query.filter(
        ClientAud.revtype == 0,
        ClientAud.created_date >= cutoff
    ).order_by(ClientAud.created_date.desc()).all()


def get_clients_baja(days=7):
    """
    Obtiene los clientes dados de baja en los últimos N días
    
    Args:
        days: Número de días hacia atrás
    
    Returns:
        Lista de clientes dados de baja
    """
    from datetime import timedelta
    cutoff = datetime.utcnow() - timedelta(days=days)
    
    return ClientAud.query.filter(
        ClientAud.revtype == 1,  # UPDATE
        ClientAud.is_active == False,
        ClientAud.modified_date >= cutoff
    ).order_by(ClientAud.modified_date.desc()).all()


def get_clients_with_rating_changes(days=30):
    """
    Obtiene clientes con cambios en su rating en los últimos N días
    
    Args:
        days: Número de días hacia atrás
    
    Returns:
        Lista de diccionarios con cambios de rating
    """
    from datetime import timedelta
    from sqlalchemy import func
    
    cutoff = datetime.utcnow() - timedelta(days=days)
    
    query = db.session.query(
        ClientAud.id,
        ClientAud.client_name,
        ClientAud.long_term_rating,
        ClientAud.short_term_rating,
        ClientAud.modified_date,
        ClientAud.rev,
        func.lag(ClientAud.long_term_rating).over(
            partition_by=ClientAud.id,
            order_by=ClientAud.rev
        ).label('rating_anterior_lt'),
        func.lag(ClientAud.short_term_rating).over(
            partition_by=ClientAud.id,
            order_by=ClientAud.rev
        ).label('rating_anterior_st')
    ).filter(
        ClientAud.revtype.in_([0, 1]),
        ClientAud.modified_date >= cutoff
    )
    
    results = query.all()
    
    # Filtrar solo los que tienen cambios reales
    cambios = []
    for row in results:
        lt_changed = row.rating_anterior_lt is not None and row.rating_anterior_lt != row.long_term_rating
        st_changed = row.rating_anterior_st is not None and row.rating_anterior_st != row.short_term_rating
        
        if lt_changed or st_changed:
            cambios.append({
                'client_id': row.id,
                'client_name': row.client_name,
                'long_term_rating_anterior': row.rating_anterior_lt,
                'long_term_rating_actual': row.long_term_rating,
                'short_term_rating_anterior': row.rating_anterior_st,
                'short_term_rating_actual': row.short_term_rating,
                'modified_date': row.modified_date,
                'rev': row.rev
            })
    
    return cambios


def compare_client_versions(client_id, rev1, rev2):
    """
    Compara dos versiones de un cliente
    
    Args:
        client_id: ID del cliente
        rev1: Número de revisión antigua
        rev2: Número de revisión nueva
    
    Returns:
        Diccionario con las diferencias entre ambas versiones
    """
    version1 = ClientAud.query.filter_by(id=client_id, rev=rev1).first()
    version2 = ClientAud.query.filter_by(id=client_id, rev=rev2).first()
    
    if not version1 or not version2:
        return None
    
    changes = {}
    
    # Lista de campos importantes a comparar
    fields_to_compare = [
        'client_name',
        'first_surname',
        'second_surname',
        'document_number',
        'country_of_residence',
        'accounting_sector',
        'activity_sector',
        'assets_in_euro',
        'turnover_in_euros',
        'income_amount',
        'long_term_rating',
        'short_term_rating',
        'is_active',
        'annualfteeemployment',
        'pension_funds',
        'life_insurance_premium_amount'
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


def get_latest_client_version(client_id):
    """
    Obtiene la última versión auditada de un cliente
    
    Args:
        client_id: ID del cliente
    
    Returns:
        Objeto ClientAud con la última revisión
    """
    return ClientAud.query.filter_by(id=client_id)\
        .order_by(ClientAud.rev.desc())\
        .first()


def get_client_field_history(client_id, field_name):
    """
    Obtiene el historial de cambios de un campo específico de un cliente
    
    Args:
        client_id: ID del cliente
        field_name: Nombre del campo a rastrear
    
    Returns:
        Lista de diccionarios con el historial del campo
    """
    audits = ClientAud.query.filter_by(id=client_id)\
        .order_by(ClientAud.rev).all()
    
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


def get_clients_by_sector(sector_type='activity', sector_value=None):
    """
    Obtiene el historial de clientes por sector
    
    Args:
        sector_type: 'activity' o 'accounting'
        sector_value: Valor del sector (si None, devuelve todos)
    
    Returns:
        Lista de ClientAud
    """
    field = ClientAud.activity_sector if sector_type == 'activity' else ClientAud.accounting_sector
    
    query = ClientAud.query
    
    if sector_value:
        query = query.filter(field == sector_value)
    
    return query.order_by(ClientAud.modified_date.desc()).all()


def get_clients_financial_changes(days=30, threshold_percent=10):
    """
    Obtiene clientes con cambios significativos en métricas financieras
    
    Args:
        days: Número de días hacia atrás
        threshold_percent: Porcentaje de cambio considerado significativo
    
    Returns:
        Lista de diccionarios con cambios financieros significativos
    """
    from datetime import timedelta
    from sqlalchemy import func
    
    cutoff = datetime.utcnow() - timedelta(days=days)
    
    query = db.session.query(
        ClientAud.id,
        ClientAud.client_name,
        ClientAud.assets_in_euro,
        ClientAud.turnover_in_euros,
        ClientAud.income_amount,
        ClientAud.modified_date,
        ClientAud.rev,
        func.lag(ClientAud.assets_in_euro).over(
            partition_by=ClientAud.id,
            order_by=ClientAud.rev
        ).label('assets_anterior'),
        func.lag(ClientAud.turnover_in_euros).over(
            partition_by=ClientAud.id,
            order_by=ClientAud.rev
        ).label('turnover_anterior'),
        func.lag(ClientAud.income_amount).over(
            partition_by=ClientAud.id,
            order_by=ClientAud.rev
        ).label('income_anterior')
    ).filter(
        ClientAud.revtype.in_([0, 1]),
        ClientAud.modified_date >= cutoff
    )
    
    results = query.all()
    
    significant_changes = []
    
    for row in results:
        changes = {}
        
        # Verificar cambios en activos
        if row.assets_anterior and row.assets_in_euro:
            pct_change = abs((row.assets_in_euro - row.assets_anterior) / row.assets_anterior * 100)
            if pct_change >= threshold_percent:
                changes['assets'] = {
                    'anterior': row.assets_anterior,
                    'actual': row.assets_in_euro,
                    'cambio_pct': round(pct_change, 2)
                }
        
        # Verificar cambios en facturación
        if row.turnover_anterior and row.turnover_in_euros:
            pct_change = abs((row.turnover_in_euros - row.turnover_anterior) / row.turnover_anterior * 100)
            if pct_change >= threshold_percent:
                changes['turnover'] = {
                    'anterior': row.turnover_anterior,
                    'actual': row.turnover_in_euros,
                    'cambio_pct': round(pct_change, 2)
                }
        
        # Verificar cambios en ingresos
        if row.income_anterior and row.income_amount:
            pct_change = abs((row.income_amount - row.income_anterior) / row.income_anterior * 100)
            if pct_change >= threshold_percent:
                changes['income'] = {
                    'anterior': row.income_anterior,
                    'actual': row.income_amount,
                    'cambio_pct': round(pct_change, 2)
                }
        
        if changes:
            significant_changes.append({
                'client_id': row.id,
                'client_name': row.client_name,
                'modified_date': row.modified_date,
                'rev': row.rev,
                'changes': changes
            })
    
    return significant_changes


def search_client_audit(search_term, search_fields=None):
    """
    Busca en el historial de auditoría de clientes
    
    Args:
        search_term: Término a buscar
        search_fields: Lista de campos donde buscar (default: nombre y documento)
    
    Returns:
        Lista de ClientAud que coinciden con la búsqueda
    """
    if search_fields is None:
        search_fields = ['client_name', 'first_surname', 'second_surname', 'document_number', 'code']
    
    from sqlalchemy import or_
    
    filters = []
    for field in search_fields:
        if hasattr(ClientAud, field):
            filters.append(getattr(ClientAud, field).ilike(f'%{search_term}%'))
    
    return ClientAud.query.filter(or_(*filters))\
        .order_by(ClientAud.modified_date.desc())\
        .all()