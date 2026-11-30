from dataclasses import dataclass
import pandas as pd


@dataclass
class TITCsv:
    code: str
    isin: str
    number_titles: str
    value_date: str
    valuation: str
    description: str


    COLUMN_INDEX = {
        4: 'code',
        8: 'isin',
        9: 'number_titles',
        11: 'value_date',
        16: 'valuation',
        18: 'description'
    }



    @classmethod
    def from_series(cls, row: pd.Series) -> 'TITCsv':

        kwargs = {field_name: row[idx] for idx, field_name in cls.COLUMN_INDEX.items()}
        return cls(**kwargs)
    


    