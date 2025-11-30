from fastapi import APIRouter, HTTPException, Query
from typing import Optional
import pandas as pd
from database import transactionsBT as db
import requests
from config.settings import DATABASE_NAME

router = APIRouter(tags=["Market Overview"])
INDEX_NAMES = {
    "^RUT": "Russell 2000",
    "^GSPC": "S&P 500",
    "^DJI": "Dow Jones",
    "^IXIC": "Nasdaq",
    "^VIX": "VIX"
}

# @router.get("/get_all_indicators_data")
# async def fetch_all_indicators_data():
#     try:
#         sql_query= """WITH RankedHistory AS (
#                         SELECT
#                             indicator,
#                             value,
#                             dtDate,
#                             ROW_NUMBER() OVER(PARTITION BY indicator ORDER BY dtDate DESC) AS rn
#                         FROM tblEconomicData
#                     )
#                     SELECT
#                         curr.indicator,
#                         curr.value AS last_value,
#                         --prev.value AS prev_value,
#                         round(curr.value - prev.value, 2) AS [change],
#                         CASE 
#                             WHEN prev.value = 0 THEN NULL
#                             ELSE round(((curr.value - prev.value) / prev.value) * 100, 2)
#                         END AS pct_change
#                     -- curr.dtDate AS last_date,
#                         --prev.dtDate AS prev_date
#                     FROM RankedHistory curr
#                     LEFT JOIN RankedHistory prev
#                         ON curr.indicator = prev.indicator
#                     AND prev.rn = 2
#                     WHERE curr.rn = 1;
#                     """
#         data = db.fncGetDataAsPanda(sql_query, DATABASE_NAME)
#         if data is None or data.empty:
#             raise HTTPException(status_code=404, detail="No economic data found.")
#         return {"data": data.to_dict(orient="records")}
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=f"Error fetching indicators: {str(e)}")

