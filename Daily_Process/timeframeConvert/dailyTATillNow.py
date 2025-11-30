from database import transactionsBT as db
from common import ta_lib as ta
import pandas as pd

class AllSymbolsTATillNow:
    def __init__(self) -> None:
        self.SYMBOLS=None
        self.DONESYMBOLS = [
                        "^DJI", "^GSPC", "^GSPTSE", "^IXIC", "^RUT", "^VIX", "AA", "AAC", "AACG", "AACI", "AACIU",
                        "AADI", "AADR", "AAIC", "AAIC-PB", "AAIC-PC", "AAL", "AAME", "AAN", "AAOI", "AAON", "AAP",
                        "AAPL", "AAT", "AATC", "AAWW", "AAXJ", "AB", "ABB", "ABBV", "ABC", "ABCB", "ABCL", "ABCM",
                        "ABEO", "ABEV", "ABG", "ABGI", "ABIO", "ABM", "ABMD", "ABNB", "ABOS", "ABR", "ABR-PD", "ABR-PE",
                        "ABR-PF", "ABSI", "ABST", "ABT", "ABTX", "ABUS", "AC", "ACA", "ACABU", "ACAD", "ACAH", "ACAHU",
                        "ACAHW", "ACAQ", "ACB", "ACBA", "ACBAU", "ACBAW", "ACBI", "ACC", "ACCD", "ACCO", "ACDI", "ACEL",
                        "ACER", "ACES", "ACET", "ACEV", "ACEVU", "ACGL", "ACGLN", "ACGLO", "ACH", "ACHC", "ACHL", "ACHR",
                        "ACHV", "ACI", "ACII", "ACII-UN", "ACIO", "ACIU", "ACIW", "ACKIT", "ACKIU", "ACKIW", "ACLS", "ACLX",
                        "ACM", "ACMR", "ACN", "ACNB", "ACOR", "ACP", "ACQR", "ACQRU", "ACQRW", "ACR", "ACR-PC", "ACR-PD",
                        "ACRE", "ACRO", "ACRS", "ACRX", "ACST", "ACT", "ACTD", "ACTDU", "ACTDW", "ACTG", "ACV", "ACVA", "ACWI",
                        "ACWX", "ACXP", "ADAG", "ADAL", "ADAP", "ADBE", "ADC", "ADC-PA", "ADCT", "ADER", "ADERU", "ADERW", "ADES",
                        "ADEX", "ADEX-UN", "ADGI", "ADI", "ADIL", "ADILW", "ADM", "ADMA", "ADME", "ADMP", "ADN", "ADNT", "ADNWW",
                        "ADOC", "ADOCR", "ADP", "ADPT", "ADRA", "ADRE", "ADS", "ADSE", "ADSK", "ADT", "ADTH", "ADTN", "ADTX",
                        "ADUS", "ADV", "ADVM", "ADX", "ADXN", "ADXS", "AEAC", "AEACU", "AEACW", "AEAE", "AEE", "AEFC", "AEG", "AEHA",
                        "AEHAU", "AEHL", "AEHR", "AEI", "AEIS", "AEL", "AEL-PA", "AEL-PB", "AEM", "AEMD", "AENZ", "AEO", "AEP", "AEPPZ",
                        "AER", "AERC", "AERI", "AES", "AESC", "AESE", "AESR", "AEVA", "AEY", "AEYE", "AEZS", "AFAC", "AFACU", "AFACW", "AFAQ",
                        "AFAQU", "AFAQW", "AFB", "AFBI", "AFCG", "AFG", "AFGB", "AFGC", "AFGD", "AFGE", "AFHBL", "AFI", "AFIB", "AFIF", "AFL",
                        "AFMD", "AFRM", "AFT", "AFTR", "AFTR-UN", "AFYA", "AG", "AGBA", "AGBAR", "AGBAW", "AGCB", "AGCO", "AGD", "AGEN", "AGFS",
                        "AGFY", "AGGR", "AGGRU", "AGGRW", "AGI", "AGIL", "AGIO", "AGL", "AGLE", "AGM", "AGM-A", "AGM-PC", "AGM-PD", "AGM-PE", "AGM-PF",
                        "AGM-PG", "AGMH", "AGNC", "AGNCM", "AGNCN", "AGNCO", "AGNCP", "AGNG", "AGO", "AGR", "AGRI", "AGRIW", "AGRO", "AGRX", "AGS", "AGTC",
                        "AGTI", "AGX", "AGYS", "AGZD", "AHCO", "AHG", "AHH", "AHH-PA", "AHI", "AHL-PE", "AHPA", "AHPAU", "AHPAW", "AHPI", "AHRN", "AHRNW", "AHT",
                        "AHT-PD", "AHT-PF", "AHT-PG", "AHT-PH", "AHT-PI", "AI", "AIA", "AIB", "AIBBR", "AIBBU", "AIC", "AIF", "AIG", "AIG-PA", "AIH", "AIHS", "AIKI",
                        "AIMC", "AIN", "AINV", "AIO", "AIP", "AIQ", "AIR", "AIRC", "AIRG", "AIRR", "AIRS", "AIRT", "AIRTP", "AIT", "AIV", "AIZ", "AJG", "AJRD", "AJX", "AJXA",
                        "AKA", "AKAM", "AKAN", "AKBA", "AKIC", "AKICU", "AKICW", "AKO-A", "AKO-B", "AKR", "AKRO", "AKTS", "AKTX", "AKU", "AKUS", "AKYA", "AL", "AL-PA", "ALAC", "ALACR",
                        "ALACU", "ALACW", "ALB", "ALBO", "ALC", "ALCC", "ALCO", "ALDX", "ALE", "ALEC", "ALEX", "ALF", "ALFIW", "ALG", "ALGM", "ALGN", "ALGS", "ALGT", "ALHC", "ALIM", "ALIT",
                        "ALJJ", "ALK", "ALKS", "ALKT", "ALL", "ALL-PB", "ALL-PG", "ALL-PH", "ALL-PI", "ALLE", "ALLK", "ALLO", "ALLR", "ALLT", "ALLY", "ALNA", "ALNY"
                    ]
    
    def main(self) -> None:
        # Get all symbols
        # sqlQuery="select symname from tblSymbol"
        sqlQuery="""SELECT tblSymbol.SymName
                    FROM tblSymbol
                    LEFT JOIN tblSymbols_TA ON tblSymbol.symname = tblSymbols_TA.symname
                    WHERE tblSymbols_TA.symname IS NULL
                    order by tblSymbol.SymName ;"""
        symbols=db.fncGetDataAsList(sqlQuery,dbName='P3Data')
        self.SYMBOLS = [s[0] for s in symbols]
        for symbol in self.SYMBOLS:
            self.getData(symbol)
            # break
            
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
     

