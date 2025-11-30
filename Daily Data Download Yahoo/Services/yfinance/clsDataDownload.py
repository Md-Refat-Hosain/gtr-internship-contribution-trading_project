import yfinance as yf
from datetime import datetime,timedelta 
import pandas as pd
pd.set_option('mode.chained_assignment', None)

class clsDailyData:
    def __init__(self,symbol,interval='1d',startDate=None,endDate=None) -> None:
        try:
            self.SYMBOL=symbol.upper()
            self.INTERVAL=interval
            
            if interval.upper() in ['1M']:
                if startDate is None and endDate is None:
                    startDate = datetime.now().strftime("%Y-%m-%d")
                    endDate = datetime.now().strftime("%Y-%m-%d")
                elif startDate is not None and endDate is None:
                    endDate= (datetime.strptime(startDate, '%Y-%m-%d') + timedelta(days=1)).strftime("%Y-%m-%d")
            else:
                if startDate is None and endDate is None:
                    startDate = datetime.now().strftime("%Y-%m-%d")
                    endDate = (datetime.now()+ timedelta(days=1)).strftime("%Y-%m-%d")
                elif startDate is not None and endDate is None:
                    #add one day with start date
                    endDate= (datetime.strptime(startDate, '%Y-%m-%d') + timedelta(days=1)).strftime("%Y-%m-%d")

            self.START = startDate
            self.END = endDate
        except Exception as e:
            print("Error in __init__: ", e)
            raise(e)
        
    
    def main(self):
        try:
            print("Symbol: ",self.SYMBOL," Interval: ",self.INTERVAL," Start Date: ",self.START," End Date: ",self.END)
            return self.getDailyDataFromYahoo()
        except Exception as e:
            print("Error in main: ", e)
            raise(e)
        
    def getDailyDataFromYahoo(self):
        try:
            df=yf.Ticker(f"{self.SYMBOL}").history(interval=self.INTERVAL,start=self.START,end=self.END)
            if len(df)==0:
                print("No data found for symbol: ", self.SYMBOL)
                return pd.DataFrame(columns=['SymName', 'DtDate', 'Open','High','Low','Close','Volume','VWap','Change','GapStatus','TimeFrame'])
            return self.fncProcessDailyData(df,self.SYMBOL)
        except Exception as e:
            print("Error in getDailyDataFromYahoo: ", e)
            raise(e)
        
    def fncProcessDailyData(self,df,symbol):
        try:
            if self.INTERVAL.upper() not in ['1M']:
                df.reset_index(inplace=True)
                df['Date']=[d.date() for d in df['Date']]
                df.rename(columns={'Date':'DtDate'},inplace=True)
                df=df[['DtDate','Open','High','Low','Close','Volume']]
                df[['Open','High','Low','Close']]=df[['Open','High','Low','Close']].round(4)
                df.insert(0,"SymName",symbol)
                df['VWap']=0;df['Change']=0;df['GapStatus']=0;df['TimeFrame']='History Data (Daily)'
                df.fillna(0,inplace=True)
                df=df[df['DtDate']>=datetime.strptime(self.START,'%Y-%m-%d').date()]
                return df.astype(str)
                
            else:
                df.reset_index(inplace=True)
                df['Datetime']=df['Datetime'].apply(self.fncDateTimeExtraction)
                df.rename(columns={'Datetime':'DtDate'},inplace=True)
                df=df[['DtDate','Open','High','Low','Close','Volume']]
                df[['Open','High','Low','Close']]=df[['Open','High','Low','Close']].round(4)
                df.insert(0,"SymName",symbol)
                df['VWap']=0;df['Change']=0;df['GapStatus']=0;df['TimeFrame']='History Data (1 Min)'
                return df.astype(str)
        except Exception as e:
            print("Error in fncProcessDailyData: ", e)
            raise(e)

    def fncDateTimeExtraction(self,date):
        date=str(date)
        pos=date.index(' ')
        splited=date[pos:].split('-')
        date=datetime.strptime((date[:pos]+splited[0]),'%Y-%m-%d %H:%M:%S')
        return date