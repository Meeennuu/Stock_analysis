import yfinance as yf

def fetch_stock_data(symbol="AAPL", days=7):
    ticker = yf.Ticker(symbol)
    df = ticker.history(period=f"{days}d")
    return df.tail(3).to_dict()  # last 3 days summary
