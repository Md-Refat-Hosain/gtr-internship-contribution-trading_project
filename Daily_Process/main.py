import uvicorn
import yfinance as yf
from fastapi import FastAPI,UploadFile,File,HTTPException, Query
from database import transactionsBT as db
from pydantic import BaseModel, validator
from dateutil import parser
from datetime import datetime,timedelta,date
from timeframeConvert import dialyToWeekly
from timeframeConvert import dailyTechnical
from timeframeConvert import dailyTATillNow
from timeframeConvert import weeklyTAOfIndex
from timeframeConvert import csvInsertion
from timeframeConvert import splitdataTA
from typing import Optional
from fastapi.responses import JSONResponse
import pandas as pd
import requests
from io import StringIO

app=FastAPI(
    title="PY Daily Process",
    )
class Parameter(BaseModel): 
    date: str | None = None
class TARequest(BaseModel):
    fromDate: Optional[date]= None
    toDate: Optional[date]= None
    symbol: str
class ScreenerRequest(BaseModel):
    fromDate: Optional[date]= None
    toDate: Optional[date]= None
    country: Optional[str]= 'USA'
    symbol: Optional[str]= None
     
    
    
@app.get("/")
async def root():
    return {
        "Message":" Welcome to ANGKO python daily process."
    }
@app.get("/download-data-fmp/")
async def download_data_fmp(symbol: str = Query(..., description="Stock symbol (e.g., AAPL)"),
                            start_date: Optional[str] = Query(None, description="Start date in YYYY-MM-DD format"),
                            end_date: Optional[str] = Query(None, description="End date in YYYY-MM-DD format")):
    try:
        url="https://financialmodelingprep.com/api/v3/historical-price-full/{}?apikey=2b2bbacbc149bcba58903f591ae3d3c8"
        response = requests.get(url.format(symbol))
        if response.status_code == 200:
            data=response.json()
            if data['historical'] == []:
                return JSONResponse(content={"status": "error", "message": "No data found for the given symbol"})
            df=pd.DataFrame(data['historical'])
            df.drop(['adjClose','unadjustedVolume','change','changePercent','vwap','label','changeOverTime'],axis=1,inplace=True)
            df.rename(columns={'date':'Date','open':'Open','high':'High','low':'Low','close':'Adj Close','volume':'Volume'},inplace=True)
            df['Close']=0
            if start_date and end_date:
                df = df[(df['Date'] >= start_date) & (df['Date'] <= end_date)]
            elif start_date:
                df = df[df['Date'] >= start_date]
            elif end_date:
                df = df[df['Date'] <= end_date]
            df.to_csv('{}.csv'.format(symbol),index=False)
            return JSONResponse(content={"status": "success"})
    except Exception as e:
        return JSONResponse(
            status_code=400,
            content={"status": "error", "message": str(e)}
        )


@app.get("/download-data-yfinance/")
async def download_data_yfinance(symbol: str = Query(..., description="Stock symbol (e.g., AAPL)"),
                                start_date: Optional[str] = Query(None, description="Start date in YYYY-MM-DD format"),
                                end_date: Optional[str] = Query(None, description="End date in YYYY-MM-DD format")):
    try:
        df=yf.download(symbol)
        if df.empty:
            print('No data found for:',symbol)
            return JSONResponse(content={"status": "error", "message": "No data found for the given symbol"})
        df= df.xs(symbol,axis=1,level='Ticker')
        df.reset_index(inplace=True)
        df.rename(columns={'Close':'Adj Close'},inplace=True)
        df['Open']=round(df['Open'],2)
        df['High']=round(df['High'],2)
        df['Low']=round(df['Low'],2)
        df['Adj Close']=round(df['Adj Close'],2)
        df['Close']=0
        if start_date and end_date:
            df = df[(df['Date'] >= start_date) & (df['Date'] <= end_date)]
        elif start_date:
            df = df[df['Date'] >= start_date]
        elif end_date:
            df = df[df['Date'] <= end_date]
        print(df.head())
        df.to_csv('{}.csv'.format(symbol),index=False)
        return JSONResponse(content={"status": "success"})
    
    except Exception as e:
        return JSONResponse(
            status_code=400,
            content={"status": "error", "message": str(e)}
        )


@app.post("/upload-csv/")
async def upload_csv(file: UploadFile = File(...)):
    try:
        content=await file.read()
        
        if file.filename.split('.')[-1]!='csv':
            return {"error": "Only CSV files are allowed"}
        if content:
            print("File uploaded successfully")
            obj=csvInsertion.csvInsertion(file,content)
            obj.main()
        # Convert the DataFrame to a dictionary for easy JSON serialization
        # data = df.to_dict(orient='records')
        
        return {"filename": file.filename}
    except Exception as e:
        return {"error": str(e)}

@app.post("/splitdatata")
async def update_split_data_ta():
    try:
        print("Run the update split ta process.")
        splitdataTA.SplitDataTA().main()
        return {
                "isSuccess":True,
                "Split Data": "Updated"
            }
    except Exception as e:
        # Return the error response
        return {
            "isSuccess":False,
            "error": str(e)
        }


