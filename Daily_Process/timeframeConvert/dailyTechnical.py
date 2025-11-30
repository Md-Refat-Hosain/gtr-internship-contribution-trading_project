from database import transactionsBT as db
from common import ta_lib as ta
import pandas as pd

class DailyTechnical:
    def __init__(self,date) -> None:
        self.TECHNICALDF=pd.DataFrame()
        self.DF=None
        self.DATE=date
        
    def main(self):
        try:
            sqlQuery="""select B.* from  dbtrade.dbo.tblSymbol A
                        Cross APPLY(
                            select top 150 dtDate as [date],symname,[open],[high],[low],[close]
                            from p3data.dbo.tblHistoryData as BB
                            where A.SymName=BB.SymName and A.IsActivelyTrading=1
                            order by dtDate desc
                            ) as B 
                            order by B.SymName """
            df=db.fncGetDataAsPanda(sqlQuery,dbName='P3Data')
            groupDF=df.groupby('symname')
            for symbol,symbolData in groupDF:
                print(symbol)
                # print("symbol data")
                # print(symbolData)
                # return
                if len(symbolData)<26:
                    print("Less than 26 days data for daily TA",symbol)
                    continue
                symbolData=symbolData.sort_values(by='date',ascending=True)
                symbolData=ta.get_rsi_with_ema(symbolData,period=14)
                symbolData=ta.get_macd(symbolData)
                symbolData=ta.get_bb(symbolData)
                symbolData=ta.get_atr(symbolData)
                symbolData.drop(['open','high','low','close'],axis=1,inplace=True)
                symbolData=symbolData[symbolData['date']>=self.DATE]
                if len(symbolData)==0:
                    print("No data for daily TA",symbol)
                    continue
                self.TECHNICALDF=pd.concat([self.TECHNICALDF, symbolData], axis=0,ignore_index=True)
            self.TECHNICALDF.dropna(inplace=True)
            self.insertIntoDB()
            self.TECHNICALDF=pd.DataFrame()
                
        except Exception as e:
            print("Error in main: ",e)
            raise(e)
    def insertIntoDB(self):
        try:
            # self.TECHNICALDF=self.TECHNICALDF[self.TECHNICALDF['date']>=self.DATE]
            sqlHead="""INSERT INTO tblSymbols_TA (dtDate,SymName,RSI,MACD,Signal,Histogram,BB_Middle,BB_Up,BB_Down,ATR)
                        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)"""
            print("Length: ",len(self.TECHNICALDF))
            db.fncSaveDataMany(sqlHead,list(zip(*map(self.TECHNICALDF.get, self.TECHNICALDF))),dbName='P3Data')
            
        except Exception as e:
            print("Error in Insetion: ",e)
            raise(e)
        
    def weeklyTA(self):
        try:
            sqlQuery="""select B.* from  tblSymbol A
                        Cross APPLY(
                            select top 150 dtDate as [date],symname,[open],[high],[low],[close]
                            from tblHistoryData_Weekly as BB
                            where A.SymName=BB.SymName
                            order by dtDate desc
                            ) as B 
                            where B.SymName in('SPY','QQQ','IWM','DIA')
                            order by B.SymName """
            df=db.fncGetDataAsPanda(sqlQuery,dbName='P3Data')
            groupDF=df.groupby('symname')
            for symbol,symbolData in groupDF:
                # print(symbol)
                symbolData=symbolData.sort_values(by='date',ascending=True)
                symbolData=ta.get_macd(symbolData)
                symbolData.drop(['open','high','low','close'],axis=1,inplace=True)
                self.TECHNICALDF=pd.concat([self.TECHNICALDF, symbolData.tail(1)], axis=0,ignore_index=True)
                print(self.TECHNICALDF)
                self.TECHNICALDF=pd.DataFrame()
        except Exception as e:
            print("Error in weeklyTA: ",e)
            raise(e)

# obj=DailyTechnical()
# obj.weeklyTA()