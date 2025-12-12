import os
from datetime import date

# Alpaca credentials read from environment variables
ALPACA_API_KEY = os.getenv("ALPACA_API_KEY")
ALPACA_API_SECRET = os.getenv("ALPACA_API_SECRET")
ALPHAVANTAGE_API_KEY = os.getenv("ALPHAVANTAGE_API_KEY")

# Base URLs (note "paper" in the trading URL)
ALPACA_BASE_URL = "https://paper-api.alpaca.markets"
ALPACA_DATA_URL = "https://data.alpaca.markets/v2"

# At least 10 stocks to trade
TICKERS = [
    "AAPL", "MSFT", "AMZN", "GOOGL", "META",
    "JPM", "XOM", "JNJ", "PG", "NVDA",
]

# Directory where CSV data will be stored
DATA_DIR = "data"

# Date to start pulling historical data
START_DATE = "2018-01-01"

# Strategy parameters
MEAN_REV_WINDOW = 20
MEAN_REV_Z_ENTRY = 1.0
MEAN_REV_Z_EXIT = 0.2

SMA_FAST = 20
SMA_SLOW = 50

BREAKOUT_LOOKBACK = 60  # days

# "Today" value used by the main script
TODAY = date.today().isoformat()
