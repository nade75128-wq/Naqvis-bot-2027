import pandas as pd

def analyze(df: pd.DataFrame):
    close = df["Close"].astype(float)
    ema9 = close.ewm(span=9, adjust=False).mean()
    ema21 = close.ewm(span=21, adjust=False).mean()
    delta = close.diff()
    gain = delta.clip(lower=0).rolling(14).mean()
    loss = (-delta.clip(upper=0)).rolling(14).mean()
    rs = gain / loss.replace(0, float("nan"))
    rsi = 100 - (100 / (1 + rs))

    price = float(close.iloc[-1])
    rsi_now = float(rsi.iloc[-1]) if pd.notna(rsi.iloc[-1]) else 50.0
    up = float(ema9.iloc[-1]) > float(ema21.iloc[-1])
    down = float(ema9.iloc[-1]) < float(ema21.iloc[-1])

    if up and 50 <= rsi_now <= 68:
        signal, trend = "CALL", "Bullish"
        reason = "EMA 9 is above EMA 21 and RSI is in a moderate bullish range."
    elif down and 32 <= rsi_now <= 50:
        signal, trend = "PUT", "Bearish"
        reason = "EMA 9 is below EMA 21 and RSI is in a moderate bearish range."
    else:
        signal, trend = "WAIT", "Mixed / unclear"
        reason = "Trend and momentum filters do not align."
    return {
        "price": price, "rsi": rsi_now, "trend": trend,
        "signal": signal, "reason": reason
    }
