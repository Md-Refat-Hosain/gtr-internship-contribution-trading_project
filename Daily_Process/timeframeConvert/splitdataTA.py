from database import transactionsBT as db
from common import ta_lib as ta
import pandas as pd

class SplitDataTA:
    def __init__(self) -> None:
        self.SYMBOLS=None
    
    
    def main(self) -> None:
        try:
            # Get all symbols
            # sqlQuery="select symname from tblSymbol"
            sqlQuery="""select dtDate,SymName
                        from tblSplitProcess where IsDataDone=1 and IsTaDone!=1
                        order by dtDate;"""
            symbols=db.fncGetDataAsPanda(sqlQuery,dbName='P3Data')
            for index,row in symbols.iterrows():
                print(row)
                self.delete_existing_ta(row['SymName'])
                self.getData(row['SymName'])
                self.update_split(row['SymName'],row['dtDate'])
                

        except Exception as e:
            print("Error in main: ",str(e))
            raise(e)
            
    def getData(self, symbol):
        try:
            print("Processing for: ",symbol)
            sqlQuery=f"select dtDate as [date],symname,[open],[high],[low],[close] \
                        from tblHistoryData where symname='{symbol}' "
            df=db.fncGetDataAsPanda(sqlQuery,dbName='P3Data')
            if len(df)<26:
                print(f"Less than 26 rows for {symbol}")
                return
            df=ta.get_rsi_with_ema(df,period=14)
            df=ta.get_macd(df)
            df=ta.get_bb(df)
            df=ta.get_atr(df)
            df.drop(['open','high','low','close'],axis=1,inplace=True)
            df=df[df['date']>'2016-01-01']
            df.dropna(inplace=True)
            if len(df)>0:
                self.insertIntoDB(symbol,df)
            return
            # print(df.head())
        except Exception as e:
            print("Error in getData: ",e)
            raise(e)
    def update_split(self,symname,dtDate):
        try:
            sql_query=f"Update tblSplitProcess Set isTADone=1 where symname='{symname}' and dtDate='{dtDate}'"
            # print(sql_query)
            db.fncUpdateData(sql_query,dbName="P3Data")
            print("Update the all process for ",symname)
        except Exception as e:
            print("Error in update ",str(e))
            raise(e)

    def insertIntoDB(self,symbol,df):
        try:
            sqlHead="""INSERT INTO tblSymbols_TA (dtDate,SymName,RSI,MACD,Signal,Histogram,BB_Middle,BB_Up,BB_Down,ATR)
                        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)"""
            print("Length: ",len(df))
            
            db.fncSaveDataMany(sqlHead,list(zip(*map(df.get, df))),dbName='P3Data')
            print(f"Inserted for {symbol}")
            
        except Exception as e:
            print("Error in Insetion: ",e)
            raise(e)

    def delete_existing_ta(self,symname):
        try:
            print(f"Delete Data for {symname}")
            sql_query="""Delete from tblSymbols_TA where SymName='{}'""".format(symname)

            db.fncUpdateData(sql_query,dbName="P3Data")
            print(f"Delete successfull {symname}")
            
        except Exception as e:
            print("Error in Delete existing data ",str(e))
            raise(e) 
