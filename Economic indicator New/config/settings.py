"""Configuration settings for the FRED Economic Indicators API."""
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# https://api.stlouisfed.org/fred/series/observations?series_id=GDPC1&observation_start=2025-01-01&frequency=q&units=chg&api_key=1cfd9ff5d8de4ea0734191a9f76e5647&file_type=json
# units
# string, optional, default: lin (No transformation)
# One of the following values: 'lin', 'chg', 'ch1', 'pch', 'pc1', 'pca', 'cch', 'cca', 'log'
# lin = Levels (No transformation)
# chg = Change
# ch1 = Change from Year Ago
# pch = Percent Change
# pc1 = Percent Change from Year Ago
# pca = Compounded Annual Rate of Change
# cch = Continuously Compounded Rate of Change
# cca = Continuously Compounded Annual Rate of Change
# log = Natural Log

# ********* frequency **********
# One of the following values: 'd', 'w', 'bw', 'm', 'q', 'sa', 'a', 'wef', 'weth', 'wew', 'wetu', 'wem', 'wesu', 'wesa', 'bwew', 'bwem'

# Frequencies without period descriptions:
# d = Daily
# w = Weekly
# bw = Biweekly
# m = Monthly
# q = Quarterly
# sa = Semiannual
# a = Annual
# API Keys
FRED_API_KEY = os.getenv("FRED_API_KEY")
if not FRED_API_KEY:
    raise ValueError("FRED_API_KEY not found in environment variables")

# API URLs
FRED_BASE_URL = "https://api.stlouisfed.org/fred"
FRED_OBSERVATIONS_URL = f"{FRED_BASE_URL}/series/observations"
FRED_SEARCH_URL = f"{FRED_BASE_URL}/series/search"

# Database settings
DATABASE_NAME = "P3Data"
TRADE_DATABASE_NAME = "dbTrade"

# Default parameters
DEFAULT_LOOKBACK_DAYS = 5 * 365  # 5 years default
DEFAULT_LONG_LOOKBACK_DAYS = 100 * 365  # 100 years for long historical data

# Dictionary mapping indicator names to their FRED series IDs
# This is a fallback if database is not available
DEFAULT_SERIES_IDS = {
    "real_gdp": "GDPC1",               # Real Gross Domestic Product
    "real_gdp_per_capita": "A939RX0Q048SBEA",  # Real GDP Per Capita
    "treasury_yield_10y": "DGS10",     # 10-Year Treasury Constant Maturity Rate
    "treasury_yield_2y": "DGS2",       # 2-Year Treasury Constant Maturity Rate
    "federal_funds_rate": "FEDFUNDS",  # Federal Funds Effective Rate
    "cpi": "CPIAUCSL",                 # Consumer Price Index for All Urban Consumers
    "inflation": "CPALTT01USM657N",    # CPI: All Items: Percent Change from Year Ago
    "retail_sales": "RSXFS",           # Advance Retail Sales: Retail and Food Services
    "durable_goods": "DGORDER",        # Manufacturers' New Orders: Durable Goods
    "unemployment_rate": "UNRATE",     # Unemployment Rate
    "nonfarm_payroll": "PAYEMS",       # All Employees, Total Nonfarm
    "m2_money_supply": "M2SL",         # M2 Money Stock
    "real_interest_rate_1MON": "REAINTRATREARAT1MO", # Real Interest Rate 1 month
    "real_interest_rates_1Y": "REAINTRATREARAT1YE",  # Real Interest Rate 1 year
    "real_interest_rates_10Y": "REAINTRATREARAT10Y", # Real Interest Rate 10 year
    "yield_curve_mon": "T10Y2YM",      # 10 Year 2 Year Treasury Yield Curve monthly
    "gdp_deflator": "GDPDEF",          # GDP Deflator
    "producer_price_index": "PPIACO",  # Producer Price Index for All Commodities
    "TIPS_spread": "T10YIEM",          # 10 Year TIPS Spread
}
