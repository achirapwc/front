from dataclasses import dataclass
import pandas as pd


@dataclass
class ETECsv:
    code_position: str
    isin_position: str
    number_titles_position: str
    value_date_position: str
    valuation_position: str
    description_position: str


    COLUMN_INDEX = {
        4: 'CODE_POSITION',
        8: 'ISIN_POSITION',
        9: 'NUMBER_TITLES_POSITION',
        11: 'VALUE_DATE_POSITION',
        16: 'VALUATION_POSITION',
        18: 'DESCRIPTION_POSITION'
    }



    @classmethod
    def from_series(cls, row: pd.Series) -> 'ETECsv':

        kwargs = {field_name: row[idx] for idx, field_name in cls.COLUMN_INDEX.items()}
        return cls(**kwargs)