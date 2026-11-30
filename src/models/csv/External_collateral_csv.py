from dataclasses import dataclass
import pandas as pd

@dataclass
class ExternalCollateralCsv:
    contract_number: str
    client_code: str
    collateral_type: str
    external_value_account: str
    pledged_isin: str
    description: str
    pledged_title_number: str
    valuation: str
    valuation_date: str

    COLUMN_NAMES = {
        "contract_number": "Contrato de préstamo",
        "client_code": "Id cliente",
        "collateral_type": "Tipo de colateral",
        "external_value_account": "Cuenta de valores externa",
        "pledged_isin": "ISIN pignorado",
        "description": "Descripción ISIN pignorado",
        "pledged_title_number": "Títulos pignorados",
        "valuation": "Valoración EUR",
        "valuation_date": "Fecha de valoración",
    }

    def __init__(self, row: pd.Series):
        for attr, column_name in self.COLUMN_NAMES.items():
            value = row.get(column_name, None)
            setattr(self, attr, None if pd.isna(value) else value)
