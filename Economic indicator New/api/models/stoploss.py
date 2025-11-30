from pydantic import BaseModel
from typing import List, Optional

class PriceData(BaseModel):
    symName: str
    high: float
    low: float
    close: float

class MarketPrices(BaseModel):
    origin_price: float
    origin_spy: float
    origin_qqq: float
    origin_tqqq: float
    current_price: float
    current_spy: float
    current_qqq: float
    current_tqqq: float

class StoplossConfig(BaseModel):
    STD: float = 2.0
    SPY: int = 1
    QQQ: int = 1
    TQQQ: int = 1
    multiplySPY: float = 1.5
    multiplyQQQ: float = 1.5
    multiplyTQQQ: float = 1.0

class StoplossRequest(BaseModel):
    position_type: str  # "long" or "short"
    prices: MarketPrices
    current_price_data: PriceData
    tenth_close: float
    last_stoploss: float
    order_date: Optional[str] = None  # For AFTERDAYS check
    stoploss_remark: Optional[str] = None  # "AFTERDAYS", "ABOVEPRICE", or "Default"
    config: Optional[StoplossConfig] = None

class StoplossResponse(BaseModel):
    calculated_stoploss: float
    previous_stoploss: float
    final_stoploss: float
    stoploss_percentages: List[float]
    stoploss_candidates: List[float]
    change_percentage: float
    message: str
    remark: str
