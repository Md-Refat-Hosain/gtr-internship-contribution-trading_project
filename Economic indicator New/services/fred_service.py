"""Service for interacting with the FRED API."""
import requests
import pandas as pd
from fastapi import HTTPException
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from config.settings import FRED_API_KEY, FRED_OBSERVATIONS_URL, FRED_SEARCH_URL

def get_indicator_data(
    series_id: str, 
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    limit: int = 1000
) -> Dict[str, Any]:
    """Fetch indicator data from FRED API."""
    # Set default dates if not provided
    if not end_date:
        end_date = datetime.now().strftime("%Y-%m-%d")
    
    if not start_date:
        # Default to 5 years of data if not specified
        start_date = (datetime.now() - timedelta(days=5*365)).strftime("%Y-%m-%d")
    
    # Prepare API request
    params = {
        "series_id": series_id,
        "api_key": FRED_API_KEY,
        "file_type": "json",
        "observation_start": start_date,
        "observation_end": end_date,
        "limit": limit
    }
    
    # Make the request
    response = requests.get(FRED_OBSERVATIONS_URL, params=params)
    
    if response.status_code != 200:
        raise HTTPException(
            status_code=response.status_code, 
            detail=f"FRED API error: {response.text}"
        )
    
    return response.json()

def search_series(search_term: str, limit: int = 10) -> Dict[str, Any]:
    """Search for series in FRED database."""
    params = {
        "search_text": search_term,
        "api_key": FRED_API_KEY,
        "file_type": "json",
        "limit": limit
    }
    
    response = requests.get(FRED_SEARCH_URL, params=params)
    
    if response.status_code != 200:
        raise HTTPException(
            status_code=response.status_code, 
            detail=f"FRED API error: {response.text}"
        )
    
    return response.json()

def process_observations_to_dataframe(observations: List[Dict[str, Any]]) -> pd.DataFrame:
    """Convert observations to a pandas DataFrame and format dates."""
    df = pd.DataFrame(observations)
    
    # Format dates if present
    if 'date' in df.columns:
        df['date'] = pd.to_datetime(df['date'])
        df.sort_values(by='date', inplace=True)
    
    return df
