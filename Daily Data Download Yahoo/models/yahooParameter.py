from pydantic import BaseModel, validator
from dateutil import parser

class Query(BaseModel):
    source: str
    symbol: str 
    interval: str 
    startDate: str | None = None
    endDate: str | None = None
    
    @validator("startDate", "endDate", pre=True, always=True)
    def parse_date(cls, value):
        if value is not None:
            try:
                # Attempt to parse the date using dateutil.parser
                return str(parser.parse(value).date())
            except ValueError:
                raise ValueError(f"Invalid date format for {value}. Please provide a valid date in YYYY-MM-DD format.")

        return None