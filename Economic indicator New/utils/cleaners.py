import pandas as pd
from typing import Optional
from database import transactionsBT as db

def normalize_date(date_str) -> str:
    """Normalize dates of formats: YYYY, YYYY-MM, YYYY-MM-DD."""
    if pd.isna(date_str):
        return None

    # Convert numbers to string (e.g., 1960 → "1960")
    date_str = str(date_str).strip()

    parts = date_str.split('-')

    if len(parts) == 1:                 # YYYY
        return f"{parts[0]}-01-01"

    elif len(parts) == 2:               # YYYY-MM
        return f"{parts[0]}-{parts[1]}-01"

    return date_str                     # Already YYYY-MM-DD

def load_and_clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """Load CSV, clean columns, sanitize dates, and filter by date range."""
    try:
        if df.empty:
            return pd.DataFrame()
            
        # Remove unnecessary columns if they exist
        drop_cols = ['realtime_start', 'realtime_end']
        existing_cols = [col for col in drop_cols if col in df.columns]
        if existing_cols:
            df.drop(columns=existing_cols, inplace=True)

        # Keep rows with numeric 'value' if value column exists
        if 'value' in df.columns:
            df = df[pd.to_numeric(df['value'], errors='coerce').notna()]
        
        # Normalize date formats
        if 'date' in df.columns:
            df['date'] = pd.to_datetime(df['date'].astype('object'), errors='coerce')
            
        return df
    except Exception as e:
        print(f"Error cleaning data: {e}")
        return pd.DataFrame()
