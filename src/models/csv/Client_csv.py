from dataclasses import dataclass
import pandas as pd

@dataclass
class ClientCsv:
    code: str
    source_system: str
    document_type: str
    document_number: str
    client_name: str
    first_surname: str
    second_surname: str
    accounting_sector: str
    activity_sector: str
    country_of_residence: str
    short_term_rating_agency: str
    short_term_rating: str
    short_term_rating_date: str
    long_term_rating_agency: str
    long_term_rating: str
    long_term_rating_date: str

    COLUMN_NAMES = {
        "code": "IDENTIFICADOR",
        "source_system": "SISTEMAFUENTE",
        "document_type": "TIPODOCUMENTO",
        "document_number": "NUMERODOCUMENTO",
        "client_name": "NOMBRE",
        "first_surname": "APELLIDO1",
        "second_surname": "APELLIDO2",
        "accounting_sector": "SECTORCONTABLE",
        "activity_sector": "SECTORACTIVIDAD",
        "country_of_residence": "PAISRESIDENCIA",
        "short_term_rating_agency": "AGENCIARATINGCORTO",
        "short_term_rating": "RATINGCORTO",
        "short_term_rating_date": "FECHARATINGCORTO",
        "long_term_rating_agency": "AGENCIARATINGLARGO",
        "long_term_rating": "RATINGLARGO",
        "long_term_rating_date": "FECHARATINGLARGO",
    }


    def __init__(self, row: pd.Series):
        for attr, column_name in self.COLUMN_NAMES.items():
            value = row.get(column_name, None)
            setattr(self, attr, None if pd.isna(value) else value)
