from dataclasses import dataclass
import pandas as pd

@dataclass
class HaircutCsv:
    isin: str
    haircut5: str
    haircut10: str
    haircut20: str
    observations: str
    comment: str

    COLUMN_NAMES = {
        "isin": "isin",
        "haircut5": "haircut_5",
        "haircut10": "haircut_10",
        "haircut20": "haircut_20",
        "observations": "observation",
        "comment": "comment",
    }

    def __init__(self, row: pd.Series):
        for attr, column_name in self.COLUMN_NAMES.items():
            value = row.get(column_name, None)
            setattr(self, attr, None if pd.isna(value) else value)
