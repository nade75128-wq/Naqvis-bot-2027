import yfinance as yf

def fetch_data(ticker: str, interval: str):
    period = "5d" if interval in ("1m", "5m") else "1mo"
    df = yf.download(
        ticker, period=period, interval=interval,
        progress=False, auto_adjust=False, threads=False
    )
    if df is None or df.empty:
        raise ValueError("No data returned by the public data provider.")
    if getattr(df.columns, "nlevels", 1) > 1:
        df.columns = df.columns.get_level_values(0)
    df = df.dropna(subset=["Close"])
    if len(df) < 30:
        raise ValueError("Not enough clean candles; try again later.")
    return df
