from dataclasses import dataclass
import pandas as pd

@dataclass
class ContractCsv:
    prestac: str
    contract_number: str
    mont_da: str
    operation_currency: str
    interest_rate_mode: str
    expiry_date: str
    reference_index: str
    status_id: str
    principal_instalments_periodicity_id: str
    date_next_interest_payment: str
    outstanding_balance: str

    COLUMN_NAMES = {
        "prestac": "PRESTAC",
        "contract_number": "CONTRATO",
        "mont_da": "MONT_DA",
        "operation_currency": "DIVISA",
        "interest_rate_mode": "MOD_INT_DA",
        "expiry_date": "FEC_VENC_DA",
        "reference_index": "IND_REF_DA",
        "status_id": "SITUA",
        "principal_instalments_periodicity_id": "PER_LIQ",
        "date_next_interest_payment": "FEC_PROX_PAG",
        "outstanding_balance": "SALDO_POS",
    }

    def __init__(self, row: pd.Series):
        for attr, column_name in self.COLUMN_NAMES.items():
            value = row.get(column_name, None)
            setattr(self, attr, None if pd.isna(value) else value)
