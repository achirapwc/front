
from typing import Optional
from datetime import datetime, date

class SecurityPriceDto:
    valuation: Optional[float] = None
    date_security_price: Optional[date] 

    def parse_date(cls, value):
        
        if isinstance(value, str):
            return datetime.strptime(value, "%Y-%m-%d").date()
        return value
