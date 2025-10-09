import uvicorn
from fastapi import FastAPI,UploadFile,File
from database import transactionsBT as db
from pydantic import BaseModel, validator
from dateutil import parser
from datetime import datetime,timedelta
from timeframeConvert import dialyToWeekly
from timeframeConvert import dailyTechnical
from timeframeConvert import dailyTATillNow
from timeframeConvert import weeklyTAOfIndex
from timeframeConvert import csvInsertion
import pandas as pd
from io import StringIO

app=FastAPI(
    title="PY Daily Process",
    )
class Query(BaseModel): 
    date: str | None = None
    
    
@app.get("/")
async def root():
    return {
        "Message":" Welcome to ANGKO python daily process."
    }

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



@app.post("/api/weeklydata")
async def weekly_data(parameter:Query):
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
async def ta_daily(parameter:Query):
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
        
@app.post("/api/taindexweekly")
async def ta_index_weekly(parameter:Query):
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