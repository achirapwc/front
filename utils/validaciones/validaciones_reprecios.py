from dash import html
from src.models.contract import Contract
from src.extensions import db
from flask import current_app

class ErrorValidacionReprecios(Exception):
    """Exception raised for custom error in the application."""

    def __init__(self, message):
        self.message = message
        super().__init__(message)







def validate_reprecios(df):
    check_columnas_reprecios(df)
    check_non_empty_reprecios_file(df)


def check_columnas_reprecios(df):
    columnas = df.columns
    columnas = set(columnas)
    columnas_objetivo = set(["reference_date","reference_index","value_of_interest_rate"])

    if not columnas == columnas_objetivo:
        raise ErrorValidacionReprecios("ERROR: Columnas incorrectas")
    
    return True


def check_non_empty_reprecios_file(df):
    registros_df = df.shape[0]
    if registros_df == 0:
        raise ErrorValidacionReprecios("ERROR: Fichero vacio")
    


from sqlalchemy.exc import SQLAlchemyError

def get_repricing_dates_by_reference():
    """
    Devuelve una lista de diccionarios con:
    next_repricing_date, reference_index
    (valores DISTINCT)
    """
    try:
        resultados = (
            db.session.query(
                Contract.next_repricing_date,
                Contract.reference_index
            )
            .distinct()
            .where(
                Contract.status_id != 2,
                ~(
                    (Contract.amount_granted_euros == 0) &
                    (Contract.risky_product_id == 2)
                ),
                Contract.next_repricing_date.isnot(None)
            )
            .all()
        )

        return [
            {"next_repricing_date": r[0], "reference_index": r[1]}
            for r in resultados
        ]

    except SQLAlchemyError as e:
        db.session.rollback()
        current_app.logger.error(f"Error fetching repricing dates: {e}")
        return []
