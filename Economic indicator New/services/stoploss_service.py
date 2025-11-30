from datetime import datetime
from typing import Dict, List, Optional
from api.models.stoploss import StoplossConfig, StoplossRequest

class StoplossCalculator:
    def __init__(self, config: StoplossConfig):
        self.STOPLOSS_CONFIG = config.dict()
        self.AFTER_DAYS = 5  # Default value for AFTERDAYS check
    
    def getDayDifference(self, date_str):
        """Calculate difference in days between given date and current date"""
        if not date_str:
            return 0
        try:
            order_date = datetime.strptime(date_str, "%Y-%m-%d")
            current_date = datetime.now()
            return (current_date - order_date).days
        except Exception as e:
            return 0
    
    def calculateChangePercent(self, position, price_dict):
        """Calculate percentage changes between original and current prices"""
        try:
            if position == 1:  # Long position
                orderChangePer = round((((price_dict['current_price'] - price_dict['origin_price'])/price_dict['origin_price'])*100), 2)
                changePerSPY = round((((price_dict['current_spy'] - price_dict['origin_spy'])/price_dict['origin_spy'])*100), 2)
                changePerQQQ = round((((price_dict['current_qqq'] - price_dict['origin_qqq'])/price_dict['origin_qqq'])*100), 2)
                changePerTQQQ = round((((price_dict['current_tqqq'] - price_dict['origin_tqqq'])/ price_dict['origin_tqqq'])*100), 2)
            else:  # Short position
                orderChangePer = round((((price_dict['origin_price'] - price_dict['current_price'])/price_dict['origin_price'])*100), 2)
                changePerSPY = round((((price_dict['origin_spy'] - price_dict['current_spy'])/price_dict['origin_spy'])*100), 2)
                changePerQQQ = round((((price_dict['origin_qqq'] - price_dict['current_qqq'])/price_dict['origin_qqq'])*100), 2)
                changePerTQQQ = round((((price_dict['origin_tqqq'] - price_dict['current_tqqq'])/ price_dict['origin_tqqq'])*100), 2)
            
            changePerDoubleSPY = round(changePerSPY * self.STOPLOSS_CONFIG['multiplySPY'], 2) 
            changePerDoubleQQQ = round(changePerQQQ * self.STOPLOSS_CONFIG['multiplyQQQ'], 2)
            changePerDoubleTQQQ = round(changePerTQQQ * self.STOPLOSS_CONFIG['multiplyTQQQ'], 2)

            changePerSPY = -99 if self.STOPLOSS_CONFIG['SPY'] == 0 else changePerSPY
            changePerQQQ = -99 if self.STOPLOSS_CONFIG['QQQ'] == 0 else changePerQQQ
            changePerTQQQ = -99 if self.STOPLOSS_CONFIG['TQQQ'] == 0 else changePerTQQQ
            
            changePerList = {
                'changePerSPY': changePerSPY,
                'changePerQQQ': changePerQQQ,
                'changePerTQQQ': changePerTQQQ,
                'changePerDoubleSPY': changePerDoubleSPY,
                'changePerDoubleQQQ': changePerDoubleQQQ,
                'changePerDoubleTQQQ': changePerDoubleTQQQ,
                'STD': self.STOPLOSS_CONFIG['STD']
            }
            
            result_list = [round(orderChangePer - x, 2) for x in [changePerSPY, changePerQQQ, changePerTQQQ, 
                                                               changePerDoubleSPY, changePerDoubleQQQ, changePerDoubleTQQQ] if x >= 0]
            
            filtered_list = list(filter(lambda x: x > 0, result_list))
            filtered_list.append(self.STOPLOSS_CONFIG['STD'])
            
            return {
                'orderChangePer': orderChangePer,
                'percentages': filtered_list,
                'change_details': changePerList
            }
        except Exception as e:
            raise Exception(f"Error in calculateChangePercent: {str(e)}")

    def calculateStoplossForLong(self, stoploss_percent, row, ten_close=0, origin_price=0):
        """Calculate stoploss values for long positions"""
        try:
            stoploss_close = [round(row['close'] - (row['close'] * (x/100)), 2) for x in stoploss_percent]
            stoploss = stoploss_close
            print(stoploss)
            if ten_close != 0 and origin_price != 0:
                stoploss_lower_than_close = [x for x in stoploss if x > origin_price and x < ten_close]
            else:
                stoploss_lower_than_close = [x for x in stoploss if x < row['close']]
            
            if stoploss_lower_than_close:
                return {
                    'stoploss': max(stoploss_lower_than_close),
                    'candidates': stoploss_lower_than_close,
                    'all_candidates': stoploss
                }
            else:
                default_stoploss = round(row['close'] - (row['close'] * (self.STOPLOSS_CONFIG['STD']/100)), 2)
                return {
                    'stoploss': default_stoploss,
                    'candidates': [],
                    'all_candidates': stoploss
                }
        except Exception as e:
            raise Exception(f"Error in calculateStoplossForLong: {str(e)}")

    def calculateStoplossForShort(self, stoploss_percent, row, ten_close=0, origin_price=0):
        """Calculate stoploss values for short positions"""
        try:
            stoploss_close = [round(row['close'] + (row['close'] * (x/100)), 2) for x in stoploss_percent]
            stoploss = stoploss_close
            
            if ten_close != 0 and origin_price != 0:
                stoploss_higher_than_close = [x for x in stoploss if x < origin_price and x > ten_close]
            else:
                stoploss_higher_than_close = [x for x in stoploss if x > row['close']]
            
            if stoploss_higher_than_close:
                return {
                    'stoploss': min(stoploss_higher_than_close),
                    'candidates': stoploss_higher_than_close,
                    'all_candidates': stoploss
                }
            else:
                default_stoploss = round(row['close'] + (row['close'] * (self.STOPLOSS_CONFIG['STD']/100)), 2)
                return {
                    'stoploss': default_stoploss,
                    'candidates': [],
                    'all_candidates': stoploss
                }
        except Exception as e:
            raise Exception(f"Error in calculateStoplossForShort: {str(e)}")

    def calculate_stoploss(self, request_data: StoplossRequest):
        """Main method to calculate stoploss based on request data"""
        try:
            position_type = request_data.position_type.lower()
            price_dict = request_data.prices.dict()
            current_price_data = request_data.current_price_data.dict()
            tenth_close = request_data.tenth_close
            last_stoploss = request_data.last_stoploss
            stoploss_remark = request_data.stoploss_remark or "Default"
            order_date = request_data.order_date
            
            # Set position value based on position type
            position = 1 if position_type == "long" else -1
            
            # Calculate change percentages
            change_result = self.calculateChangePercent(position, price_dict)
            stoploss_percent = change_result['percentages']
            order_change_per = change_result['orderChangePer']
            
            # Check stoploss remarks for validity
            remark_message = "Stoploss calculation proceeded normally"
            if position == 1:  # Long position
                if stoploss_remark.upper() == 'AFTERDAYS' and self.getDayDifference(order_date) < self.AFTER_DAYS:
                    return {
                        'calculated_stoploss': last_stoploss,
                        'previous_stoploss': last_stoploss,
                        'final_stoploss': last_stoploss,
                        'stoploss_percentages': stoploss_percent,
                        'stoploss_candidates': [],
                        'change_percentage': order_change_per,
                        'message': "Day difference not greater than the given date",
                        'remark': stoploss_remark
                    }
                elif stoploss_remark.upper() == 'ABOVEPRICE' and price_dict['origin_price'] > price_dict['current_price']:
                    return {
                        'calculated_stoploss': last_stoploss,
                        'previous_stoploss': last_stoploss,
                        'final_stoploss': last_stoploss,
                        'stoploss_percentages': stoploss_percent,
                        'stoploss_candidates': [],
                        'change_percentage': order_change_per,
                        'message': "Origin price not greater than current price",
                        'remark': stoploss_remark
                    }
                
                # Calculate stoploss for long
                stoploss_result = self.calculateStoplossForLong(
                    stoploss_percent, 
                    current_price_data, 
                    tenth_close, 
                    price_dict['origin_price']
                )
                stoploss_value = stoploss_result['stoploss']
                stoploss_candidates = stoploss_result['candidates']
                all_candidates = stoploss_result['all_candidates']
                
                # Determine final stoploss
                if tenth_close > price_dict['current_price']:
                    final_stoploss = max([stoploss_value, last_stoploss])
                    remark_message = "Stoploss set to maximum of current and previous, as tenth close > current price"
                elif stoploss_value > last_stoploss and stoploss_value < tenth_close:
                    final_stoploss = stoploss_value
                    remark_message = "Stoploss updated to new calculated value"
                else:
                    final_stoploss = last_stoploss
                    remark_message = "Stoploss not updated, keeping previous value"
                
            else:  # Short position
                if stoploss_remark.upper() == 'AFTERDAYS' and self.getDayDifference(order_date) < self.AFTER_DAYS:
                    return {
                        'calculated_stoploss': last_stoploss,
                        'previous_stoploss': last_stoploss,
                        'final_stoploss': last_stoploss,
                        'stoploss_percentages': stoploss_percent,
                        'stoploss_candidates': [],
                        'change_percentage': order_change_per,
                        'message': "Day difference not greater than the given date",
                        'remark': stoploss_remark
                    }
                elif stoploss_remark.upper() == 'ABOVEPRICE' and price_dict['origin_price'] < price_dict['current_price']:
                    return {
                        'calculated_stoploss': last_stoploss,
                        'previous_stoploss': last_stoploss,
                        'final_stoploss': last_stoploss,
                        'stoploss_percentages': stoploss_percent,
                        'stoploss_candidates': [],
                        'change_percentage': order_change_per,
                        'message': "Origin price not less than current price",
                        'remark': stoploss_remark
                    }
                
                # Calculate stoploss for short
                stoploss_result = self.calculateStoplossForShort(
                    stoploss_percent, 
                    current_price_data, 
                    tenth_close, 
                    price_dict['origin_price']
                )
                stoploss_value = stoploss_result['stoploss']
                stoploss_candidates = stoploss_result['candidates']
                all_candidates = stoploss_result['all_candidates']
                
                # Determine final stoploss
                if tenth_close < price_dict['current_price']:
                    final_stoploss = min([stoploss_value, last_stoploss])
                    remark_message = "Stoploss set to minimum of current and previous, as tenth close < current price"
                elif stoploss_value < last_stoploss and stoploss_value > tenth_close:
                    final_stoploss = stoploss_value
                    remark_message = "Stoploss updated to new calculated value"
                else:
                    final_stoploss = last_stoploss
                    remark_message = "Stoploss not updated, keeping previous value"
            
            # Return final stoploss calculation result
            return {
                'calculated_stoploss': stoploss_value,
                'previous_stoploss': last_stoploss,
                'final_stoploss': final_stoploss,
                'stoploss_percentages': stoploss_percent,
                'all_candidates': all_candidates,
                'stoploss_candidates': stoploss_candidates,
                'change_percentage': order_change_per,                
                'message': remark_message,
                'remark': stoploss_remark
            }
            
        except Exception as e:
            raise Exception(f"Error in calculate_stoploss: {str(e)}")