@app.post("/api/weeklydata")
async def weekly_data(parameter:Parameter):
    try:
        date=parameter.date
        print("Convert daily data into weekly data")
        if date is None:
            date=(datetime.now()).strftime('%Y-%m-%d')
        # check the date format in YYYY-MM-DD
        if len(date)!=10 or date[4]!='-' or date[7]!='-' :
            raise Exception("Date format should be YYYY-MM-DD")
        status=await check_market(date)
        if status.lower()!="close":
            # Get the order summary
            data_conversion=dialyToWeekly.DailyToWeekly(date)
            data_conversion.main()

            # Return the order summary
            return {
                "isSuccess":True,
                "Timeframe Conversion": "Completed"
            }
        else:
            return {
                "isSuccess":False,
                "error": "Market is closed"
            }
    except Exception as e:
        # Return the error response
        return {
            "isSuccess":False,
            "error": str(e)
        }

@app.post("/api/tadaily")
async def ta_daily(parameter:Parameter):
    try:
        date=parameter.date
        # check the date format in YYYY-MM-DD
        if date is None:
            date=(datetime.now()).strftime('%Y-%m-%d')
            
        if len(date)!=10 or date[4]!='-' or date[7]!='-' :
            raise Exception("Date format should be YYYY-MM-DD")
        
        # Daily technical analysis
        print("Daily technical analysis")
        status=await check_market(date)
        if status.lower()!="close":
            data_conversion=dailyTechnical.DailyTechnical(date)
            data_conversion.main()

            # Return the order summary
            return {
                "isSuccess":True,
                "Timeframe Conversion": "Completed"
            }
        else:
            return {
                "isSuccess":False,
                "error": "Market is closed"
            }
    except Exception as e:
        # Return the error response
        return {
            "isSuccess":False,
            "error": str(e)
        }

@app.post("/api/taindexweekly")
async def ta_index_weekly(parameter:Parameter):
    try:
        date=parameter.date
        print("Index weekly technical analysis")
        #check the date in YYYY-MM-DD format
        if date is None:
            date=(datetime.now()).strftime('%Y-%m-%d')
            
        if len(date)!=10 or date[4]!='-' or date[7]!='-' :
            raise Exception("Date format should be YYYY-MM-DD")
        
        status=await check_market(date)
        if status.lower()!="close":
            # Index weekly technical analysis
            weekly_index_ta=weeklyTAOfIndex.WeeklyIndexTA(date)
            weekly_index_ta.main()
            return {
                "isSuccess":True,
                "Index Weekly TA": "Completed"
            }
        else:
            return {
                "isSuccess":False,
                "error": "Market is closed"
            }
    except Exception as e:
        # Return the error response
        return {
            "isSuccess":False,
            "error": str(e)
        }  

@app.post("/api/screenerprocess")
async def screener_process(request: ScreenerRequest):
    try:
        fromDate = request.fromDate
        toDate = request.toDate
        country = request.country
        symbol = request.symbol
        if not fromDate or not toDate:
            date_query = """SELECT top 1 dtDate as previous_date FROM marketCalendar
                        where dtDate < GETDATE()-1
                        order by dtDate desc"""
            date = db.fncGetDataAsPanda(date_query)
            previous_date = date['previous_date'][0]
            fromDate = fromDate or previous_date
            toDate = toDate or previous_date

        if symbol:
            query = f"Exec prcExecuteScreenerProcess '{fromDate}','{toDate}','{country}','{symbol}'"
        else:
            query = f"Exec prcExecuteScreenerProcess '{fromDate}','{toDate}','{country}'"
        
        print(query)
        db.fncUpdateData(query,dbName='P3Data')
        
        return {"status": "success", "message": "Screener process completed"}
    except Exception as e:
        return {"status": "error", "message": str(e)}


@app.post("/api/tahistorical")
async def ta_historical():
    try:
        # Daily technical analysis till now
        data_conversion=dailyTATillNow.AllSymbolsTATillNow()
        data_conversion.main()

        # Return the order summary
        return {
            "isSuccess":True,
            "Timeframe Conversion": "Completed"
        }
    except Exception as e:
        # Return the error response
        return {
            "isSuccess":False,
            "error": str(e)
        }

@app.post("/api/ta_historical_by_symbol&Date")
async def ta_historical_by_symbol_date(request: TARequest):
    try:
        if request.fromDate is None or request.toDate is None:
            raise HTTPException(status_code=400, detail="fromDate and toDate must be provided")

        data_conversion = dailyTATillNow.SymbolTATillDateRange()
        data_conversion.process(request.symbol, request.fromDate, request.toDate)

        # Return success
        return {
            "isSuccess": True,
            "symbol": request.symbol,
            "dateRange": f"{request.fromDate} to {request.toDate}",
            "message": "Processing completed"
        }
    except Exception as e:
        return {
            "isSuccess": False,
            "error": str(e)
        }



        
async def check_market(date):
    try:
        sql_query="""select marketstatus from marketcalendar where dtDate='{}'""".format(date)
        # print(sqlQuery)
        result=db.fncGetDataAsDictionary(sql_query,dbName='dbTrade')[0]
        return result['marketstatus']
    except Exception as e:
        print("Error in Check Market.",e)
        
        
if __name__=='__main__':
    uvicorn.run("main:app",port=5000,reload=True)