"""Database service for the FRED Economic Indicators API."""
import pandas as pd
from typing import Optional, Dict, Tuple, Any
from database import transactionsBT as db
from config.settings import DATABASE_NAME

def get_economic_indicators() -> Optional[pd.DataFrame]:
    """Get the list of available economic indicators from the database."""
    print("Fetching data from database...")
    sql_query = """Select A.IndicatorName,Max(B.dtdate) lastDate,A.Provider,A.SeriesId
                    from tblEconomicIndicators A
                    left join tblEconomicData B On A.IndicatorName=B.indicator
                    Group by A.IndicatorName,A.Provider,A.SeriesId"""
    data = db.fncGetDataAsPanda(sql_query, DATABASE_NAME)
    
    if data is not None and not data.empty:
        return data
    return None

def get_indicator_series_dict() -> Tuple[Dict[str, str], pd.DataFrame]:
    """
    Returns:
        Tuple containing:
        - dict: Mapping of IndicatorName -> SeriesId
        - DataFrame: Filtered list for provider 'FRED'
    """
    
    data = get_economic_indicators()
    if data is None:
        return {}, pd.DataFrame()  # Return empty dict + empty DataFrame

    api_list = data[data['Provider'] == 'FRED']

    # Convert filtered rows to a list of dicts
    records = api_list.to_dict(orient='records')

    # Build mapping of IndicatorName -> SeriesId
    mapping = {row['IndicatorName']: row['SeriesId'] for row in records}

    return mapping, data

def get_scrape_indicators() -> Optional[pd.DataFrame]:
    """Get indicators that need to be scraped."""
    data = get_economic_indicators()
    if data is None:
        return None
    
    return data[data['Provider'] == 'Scrape']

def insert_data(df: pd.DataFrame):
    """Convert DataFrame to tuples and insert into database."""
    if df.empty:
        return

    data_tuples = [tuple(row) for row in df.to_numpy()]

    sql = """
        INSERT INTO tblEconomicData (dtDate, value, indicator)
        VALUES (%s, %s, %s)
    """
    try:
        db.fncSaveDataMany(sql, data_tuples, dbName=DATABASE_NAME)
        print(f"Inserted {len(data_tuples)} records into the database.")
    except Exception as e:
        print(f"Error inserting data into database: {e}")