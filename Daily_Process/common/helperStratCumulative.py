import pandas as pd
import datetime
import json

def prepareOrder(row,cash,position,stoploss,date,open=1):
    try:
        # print("Prepare Order: ",row['symname'],row['close'],cash,position,stoploss,date,open)
        if open == 1:
            if position==1:
                stoplossHigh=-9999999 #  round(row['high']-(row['high']* (stoploss/100)),2)
                stoplossClose=round( row['close']-(row['close']* (stoploss/100)),2)
                stoploss=max(stoplossHigh,stoplossClose)
            else:
                stoplossHigh= 99999999# round( row['low']+(row['low']* (stoploss/100)),2)
                stoplossClose=round( row['close']+(row['close']* (stoploss/100)),2)
                stoploss=min(stoplossHigh,stoplossClose)
        trans_map = {1: 'Buy', -1: 'Sell'}
        tranmode_map = {1: 'Long', -1: 'Short'}
            # Prepare the order details
        item_technical = {
            'trandate': datetime.datetime.strftime(date, '%d-%b-%Y %H:%M'),
            'symname': row['symname'],
            'open': row['open'],
            'high': row['high'],
            'low': row['low'],
            'close': row['close'],
            # 'stoploss': stoploss_map[position],
            'stoploss': stoploss,
            'qty': int(cash // row['close']),
            'closelast': 0,
            'trans': trans_map[position],
            'price': row['close'],
            'tranmode': tranmode_map[position]
        }

        return item_technical
    except Exception as e:
        print('Error in prepareOrder', e)
        raise(e)
    

def createStoplossDict(std,spy,qqq,tqqq,multiplySPY,multiplyQQQ,multiplyTQQQ):
    try:
        stoploss_dict={
            'STD':std,
            'SPY':spy,
            'QQQ':qqq,
            'TQQQ':tqqq,
            'multiplySPY':multiplySPY,
            'multiplyQQQ':multiplyQQQ,
            'multiplyTQQQ':multiplyTQQQ
            
        }
        return stoploss_dict
    except Exception as e:
        raise(e)
    
def getStoplossPrice(row,position,stoplossConfig,pricePosition=None,priceSPY=None,priceQQQ=None,priceTQQQ=None):
    
    # print("Current Row: ")
    # print(row)
    if stoplossConfig['SPY']==0 and stoplossConfig['QQQ'] == 0 and stoplossConfig['TQQQ'] == 0 and stoplossConfig['multiplySPY'] ==0 and stoplossConfig['multiplyQQQ'] ==0 and stoplossConfig['multiplyTQQQ'] ==0:
        # return stoplossConfig['STD']
        if position==1:
            return stoplossCalculationForLong(row,[],stoplossConfig['STD'],pricePosition)
        else:
            return stoplossCalculationForShort(row,[],stoplossConfig['STD'],pricePosition)
    
    if position == 1: ## For Long position
        orderChangePer=round((((row['close'] - pricePosition)/pricePosition)*100),2)
        
        if priceSPY and priceQQQ and priceTQQQ:
            changePerSPY=round((((row['pricecloseSPY'] - priceSPY) / priceSPY)*100),2)
            changePerQQQ=round((((row['pricecloseQQQ'] - priceQQQ) / priceQQQ)*100),2)
            changePerTQQQ=round((((row['pricecloseTQQQ'] - priceTQQQ) / priceTQQQ)*100),2)
            
        elif priceSPY and priceQQQ:
            changePerSPY=round((((row['pricecloseSPY'] - priceSPY) / priceSPY)*100),2)
            changePerQQQ=round((((row['pricecloseQQQ'] - priceQQQ) / priceQQQ)*100),2)
            changePerTQQQ=-99
        elif priceSPY:
            changePerSPY=round((((row['pricecloseSPY'] - priceSPY)/priceSPY)*100),2)
            changePerQQQ=-99
            changePerTQQQ=-99
            
    else:
        orderChangePer=round((((pricePosition - row['close'])/pricePosition)*100),2)
        if priceSPY and priceQQQ and priceTQQQ:
            changePerSPY=round((((priceSPY - row['pricecloseSPY'])/priceSPY)*100),2)
            changePerQQQ=round((((priceQQQ - row['pricecloseQQQ'])/priceQQQ)*100),2)
            changePerTQQQ=round((((priceTQQQ - row['pricecloseTQQQ'])/priceTQQQ)*100),2)
            
        elif priceSPY and priceQQQ:
            changePerSPY=round((((priceSPY - row['pricecloseSPY'])/priceSPY)*100),2)
            changePerQQQ=round((((priceQQQ - row['pricecloseQQQ'])/priceQQQ)*100),2)
            changePerTQQQ=-99
        elif priceSPY:
            changePerSPY=round((((priceSPY - row['pricecloseSPY'])/priceSPY)*100),2)
            changePerQQQ=-99
            changePerTQQQ=-99
            
    changePerDoubleSPY=round(changePerSPY * stoplossConfig['multiplySPY'],2) 
    changePerDoubleQQQ=round(changePerQQQ * stoplossConfig['multiplyQQQ'],2) 
    changePerDoubleTQQQ=round(changePerTQQQ * stoplossConfig['multiplyTQQQ'] ,2)
    
    changePerSPY=-99 if stoplossConfig['SPY' ]== 0 else changePerSPY
    changePerQQQ=-99 if stoplossConfig['QQQ' ]== 0 else changePerQQQ
    changePerTQQQ=-99 if stoplossConfig['TQQQ' ]== 0 else changePerTQQQ 
    changePerList={
        'changePerSPY':changePerSPY,
        'changePerQQQ':changePerQQQ,
        'changePerTQQQ':changePerTQQQ,
        'changePerDoubleSPY':changePerDoubleSPY,
        'changePerDoubleQQQ':changePerDoubleQQQ,
        'changePerDoubleTQQQ':changePerDoubleTQQQ,
        'STD':stoplossConfig['STD']
    }
    # if row['symname']=='TSLA':
    #     print("Own Change: ",orderChangePer)
    #     print(changePerList)
        
    result_list = [round(orderChangePer - x,2) for x in [changePerSPY, changePerQQQ,changePerTQQQ,changePerDoubleSPY,changePerDoubleQQQ,changePerDoubleTQQQ] if x >= 0]
    result_list.append(orderChangePer)
    filtered_list = list(filter(lambda x: x > 0, result_list))
    filtered_list.append(orderChangePer)
    filtered_list.append(stoplossConfig['STD'])
    # if row['symname']=='TSLA':
    #     print("ResultList: ",result_list,'Filtered list: ',filtered_list)
    
    
    if position==1:
        return stoplossCalculationForLong(row,filtered_list,stoplossConfig['STD'],pricePosition)
    else:
        return stoplossCalculationForShort(row,filtered_list,stoplossConfig['STD'],pricePosition)
    

def stoplossCalculationForLong(row,stoplossPercent,STD,originPrice):
    try:
        if stoplossPercent==[]:
            stoplossHigh= 0 #round(row['high']-(row['high']* (STD/100)),2)
            stoplossClose=round( row['close']-(row['close']* (STD/100)),2)
            stoploss=[stoplossHigh,stoplossClose,row['previousStoploss']]
        else:
            stoplossHigh= [0] #[round(row['high']-(row['high']* (x/100)),2) for x in stoplossPercent]
            stoplossClose=[round( row['close']-(row['close']* (x/100)),2) for x in stoplossPercent]
            stoploss=stoplossHigh+stoplossClose
        # print("Stoploss On high",stoplossHigh)
        # print("Stoploss On Close",stoplossClose)
        print("Two Merge Stoploss: ",stoploss)
        
        # # Regular stoplosss
        # stoplossLowerThenClose=[x for x in stoploss if x < row['close']]
        stoplossLowerThenClose=[x for x in stoploss if x > originPrice and x < row['close']]
        # #Check the 10 AM close price
        # stoplossLowerThenClose=[x for x in stoploss if x < row['tenClose']]
        print("Origin Price: ",originPrice,"Close: ",row['close'])
        print("Long Stoploss: ",stoplossLowerThenClose)
        if stoplossLowerThenClose:
            return max(stoplossLowerThenClose)
        else:
            # return -9999999
            return round( row['close']-(row['close']* (STD/100)),2)
    except Exception as e:
        print("Error in stoplossCalculationForLong: ",e)
        raise(e)
    
def stoplossCalculationForShort(row,stoplossPercent,STD,originPrice):
    try:
        if stoplossPercent==[]:
            stoplossHigh= 0 #round(row['low']+(row['low']* (STD/100)),2)
            stoplossClose=round( row['close']+(row['close']* (STD/100)),2)
            stoploss=[stoplossHigh,stoplossClose,row['previousStoploss']]
            
        else:
            stoplossHigh=[0] #[round( row['low']+(row['low']* (x/100)),2) for x in stoplossPercent ]
            stoplossClose=[round( row['close']+(row['close']* (x/100)),2) for x in stoplossPercent ]
            stoploss=stoplossHigh+stoplossClose
        # print("Stoploss On Low",stoplossHigh)
        # print("Stoploss On Close",stoplossClose)
        print("Two Merge Stoploss: ",stoploss)
        # # Regular stoplosss
        stoplossLowerThenClose=[x for x in stoploss if x < originPrice and x > row['close']]
        # stoplossLowerThenClose=[x for x in stoploss if x > row['close']]
        # # Check the 10 AM close price
        # stoplossLowerThenClose=[x for x in stoploss if x > row['tenClose']]
        
        print("Origin Price: ",originPrice,"Close: ",row['close'])
        print("Short Stoploss: ",stoplossLowerThenClose)
        if stoplossLowerThenClose:
            return min(stoplossLowerThenClose)
        else:
            # return 99999999
            return round( row['close']+(row['close']* (STD/100)),2)
        
    except Exception as e:
        print("Error in stoplossCalculationForShort: ",e)
        raise(e)