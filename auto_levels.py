import yfinance as yf
from datetime import datetime
import pandas as pd

SYMBOL_MAP = {
    "NIFTY": "^NSEI",
    "BANKNIFTY": "^NSEBANK"
}

def get_previous_day_levels(symbol):
    ticker_symbol = SYMBOL_MAP.get(symbol.upper())

    if not ticker_symbol:
        return None

    try:
        ticker = yf.Ticker(ticker_symbol)

        # Get last 5 days daily data to safely fetch previous trading day
        data = ticker.history(period="5d", interval="1d")

        if len(data) < 2:
            return None

        prev_day = data.iloc[-2]

        return {
            "PDH": float(prev_day["High"]),
            "PDL": float(prev_day["Low"]),
            "PDC": float(prev_day["Close"])
        }

    except Exception as e:
        print(f"Error fetching previous day levels for {symbol}: {e}")
        return None

def get_opening_range(symbol):
    ticker_symbol = SYMBOL_MAP.get(symbol.upper())

    if not ticker_symbol:
        return None

    try:
        ticker = yf.Ticker(ticker_symbol)

        # 1-minute intraday data
        data = ticker.history(period="1d", interval="1m")

        if data.empty:
            return None

        data = data.reset_index()

        # Normalize timezone-naive time extraction
        data["Time"] = pd.to_datetime(data["Datetime"]).dt.strftime("%H:%M")

        # Opening range: 09:15 to 09:30
        opening_data = data[(data["Time"] >= "09:15") & (data["Time"] <= "09:30")]

        if opening_data.empty:
            return None

        return {
            "ORH": float(opening_data["High"].max()),
            "ORL": float(opening_data["Low"].min())
        }

    except Exception as e:
        print(f"Error fetching opening range for {symbol}: {e}")
        return None

def get_all_levels(symbol):
    prev_levels = get_previous_day_levels(symbol)
    or_levels = get_opening_range(symbol)

    if not prev_levels:
        return None

    result = prev_levels.copy()

    if or_levels:
        result.update(or_levels)
    else:
        result["ORH"] = None
        result["ORL"] = None

    return result