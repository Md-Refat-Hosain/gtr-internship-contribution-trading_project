"""Routes for indicators endpoints."""
from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import Response
from typing import Optional, List
from datetime import datetime, timedelta
import pandas as pd
from database import transactionsBT as db
from config.settings import DEFAULT_SERIES_IDS, DEFAULT_LOOKBACK_DAYS, DEFAULT_LONG_LOOKBACK_DAYS
from services import fred_service, database_service, scrape_service
from utils.cleaners import load_and_clean_data

router = APIRouter(tags=["Economic Indicators"])

@router.get("/")
async def read_root():
    """Get all available indicators."""
    series_dict,api_with_last_dates = database_service.get_indicator_series_dict()
    
    if not series_dict:
        # Fall back to default series IDs if database is empty
        series_dict = DEFAULT_SERIES_IDS
        if not series_dict:
            raise HTTPException(
                status_code=404, 
                detail="No economic indicators found in the database or defaults."
            )
    
    return {
        "message": "Welcome to the FRED Economic Indicators API",
        "available_indicators": list(series_dict.keys())
    }

@router.get("/indicators/{indicator_name}")
async def get_indicator(
    indicator_name: str,
    start_date: Optional[str] = Query(None, description="Start date in YYYY-MM-DD format"),
    end_date: Optional[str] = Query(None, description="End date in YYYY-MM-DD format"),
    format: str = Query("json", description="Output format: json or csv")
):
    """Get data for a single economic indicator."""
    series_dict,api_with_last_dates = database_service.get_indicator_series_dict()
    
    # Fall back to default series IDs if not in database
    if not indicator_name in series_dict:
        if indicator_name in DEFAULT_SERIES_IDS:
            series_dict = DEFAULT_SERIES_IDS
        else:
            raise HTTPException(
                status_code=404,
                detail=f"Indicator {indicator_name} not found. Available indicators: {list(series_dict.keys())}"
            )
    
    series_id = series_dict[indicator_name]
    
    try:
        data = fred_service.get_indicator_data(series_id, start_date, end_date)
        observations = data.get("observations", [])
        
        #convert this obervations to dataframe
        df = fred_service.process_observations_to_dataframe(observations)
        df= load_and_clean_data(df)
        df['indicator']=indicator_name
    
        # print(df.head())
        database_service.insert_data(df)
        print("Data inserted successfully.")
        return {
            "indicator": indicator_name,"data": df.to_dict(orient="records")}
        
        
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching indicator: {str(e)}")

@router.get("/indicators")
async def get_multiple_indicators(
    start_date: Optional[str] = Query(None, description="Start date in YYYY-MM-DD format"),
    end_date: Optional[str] = Query(None, description="End date in YYYY-MM-DD format"),
    format: str = Query("json", description="Output format: json or csv")
):
    try:
        """Get data for all available indicators."""
        series_dict,api_with_last_dates = database_service.get_indicator_series_dict()
        
        if not series_dict:
            # Fall back to default series IDs if database is empty
            series_dict = DEFAULT_SERIES_IDS
            if not series_dict:
                raise HTTPException(
                    status_code=404,
                    detail="No economic indicators found in the database or defaults."
                )
        
        # Set default dates if not provided
        if not end_date:
            end_date = datetime.now().strftime("%Y-%m-%d")
        
        if not start_date:
            # Default to long historical data if not specified
            start_date = (datetime.now() - timedelta(days=DEFAULT_LONG_LOOKBACK_DAYS)).strftime("%Y-%m-%d")
        
        results = {}
        all_data = []
        # Fetch FRED data
        for indicator, series_id in series_dict.items():
            indicator_last_date=api_with_last_dates[api_with_last_dates['IndicatorName']==indicator]['lastDate'].values
            # print("indicator_last_date",indicator_last_date,"Type:",type(indicator_last_date),"Indicator:",indicator)
            if len(indicator_last_date) != 0 and not pd.isna(indicator_last_date[0]):
                start_date = pd.to_datetime(indicator_last_date[0]).strftime("%Y-%m-%d")
            try:
                data = fred_service.get_indicator_data(series_id, start_date, end_date)
                observations = data.get("observations", [])
                results[indicator] = {
                    "series_id": series_id,
                    "data": observations
                }
                
                df = fred_service.process_observations_to_dataframe(observations)
                clean_df= load_and_clean_data(df)
                clean_df=clean_df[clean_df['date']>start_date]
                clean_df["indicator"] = indicator
                if not clean_df.empty:
                    all_data.append(clean_df)
                    
            except Exception as e:
                results[indicator] = {"error": str(e)}
        # get the last date of misery index and fertility rate from database
        last_fertility_date=pd.to_datetime(api_with_last_dates[api_with_last_dates['IndicatorName']=='Fertility Rate']['lastDate'].values[0]).strftime("%Y-%m-%d")
        last_misery_date=pd.to_datetime(api_with_last_dates[api_with_last_dates['IndicatorName']=='Misery Index']['lastDate'].values[0]).strftime("%Y-%m-%d")
        scraped_data = scrape_service.get_all_scraped_data(last_fertility_date,last_misery_date)
        all_data.extend(scraped_data)
        database_service.insert_data(pd.concat(all_data))
        return {"message":"Data inserted successfully."}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching indicators: {str(e)}")
    