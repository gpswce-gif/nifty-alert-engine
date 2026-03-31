import yfinance as yf

SYMBOL_MAP = {
    "NIFTY": "^NSEI",
    "BANKNIFTY": "^NSEBANK"
}

def get_live_price(symbol):
    ticker_symbol = SYMBOL_MAP.get(symbol.upper())

    if not ticker_symbol:
        return None

    try:
        ticker = yf.Ticker(ticker_symbol)
        data = ticker.history(period="1d", interval="1m")

        if data.empty:
            return None

        return float(data["Close"].iloc[-1])

    except Exception as e:
        print(f"Price fetch error for {symbol}: {e}")
        return None