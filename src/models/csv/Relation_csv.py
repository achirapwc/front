from dataclasses import dataclass, field
import pandas as pd


@dataclass
class RelationCsv:
    code: str
    contract_number: str
    intervention_type: str
    intervention_order: str
    intervention_nature: str
    percentage_guaranteed: str
    amount_guaranteed: str
    intervention_start_date: str
    intervention_end_date: str

    COLUMN_NAMES = {
        "IDENTIFICADOR": "code",
        "NUMEROCONTRATO": "contract_number",
        "TIPOINTERVENCION": "intervention_type",
        "ORDENINTERVENCION": "intervention_order",
        "NATURALEZAINTERVENCION": "intervention_nature",
        "PORCENTAJEGARANTIZADO": "percentage_guaranteed",
        "IMPOREGARANTIZADO": "amount_guaranteed",
        "FECHAINICIOINTERVENCION": "intervention_start_date",
        "FECHAFININTERVENCION": "intervention_end_date",
    }


    def __init__(self, row: pd.Series):
        for attr, column_name in self.COLUMN_NAMES.items():
            value = row.get(attr, None)
            setattr(self, column_name, None if pd.isna(value) else value)


    def __str__(self):
        return (
            f"RelationCsv("
            f"code={self.code}, "
            f"contract_number={self.contract_number}, "
            f"intervention_type={self.intervention_type}, "
            f"intervention_order={self.intervention_order}, "
            f"intervention_nature={self.intervention_nature}, "
            f"percentage_guaranteed={self.percentage_guaranteed}, "
            f"amount_guaranteed={self.amount_guaranteed}, "
            f"intervention_start_date={self.intervention_start_date}, "
            f"intervention_end_date={self.intervention_end_date}"
            f")"
        )