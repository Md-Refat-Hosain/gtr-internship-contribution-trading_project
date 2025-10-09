from database import transactionsBT as db
import pandas as pd
from io import StringIO

class csvInsertion:
    def __init__(self,file,content):
        self.FILE=file
        self.CONTENT=content
        
    def main(self):
        try:
            df = pd.read_csv(StringIO(self.CONTENT.decode('utf-8')))
            df['SymName']=self.FILE.filename.split('.')[0]
            df.drop(columns=['Close'],inplace=True)
            df.rename(columns={'Date':'dtDate','Open':'open','High':'high','Low':'low','Adj Close':'close','Volume':'volume'},inplace=True)
            df=df[['SymName','dtDate','open','high','low','close','volume']]
            # print(df)
            self.insert(df)
        except Exception as e:
            print("Error in csvInsertion: ",e)
            return False
        
    def insert(self,df):
        try:
            placeholders = ','.join(['%s' for _ in df.columns])
            sqlQuery="""INSERT INTO {} ({}) 
                        VALUES ({})""".format('tblHistoryData',','.join([f'[{col}]' for col in df.columns]),placeholders)
            print(sqlQuery)
            db.fncSaveDataMany(sqlQuery,list(zip(*map(df.get,df))),dbName='P3Data')
            print("Data inserted successfully")
        except Exception as e:
            print("Error in csvInsertion: ",e)
            return False