class SymbolTATillDateRange:
    def __init__(self) -> None:
        pass

    def process(self, symbol: str, fromDate: str, toDate: str) -> None:
        try:
            print(f"Processing for {symbol} from {fromDate} to {toDate}")
            sqlQuery = f"""
                SELECT dtDate as [date], symname, [open], [high], [low], [close]
                FROM tblHistoryData
                WHERE symname='{symbol}' AND dtDate BETWEEN '{fromDate}' AND '{toDate}'
            """
            df = db.fncGetDataAsPanda(sqlQuery, dbName='P3Data')
            if len(df) < 26:
                print(f"Less than 26 rows for {symbol} between {fromDate} and {toDate}")
                return

            # Perform technical analysis calculations
            df = ta.get_rsi_with_ema(df, period=14)
            df = ta.get_macd(df)
            df = ta.get_bb(df)
            df = ta.get_atr(df)
            df.drop(['open', 'high', 'low', 'close'], axis=1, inplace=True)
            df.dropna(inplace=True)
            
            if len(df) > 0:
                self.insert_into_db(symbol, df)
        except Exception as e:
            print("Error in process:", e)
            raise e

    def insert_into_db(self, symbol, df):
        try:
            sqlHead = """INSERT INTO tblSymbols_TA (dtDate, SymName, RSI, MACD, Signal, Histogram, BB_Middle, BB_Up, BB_Down, ATR)
                         VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)"""
            db.fncSaveDataMany(sqlHead, list(zip(*map(df.get, df))), dbName='P3Data')
            print(f"Inserted data for {symbol}")
        except Exception as e:
            print("Error in insertion:", e)
            raise e

# if __name__ == '__main__':
#     obj=AllSymbolsTATillNow()
#     obj.main()