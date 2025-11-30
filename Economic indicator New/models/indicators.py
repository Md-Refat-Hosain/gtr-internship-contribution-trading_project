"""Models for the FRED Economic Indicators API."""
from pydantic import BaseModel
from typing import List, Dict, Any, Optional

class Observation(BaseModel):
    """Model for a single economic data observation."""
    date: str
    value: str
    
class IndicatorData(BaseModel):
    """Model for indicator data."""
    indicator: str
    series_id: str
    data: List[Dict[str, Any]]
    
class SearchResult(BaseModel):
    """Model for search result."""
    id: str
    title: str
    units: str = "N/A"
    frequency: str = "N/A"
    seasonal_adjustment: str = "N/A"
    
class SearchResponse(BaseModel):
    """Model for search response."""
    search_term: str
    results: List[SearchResult]
