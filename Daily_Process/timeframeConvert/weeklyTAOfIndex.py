from database import transactionsBT as db
from common import ta_lib as ta
from common import helper as hp
import pandas as pd
from datetime import datetime,timedelta


class WeeklyIndexTA:
    
    def __init__(self,date) -> None:
        self.DATE=date
        self.DATESTART=(datetime.strptime(date, '%Y-%m-%d')-timedelta(weeks=52)).strftime('%Y-%m-%d')
        
    def main(self):
        try:
            sqlQuery="""select dtDate as [date],symname,[open],[high],[low],[close],volume
                                from tblHistoryData 
                                where SymName in('SPY','QQQ','IWM') and dtDate between '{}' and '{}'
                                order by dtDate """.format(self.DATESTART,self.DATE)
            df=db.fncGetDataAsPanda(sqlQuery,dbName='P3Data')
            groupDF=df.groupby('symname')
            for symbol,symbolData in groupDF:
                print(symbol)
                symbolData=self.replaceWeeklyDateToDaily(symbolData)
                symbolData=ta.get_macd(symbolData)
                symbolData.drop(['open','high','low','close','volume'],axis=1,inplace=True)
                symbolData=symbolData.tail(1)
                # print(symbolData)
                print(symbolData)
                self.weeklyInsertTA(symbolData)
                
                # symbolData.to_csv('weeklydata.csv',index=False)
        except Exception as e:
            print("Error in main: ",e)
            raise(e)
        
    def replaceWeeklyDateToDaily(self,df):
        try:
            df_weekly = hp.convertDailyToWeekly(df)
            i = 0
            for wk_index, wk_row in df_weekly.iterrows():
                wk_date = wk_row['date']
                while i < len(df):
                    daily_date = df.iloc[i]['date']
                    if daily_date >= wk_date:
                        # Assign the value in the 'New_Week' column in weekly_dates
                        df_weekly.loc[wk_index, 'New_Week'] = daily_date
                        break
                    i += 1
                    
            # Replace the 'date' column with the 'New_Week' column
            df_weekly['date'] = df_weekly['New_Week']
            df_weekly.drop(columns=['New_Week'],axis=1, inplace=True)
            
            return df_weekly
        except Exception as e:
            print("Error in replaceWeeklyDateToDaily: ",e)
            raise(e)

    def weeklyInsertTA(self,df):
        try:
            print("Length: ",len(df))
            for index, row in df.iterrows():
                sqlHead=f"UPDATE tblSymbols_TA\
                        SET MACDW = {row['macd']}, SignalW = {row['signal']}, HistogramW = {row['hist']}\
                        WHERE SymName = '{row['symname']}' and dtDate='{row['date']}';"
                db.fncUpdateData(sqlHead,dbName='P3Data')
            print("Inserted Into DB.")
                # db.fncSaveDataMany(sqlHead,values,dbName='P3Data')
                # print(values)
            # db.fncSaveDataMany(sqlHead,list(zip(*map(self.TECHNICALDF.get, self.TECHNICALDF))),dbName='P3Data')
        except Exception as e:
            print("Error in weeklyInsertTA: ",e)