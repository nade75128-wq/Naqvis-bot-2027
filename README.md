# Naqvi Signal Lab — Automatic Paper Scanner

Educational market-analysis app. It does not connect to Pocket Option or place trades.

## Included
- Automatic indicator-based scan when the page refreshes (or manual Scan now).
- Markets: EUR/USD, GBP/USD, USD/JPY, BTC/USD.
- Timeframes: 1m, 5m, 15m.
- EMA 9/21 + RSI 14 filters.
- CALL / PUT candidate log; WAIT is not logged.
- Global maximum of 10 logged candidates per UTC day.
- SQLite persistence and duplicate-candle prevention.

## Deploy
Upload the contents of this folder to the root of a GitHub repository.
On Streamlit Community Cloud choose branch `main` and main file `app.py`.

## Important
- No guaranteed 90% accuracy or profit.
- Public Yahoo Finance quotes may be delayed or unavailable and may differ from broker quotes.
- Auto-scan runs only when Streamlit reruns; the app may sleep while inactive.
- The 10/day cap applies to logged paper candidates, not a guarantee of ten signals.
- No broker integration, order execution, or real-money trading.
