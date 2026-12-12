import sqlite3
from datetime import datetime, timezone

DB_PATH = "signals.sqlite3"

def _connect():
    return sqlite3.connect(DB_PATH, check_same_thread=False)

def init_db():
    with _connect() as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS signals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_utc TEXT NOT NULL,
                utc_day TEXT NOT NULL,
                market TEXT NOT NULL,
                timeframe TEXT NOT NULL,
                candle_time TEXT NOT NULL,
                signal TEXT NOT NULL,
                price REAL NOT NULL,
                rsi REAL NOT NULL,
                trend TEXT NOT NULL,
                reason TEXT NOT NULL,
                UNIQUE(market, timeframe, candle_time)
            )
        """)

def daily_count():
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    with _connect() as con:
        row = con.execute(
            "SELECT COUNT(*) FROM signals WHERE utc_day = ?", (today,)
        ).fetchone()
    return int(row[0])

def add_signal(market, timeframe, signal, price, rsi, trend, reason, candle_time):
    now = datetime.now(timezone.utc)
    try:
        with _connect() as con:
            con.execute("""
                INSERT INTO signals
                (created_utc, utc_day, market, timeframe, candle_time, signal, price, rsi, trend, reason)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                now.strftime("%Y-%m-%d %H:%M:%S"),
                now.strftime("%Y-%m-%d"),
                market, timeframe, candle_time, signal, float(price),
                float(rsi), trend, reason
            ))
        return True
    except sqlite3.IntegrityError:
        return False

def recent_signals(limit=30):
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    with _connect() as con:
        rows = con.execute("""
            SELECT created_utc, market, timeframe, signal, price, rsi, trend, reason
            FROM signals WHERE utc_day = ?
            ORDER BY id DESC LIMIT ?
        """, (today, int(limit))).fetchall()
    keys = ["UTC time", "Market", "Timeframe", "Candidate", "Close", "RSI", "Trend", "Reason"]
    return [dict(zip(keys, row)) for row in rows]
