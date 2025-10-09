import pandas as pd

ERROR_MESSAGE = "Neither 'close' nor 'Close' column exists in the DataFrame."
def get_sma(df,period=44):
    try:
        caption = f'sma{period}' 
        if 'close' in df.columns:
            df[caption] = df['close'].rolling(window=period).mean().round(4)
            return df
        elif 'Close' in df.columns:
            df[caption] = df['Close'].rolling(window=period).mean().round(4)
            return df
        else:
            raise ValueError(ERROR_MESSAGE)        
    except Exception as e:
        raise(e)

def get_ema(df,period=44):
    try:
        caption=f'ema{period}'
        if 'close' in df.columns:
             df[caption]= df['close'].ewm(span=period, adjust=False).mean().round(4)
             return df
        elif 'Close' in df.columns:
            df[caption] = df['Close'].ewm(span=period, adjust=False).mean().round(4)
            return df
        else:
            raise ValueError(ERROR_MESSAGE)
    except Exception as e:
        raise(e)

def get_rsi(df: pd.DataFrame, period: int = 44) -> pd.DataFrame:
    try:
        """
        Calculates the Relative Strength Index (RSI) for a given DataFrame.

        RSI is a technical indicator used in financial analysis to measure the strength and speed of a price movement.
        The function takes a DataFrame as input, along with an optional parameter for the period of calculation.
        It calculates the RSI using the closing price of the DataFrame and returns the modified DataFrame with an additional column containing the RSI values.

        Args:
            df (pd.DataFrame): The input DataFrame containing the price data.
            period (int, optional): The period of calculation for RSI. Default is 44.

        Returns:
            pd.DataFrame: The modified DataFrame with an additional column containing the RSI values.
            
        """
        caption=f'rsi{period}'
        if 'close' in df.columns:
            column_name = 'close'
        elif 'Close' in df.columns:
            column_name = 'Close'
        else:
            raise ValueError(ERROR_MESSAGE)
        delta = df[column_name].diff()
        up = delta.copy()
        down = delta.copy()
        up[up<0]=0
        down[down>0]=0
        df['up']=up
        df['down']=down
        AVG_Gain = df['up'].rolling(window=period).mean()
        AVG_Loss = abs(df['down'].rolling(window=period).mean())
        RS = AVG_Gain/AVG_Loss
        RSI = 100.0 - (100.0/(1.0+RS))
        df[caption]=RSI.round(4)
        df.drop(['up','down'],axis=1,inplace=True)
        return df
    except Exception as e:
        raise(e)

def get_rsi_with_ema(df: pd.DataFrame, period: int = 44) -> pd.DataFrame:
    try:
        """
        Calculates the Relative Strength Index (RSI) for a given DataFrame.

        RSI is a technical indicator used in financial analysis to measure the strength and speed of a price movement.
        The function takes a DataFrame as input, along with an optional parameter for the period of calculation.
        It calculates the RSI using the closing price of the DataFrame and returns the modified DataFrame with an additional column containing the RSI values.

        Args:
            df (pd.DataFrame): The input DataFrame containing the price data.
            period (int, optional): The period of calculation for RSI. Default is 44.

        Returns:
            pd.DataFrame: The modified DataFrame with an additional column containing the RSI values.
            
        """
        caption=f'rsi{period}'
        if 'close' in df.columns:
            column_name = 'close'
        elif 'Close' in df.columns:
            column_name = 'Close'
        else:
            raise ValueError(ERROR_MESSAGE)
        df["ClosePriceChange"] = df[column_name].diff()  # Calculate daily price change
        df["Gain"] = df["ClosePriceChange"].where(df["ClosePriceChange"] > 0, 0)
        df["Loss"] = abs(df["ClosePriceChange"].where(df["ClosePriceChange"] < 0, 0))

        # Calculate EMA for Gain and Loss
        df["AvgGain"] = (df["Gain"].ewm(alpha=0.0704, min_periods=14).mean()).round(4)
        df["AvgLoss"] = (df["Loss"].ewm(alpha=0.0704, min_periods=14).mean()).round(4)

        # Calculate Relative Strength (RS) and RSI
        df["RS"] = (df["AvgGain"] / df["AvgLoss"]).round(2)
        df[caption] = (100 - (100 / (1 + df["RS"]))).round(2)  # Calculate RSI
        df.drop(["ClosePriceChange", "Gain", "Loss", "AvgGain", "AvgLoss", "RS"], axis=1, inplace=True)
        return df
    except Exception as e:
        raise(e)

def get_bb(df,period=14,std=2):
    try:
        caption=f'bb{period}'
        if 'close' in df.columns:
            df[caption] = df['close'].rolling(window=period).mean()
            df['std'] = df['close'].rolling(window=period).std()
            df['upper_band'] = df[caption] + (df['std'] * std)
            df['lower_band'] = df[caption] - (df['std'] * std)
            df.drop(['std'],axis=1,inplace=True)
            return df
        elif 'Close' in df.columns:
            df[caption] = df['Close'].rolling(window=period).mean()
            df['std'] = df['Close'].rolling(window=period).std()
            df['upper_band'] = df[caption] + (df['std'] * std)
            df['lower_band'] = df[caption] - (df['std'] * std)
            df.drop(['std',caption],axis=1,inplace=True)
            return df
        else:
            raise ValueError(ERROR_MESSAGE)
    except Exception as e:
        raise(e)

def get_macd(df,period1=12,period2=26,period3=9):
    try:
        alpha=0.071
        if 'close' in df.columns:
            df['ema12'] = df['close'].ewm(span=period1, adjust=False).mean().round(4)
            df['ema26'] = df['close'].ewm(span=period2, adjust=False).mean().round(4)
            df['macd'] = (df['ema12'] - df['ema26']).round(4)
            df['signal'] = df['macd'].ewm(span=period3, adjust=False).mean().round(4)
            df['hist'] = (df['macd'] - df['signal']).round(4)
            df.drop(['ema12','ema26'],axis=1,inplace=True)
            return df
        elif 'Close' in df.columns:
            df['ema12'] = df['Close'].ewm(span=period1, adjust=False).mean().round(4)
            df['ema26'] = df['Close'].ewm(span=period2, adjust=False).mean().round(4)
            df['macd'] = (df['ema12'] - df['ema26']).round(4)
            df['signal'] = df['macd'].ewm(span=period3, adjust=False).mean().round(4)
            df['hist'] = (df['macd'] - df['signal']).round(4)
            df.drop(['ema12','ema26'],axis=1,inplace=True)
            return df
        else:
            raise ValueError(ERROR_MESSAGE)
    except Exception as e:
        raise(e)
    
def get_atr(df, window=14):
    try:
        df['prev_close']=df['close'].shift(1)
        df['TR'] = df.apply(lambda row: max(row['high'] - row['low'], 
                                        abs(row['high'] - row['prev_close']), 
                                        abs(row['low'] - row['prev_close'])), axis=1)

        # Calculate ATR
        # df['ATR'] = df['TR'].rolling(window=window).mean()
        df['ATR'] = (df['TR'].ewm(alpha=0.071, min_periods=window).mean()).round(4)

        # Drop the temporary 'TR' column
        df.drop(['prev_close','TR'], axis=1, inplace=True)

        return df
    except Exception as e:
        print("ATR error : ",e)
        raise(e)