import pandas as pd
import numpy as np
from database import transactionsBT as db
from common import helper as hp
from common import ta_lib as ta
from datetime import datetime,timedelta

class DailyToWeekly:
    def __init__(self,date=None) -> None:
        self.SYMBOLS=None
        self.WEEKSTART=date
        self.WEEKEND=None
        self.WEEKLYDATA=pd.DataFrame()
        
    def main(self):
        try:
            self.WEEKSTART,self.WEEKEND=self.get_week_start_day()
            sql_query=""" Select symname,dtDate as [date],[open],[high],[low],[close],volume
                        From tblHistoryData 
                        where dtDate between '{}' and '{}' 
                        order by SymName,dtDate """.format(self.WEEKSTART,self.WEEKEND)
            df=db.fncGetDataAsPanda(sql_query,dbName='P3Data')
            df=df.groupby('symname')
            for symbol,symbol_data in df:
                print(symbol)
                symbol_data=self.daily_to_weekly(symbol_data)
                self.WEEKLYDATA=pd.concat([self.WEEKLYDATA, symbol_data], axis=0,ignore_index=True)
            self.WEEKLYDATA.dropna(inplace=True)
            print(self.WEEKLYDATA)
            self.insert_into_db()
            return
        except Exception as e:
            print("Error in main: ",str(e))
            raise(e)
    
    def get_data(self,symbol):
        try:
            print("Symbol: ",symbol)
            sql_query=f"""select symname,dtDate as [date],[open],[high],[low],[close],volume 
                        from tblHistoryData where symname='{symbol}' 
                        order by dtDate """
            df=db.fncGetDataAsPanda(sql_query,dbName='P3Data')
            df=self.daily_to_weekly(df)
            self.insert_into_db_symbol_wise(symbol,df)
        except Exception as e:
            print("Error in getData: ",str(e))
            raise(e)
        
    def daily_to_weekly(self,df):
        try:
            df['date']=pd.to_datetime(df['date'])
            df=df.set_index('date')
            df=df.resample('W-MON',label='left',closed='left',origin='start').agg({'symname':'first','open':'first','high':'max','low':'min','close':'last','volume':'sum'})
            df.reset_index(inplace=True)
            df['change']=0
            df['gapstatus']=0
            df.fillna(0,inplace=True)
            return df
            
        except Exception as e:
            print("Error in dailyToWeekly: ",str(e))
            raise(e)

    def insert_into_db_symbol_wise(self,symbol,df):
        try:
            df.drop(df[df['symname'] == 0].index, inplace=True)
            columns,placeholders= hp.getColumnNames(list(df.columns))
            print("Length: ",len(df))
            sql_heads = f"INSERT INTO tblHistoryData_Weekly ({columns}) VALUES ({placeholders})"
            db.fncSaveDataMany(sql_heads, list(zip(*map(df.get, df))), dbName='P3Data')
            # print(df)
            print(symbol,": Inserted")
        except Exception as e:
            print("Error in InsertIntoDB: ",str(e))
            raise(e)
    
    def insert_into_db(self):
        try:
            columns,placeholders= hp.getColumnNames(list(self.WEEKLYDATA.columns))
            sql_heads = f"INSERT INTO tblHistoryData_Weekly ({columns}) VALUES ({placeholders})"
            print("Total length: ",len(self.WEEKLYDATA))
            db.fncSaveDataMany(sql_heads, list(zip(*map(self.WEEKLYDATA.get, self.WEEKLYDATA))), dbName='P3Data')
            # print(df)
        except Exception as e:
            print("Error in InsertIntoDB: ",str(e))
            raise(e)
    
    def datetime_to_string(self,dt,flag='Date'):
        """
        Converts a datetime object to a string.

        Parameters:
        - dt (datetime): The datetime object to be converted.

        Returns:
        - str: The formatted string representation of the datetime.
        """
        if flag=='Date':
            return dt.strftime('%Y-%m-%d')
        else:
            return dt.strftime('%Y-%m-%d %H:%M:%S')
    
    def string_to_datetime(self,date_string):
        """
        Converts a date string to a datetime object.

        Parameters:
        - date_string (str): The date string to be converted.

        Returns:
        - datetime: The datetime object corresponding to the input string.
        """
        return datetime.strptime(date_string, '%Y-%m-%d %H:%M:%S')

    def get_week_start_day(self):
        try:
            # Convert the date string to a datetime object
            date_object = datetime.strptime(self.WEEKSTART, '%Y-%m-%d')
            
            # Get the day of the week (0 for Monday, 1 for Tuesday, ..., 6 for Sunday)
            day_of_week = date_object.weekday()
            
            # Calculate the difference between the current day and Monday
            # to find the start of the week (considering Monday as the start)
            week_start = date_object - timedelta(days=day_of_week)
            week_end=week_start+timedelta(days=6)
            week_start = self.datetime_to_string(week_start)
            week_end = self.datetime_to_string(week_end)
            
            return week_start,week_end
        except Exception as e:
            print("Error in get_week_start_day: ",str(e))
            raise(e)
