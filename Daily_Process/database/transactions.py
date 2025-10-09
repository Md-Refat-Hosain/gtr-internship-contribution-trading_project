from database import config
import pymssql
import pandas as pd


def ConnectDB(dbName):
    try:
        connect = pymssql.connect(
            config.serverName, config.userName, config.password, dbName)
        # print('Database server connection successful.')
        return connect
    except Exception as e:
        # print(e)
        print('Database server connection failed.')
        raise(e)


def fncGetDataAsDictionary(sqlQuery, dbName='ACSShare'):
    try:
        connect = ConnectDB(dbName)
        resultset = []

        if connect is not None:
            cursor = connect.cursor()

            cursor.execute(sqlQuery)
            columnNames = [column[0] for column in cursor.description]
            rows = cursor.fetchall()
            for row in rows:
                resultset.append(dict(zip(columnNames, row)))

            return resultset
    except Exception as e:
        raise(e)
    finally:
        connect.close()


def fncGetDataAsPanda(sqlQuery, dbName='ACSShare'):
    try:
        connect = ConnectDB(dbName)
        if connect is not None:
            SQL_Query = pd.read_sql_query(sqlQuery, connect)
            # df = pd.DataFrame(SQL_Query, columns=['TradeCode'])
            df = pd.DataFrame(SQL_Query)
            return df
    except:
        return None
    finally:
        connect.close()


def fncSaveData(sqlHeads, sqlData, dbName="ACSShare"):
    try:
        connect = ConnectDB(dbName)
        if connect is not None:
            cursor = connect.cursor()
            cursor.execute(sqlHeads, sqlData)
            connect.commit()
    except Exception as e:
        raise(e)
    finally:
        cursor.close()
        connect.close()


def fncUpdateData(sqlQuery, dbName="ACSShare"):
    try:
        connect = ConnectDB(dbName)
        if connect is not None:
            cursor = connect.cursor()
            cursor.execute(sqlQuery)
            connect.commit()
    except Exception as e:
        raise(e)
    finally:
        cursor.close()
        connect.close()


def fncProcessData(sqlQuery, dbName="ACSShare"):
    try:
        connect = ConnectDB(dbName)
        if connect is not None:
            cursor = connect.cursor()
            cursor.execute(sqlQuery)
            connect.commit()
    except Exception as e:
        raise(e)
    finally:
        cursor.close()
        connect.close()

# sqlQuery = f"Exec prcGetHKActiveOrder 'RSI_BB'"
# print(sqlQuery)
#
# Data shown as dictionary inside List
# resultset = fncGetDataAsDictionary(sqlQuery)
# for item in resultset:
#     print(item['TradeCode'])

# Data shown as DataFrame
#  df = fncGetDataAsPanda(sqlQuery)
# print(df)
