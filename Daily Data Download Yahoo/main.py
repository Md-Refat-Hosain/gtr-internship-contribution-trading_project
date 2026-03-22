from fastapi import FastAPI
from fastapi.responses import JSONResponse
from Services.yfinance import clsDataDownload
import pandas as pd
import uvicorn
from models.yahooParameter import Query


app = FastAPI()


@app.get("/")
async def root():
    try:
        return {"message": "Welcome to Python Data API Download."}
    except Exception as e:
        return {"Message": str(e)}


@app.post("/api/historydata")
async def create_item(parameter: Query):
    try:
        if parameter.interval.upper() not in [
            "1M",
            "2M",
            "5M",
            "15M",
            "30M",
            "60M",
            "90M",
            "1H",
            "1D",
            "5D",
            "1WK",
            "1MO",
            "3MO",
        ]:
            return {
                "Code": "200",
                "Message": "Interval should be in [1m,2m,5m,15m,30m,60m,90m,1h,1d,5d,1wk,1mo,3mo] this format.",
            }
        if parameter.source.upper() == "YAHOO":
            # print("Symbol: ",parameter.symbol)
            obj = clsDataDownload.clsDailyData(
                parameter.symbol,
                parameter.interval,
                parameter.startDate,
                parameter.endDate,
            )
            df = obj.main()
            print("Length: ", len(df))
            json_data = df.to_dict(orient="records")

            # Return JSONResponse with the DataFrame as JSON
            return JSONResponse(content=json_data)

        return {
            "Message": "Invalid source",
        }
    except Exception as e:
        return {"Message": str(e)}


@app.post("/api/marketcalendar")
async def create_item(year: str):
    try:
        print(year)
        if year is None:
            return {"Code": "200", "Message": "Year is required."}

        # validate the year is valid or not
        if len(year) != 4 or not year.isdigit():
            return {"Code": "200", "Message": "Year should be in YYYY format."}
        # validate the year is valid or not

    except Exception as e:
        return {"Message": str(e)}


if __name__ == "__main__":
    uvicorn.run("main:app", port=5000, reload=True)
