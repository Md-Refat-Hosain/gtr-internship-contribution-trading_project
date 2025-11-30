"""Utility functions for formatting responses."""
import pandas as pd
import io
from typing import List, Dict, Any
from fastapi.responses import Response

def format_search_results(series_data: Dict[str, Any]) -> List[Dict[str, str]]:
    """Format the FRED search results into a standard structure."""
    series = series_data.get("seriess", [])
    results = []
    
    for s in series:
        results.append({
            "id": s['id'],
            "title": s['title'],
            "units": s.get('units', 'N/A'),
            "frequency": s.get('frequency', 'N/A'),
            "seasonal_adjustment": s.get('seasonal_adjustment_short', 'N/A')
        })
    
    return results

def create_csv_response(dataframes: List[pd.DataFrame]) -> Response:
    """Create a CSV response from multiple dataframes."""
    if not dataframes:
        return Response(content="No data", media_type="text/plain")
    
    combined_df = pd.concat(dataframes)
    csv_data = combined_df.to_csv(index=False)
    
    output = io.StringIO()
    output.write(csv_data)
    output.seek(0)
    
    return Response(content=output.getvalue(), media_type="text/csv")

def save_combined_csv(dataframes: List[pd.DataFrame], filename: str = "combined.csv") -> pd.DataFrame:
    """Save combined dataframes to a CSV file."""
    if not dataframes:
        return pd.DataFrame()
    
    try:
        combined_df = pd.concat(dataframes)
        combined_df.to_csv(filename, index=False)
        print(f"CSV file '{filename}' written successfully")
        return combined_df
    except Exception as e:
        print(f"Error saving CSV: {e}")
        return pd.DataFrame()