@router.get("/get_all_indicators_data")
async def fetch_all_indicators_data(
    filter_type: str = Query("Monthly", description="Monthly, Quarterly, YTD, or Custom"),
    start_date: Optional[str] = None,
    end_date: Optional[str] = None
):
    try:
        # 1. Fetch Raw Historical Data (Get last 2 years to be safe for calculations)
        # We need raw history, not just the last row, to calculate trends
        sql_query = """
            SELECT indicator, value, dtDate
            FROM tblEconomicData
            WHERE dtDate >= DATEADD(year, -2, GETDATE())
            ORDER BY dtDate ASC
        """
        
        # Load into Pandas
        df = db.fncGetDataAsPanda(sql_query, DATABASE_NAME)
        
        if df is None or df.empty:
            raise HTTPException(status_code=404, detail="No economic data found.")

        # Ensure date column is datetime
        df['dtDate'] = pd.to_datetime(df['dtDate'])
        
        result_list = []
        
        # 2. Process each indicator individually
        for indicator, group in df.groupby('indicator'):
            group = group.sort_values('dtDate')
            
            if group.empty:
                continue

            # --- A. Detect Native Frequency ---
            # Measure average days between data points
            days_diff = group['dtDate'].diff().mean().days
            
            native_freq = 'Daily'
            if days_diff > 80:
                native_freq = 'Quarterly'
            elif days_diff > 25:
                native_freq = 'Monthly'
                
            # --- B. Drop Logic based on Prompt Requirements ---
            # "If quarterly available data we cannot convert that into monthly... drop that"
            if filter_type == 'Monthly' and native_freq == 'Quarterly':
                continue # Skip this indicator
            
            # --- C. Determine Comparison Dates ---
            latest_row = group.iloc[-1]
            latest_val = latest_row['value']
            latest_date = latest_row['dtDate']
            # print(f"Processing {indicator}: Latest Date = {latest_date}, Latest Value = {latest_val}, Native Freq = {native_freq}")
            
            prev_val = None
            
            # Logic to find the "Previous" value to compare against
            try:
                if filter_type == 'Custom' and start_date and end_date:
                    # For custom, we compare End Date Value vs Start Date Value
                    # Filter group for the custom range
                    mask = (group['dtDate'] >= pd.to_datetime(start_date)) & (group['dtDate'] <= pd.to_datetime(end_date))
                    custom_group = group.loc[mask]
                    
                    if not custom_group.empty:
                        latest_val = custom_group.iloc[-1]['value'] # Value at End Date
                        prev_val = custom_group.iloc[0]['value']    # Value at Start Date
                    else:
                        continue # No data in range
                        
                elif filter_type == 'Monthly':
                    # Compare vs 1 month ago
                    target_date = latest_date - pd.DateOffset(months=1)
                    # Find nearest date using searchsorted or get_loc (using simple nearest logic here)
                    prev_row = group.iloc[(group['dtDate'] - target_date).abs().argsort()[:1]]
                    prev_val = prev_row['value'].values[0]

                elif filter_type == 'Quarterly':
                    # Compare vs 3 months ago
                    target_date = latest_date - pd.DateOffset(months=3)
                    prev_row = group.iloc[(group['dtDate'] - target_date).abs().argsort()[:1]]
                    # print(f"Processing {indicator}: Target Date = {target_date}, Previous Date = {prev_row['dtDate'].values[0]}, Previous Value = {prev_row['value'].values[0]}")
                    prev_val = prev_row['value'].values[0]

                elif filter_type == 'YTD':
                    # Compare vs Jan 1st of current year
                    current_year = latest_date.year
                    target_date = pd.Timestamp(f'{current_year}-01-01')
                    
                    # If target date is in future relative to data (shouldn't happen for YTD), handle it
                    prev_row = group.iloc[(group['dtDate'] - target_date).abs().argsort()[:1]]
                    prev_val = prev_row['value'].values[0]
            
            except Exception:
                # If calculation fails (e.g. not enough history), set prev to None
                prev_val = None

            # --- D. Calculate Changes ---
            change = 0
            pct_change = 0
            
            if prev_val is not None:
                change = round(latest_val - prev_val, 2)
                if prev_val != 0:
                    pct_change = round((change / prev_val) * 100, 2)
            
            # --- E. Add to Result ---
            result_list.append({
                "indicator": indicator,
                "last_value": round(latest_val, 2),
                "change": change,
                "pct_change": pct_change,
                "frequency": native_freq # Optional: Helpful for debugging
            })

        return {"data": result_list}

    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Error fetching indicators: {str(e)}")

@router.get("/get_index_value")
async def get_index_value():
    try:
        sql_query= """
                        WITH RankedHistory AS (
                    SELECT
                        SymName,dtDate,[Close],
                        ROW_NUMBER() OVER(PARTITION BY symname ORDER BY dtDate DESC) AS "Row Number"
                    FROM
                        tblHistoryData
                    WHERE
                        SymName IN ('^RUT', '^IXIC', '^GSPC', '^DJI', '^VIX')
                )
                SELECT
                    SymName, dtDate AS [date], [Close]
                FROM
                    RankedHistory
                WHERE
                    "Row Number" <= 300"""
        data = db.fncGetDataAsPanda(sql_query, DATABASE_NAME)
        data["date"] = pd.to_datetime(data["date"], errors="coerce")
        data = data.dropna(subset=["date"])
        # print(data.head())
        #group by SymName
        df_grouped = data.groupby("SymName")
        index_change=[]
        # calculate change and change percent for each group
        for name, group in df_grouped:
            group = group.sort_values(by="date")
            group["change"] = group["Close"].diff().round(2)
            group["change_percent"] = (group["Close"].pct_change() * 100).round(2)
            # get the last row only with date, SymName, close, change, change_percent
            last_row = group.iloc[-1][["date", "SymName", "Close", "change", "change_percent"]]
            index_change.append(last_row)
        df = pd.DataFrame(index_change)
        df['DisplayName'] = df['SymName'].map(INDEX_NAMES)
        if df is None or df.empty:
            raise HTTPException(status_code=404, detail="No index data found.")
        return {"data": df.to_dict(orient="records")}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching index value: {str(e)}")
    
# in this api top and type is required
@router.get("/topgainers_losers")
async def get_top_gainers_losers(
    top: int = Query(..., description="Number of top gainers/losers to fetch"),
    type: str = Query(..., description="Type of data to fetch: 'gainers' or 'losers'")
):
    try:
        if type not in ['gainer', 'loser']:
            raise HTTPException(status_code=400, detail="Type must be either 'gainer' or 'loser'.")

        sql_query=f"""EXEC prcGetTopGainersLooser {top},'{type.upper()}'"""

        data = db.fncGetDataAsPanda(sql_query, DATABASE_NAME)
        if data is None or data.empty:
            raise HTTPException(status_code=404, detail="No data found for the specified criteria.")
        
        return {"data": data.to_dict(orient="records")}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching top {type}: {str(e)}")
    
@router.get("/commodity_prices")
async def get_commodity_prices():
    try:
        import yfinance as yf
        import pandas as pd
        from datetime import datetime

        # -----------------------------------------------------
        # 1. Commodity tickers and names
        # -----------------------------------------------------
        tickers = {
            'GC=F': 'Gold',
            'CL=F': 'Crude Oil',
            'SI=F': 'Silver',
            'HG=F': 'Copper',
            'NG=F': 'Natural Gas'
        }

        symbols = list(tickers.keys())

        # -----------------------------------------------------
        # 2. Download multi-symbol historical data
        # -----------------------------------------------------
        start_date = '2020-01-01'
        end_date = datetime.now().strftime('%Y-%m-%d')

        data = yf.download(symbols, start=start_date, end=end_date)

        # -----------------------------------------------------
        # 3. Extract latest and previous close values
        # -----------------------------------------------------
        final_rows = []

        for sym in symbols:
            # print(f"Processing {sym}...")
            # Extract close price series
            close_series = data['Close'][sym].dropna()
            #for i don't know what i am doing right now. I am so confused about my life. Help me please.
            # can you help me find my way back home?
            if len(close_series) < 2:
                continue   # Skip if insufficient data
            
            last_close = close_series.iloc[-1]      # Most recent close
            prev_close = close_series.iloc[-2]      # Previous close
            # print(last_close, prev_close)
            
            change = last_close - prev_close
            pct_change = (change / prev_close) * 100 if prev_close != 0 else None

            final_rows.append({
                'Symbol': sym,
                'SymName': tickers[sym],
                'Close': round(last_close, 2),
                'chng': round(change, 2),
                'pct_change': round(pct_change, 2),
                'Date': close_series.index[-1].strftime('%Y-%m-%d')
            })

        # -----------------------------------------------------
        # 4. Create final DataFrame
        # -----------------------------------------------------
        df_final = pd.DataFrame(final_rows)

        # Sort by percent change descending
        df_final = df_final.sort_values(by='pct_change', ascending=False)

        return {"data": df_final.to_dict(orient="records")}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching commodity prices: {str(e)}")
    
@router.get("/get_sector_performance")
async def get_sector_performance():
    try:
        sql_query=f"""
                    select top 1 dtDate from dbTrade.dbo.marketCalendar where dtDate<getDate() and marketStatus!='close' order by dtDate desc
                    """
        data = db.fncGetDataAsPanda(sql_query, DATABASE_NAME)
        last_date=data.iloc[0]['dtDate']
        url=f"https://financialmodelingprep.com/stable/sector-performance-snapshot?date={last_date.strftime('%Y-%m-%d')}&apikey=2b2bbacbc149bcba58903f591ae3d3c8"
        print(url)
        response = requests.get(url)
        data=response.json()
        # print(data)
        data = pd.DataFrame(data)
        data['averageChange']=data['averageChange'].round(2)
        if data is None or data.empty:
            raise HTTPException(status_code=404, detail="No sector performance data found.")
        return {"data": data.to_dict(orient="records")}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching sector performance: {str(e)}")
