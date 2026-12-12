import streamlit as st
import pandas as pd
from datetime import datetime, timezone
from analyzer.data import fetch_data
from analyzer.engine import analyze
from analyzer.config import SYMBOLS, INTERVALS
from analyzer.journal import init_db, daily_count, add_signal, recent_signals

st.set_page_config(page_title="Naqvi Signal Lab", page_icon="📊", layout="wide")
init_db()

st.title("Naqvi Signal Lab")
st.caption("Automatic paper-signal monitor · analysis only · no broker connection")

st.warning(
    "Paper analysis only. This app does not place trades. Binary options are high risk; "
    "signals are uncertain and no accuracy or profit rate is guaranteed."
)

with st.sidebar:
    st.header("Monitor settings")
    selected_symbols = st.multiselect(
        "Markets to monitor", list(SYMBOLS.keys()), default=list(SYMBOLS.keys())
    )
    interval_label = st.selectbox("Timeframe", list(INTERVALS.keys()), index=1)
    auto_scan = st.toggle("Auto-scan when this page refreshes", value=False)
    st.caption("Auto-scan checks public data on page refresh. It is not a continuously running server.")
    st.caption("Maximum: 10 recorded candidate signals per UTC day.")
    st.caption("Supported intervals: 1m, 5m, 15m. No 5-second feed.")

count = daily_count()
st.metric("Candidate signals recorded today (UTC)", f"{count} / 10")
remaining = max(0, 10 - count)

col1, col2 = st.columns(2)
with col1:
    manual_scan = st.button("Scan now", type="primary", disabled=(remaining == 0 or not selected_symbols))
with col2:
    st.write("Auto-scan is " + ("ON" if auto_scan else "OFF"))

def run_scan():
    created = []
    skipped = []
    for market in selected_symbols:
        if daily_count() >= 10:
            break
        try:
            df = fetch_data(SYMBOLS[market], INTERVALS[interval_label])
            result = analyze(df)
            if result["signal"] == "WAIT":
                skipped.append(f"{market}: WAIT — filters not aligned")
                continue
            candle_time = str(df.index[-1])
            inserted = add_signal(
                market=market,
                timeframe=interval_label,
                signal=result["signal"],
                price=result["price"],
                rsi=result["rsi"],
                trend=result["trend"],
                reason=result["reason"],
                candle_time=candle_time,
            )
            if inserted:
                created.append({
                    "UTC time": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S"),
                    "Market": market,
                    "Timeframe": interval_label,
                    "Candidate": result["signal"],
                    "Close": result["price"],
                    "RSI": round(result["rsi"], 1),
                    "Trend": result["trend"],
                })
            else:
                skipped.append(f"{market}: duplicate candle already checked")
        except Exception as exc:
            skipped.append(f"{market}: data unavailable ({exc})")
    return created, skipped

if manual_scan or auto_scan:
    with st.spinner("Checking selected markets..."):
        created, skipped = run_scan()
    if created:
        st.success(f"Recorded {len(created)} new paper candidate(s).")
        st.dataframe(pd.DataFrame(created), use_container_width=True, hide_index=True)
    else:
        st.info("No new CALL/PUT candidates passed the filters. WAIT is a valid result.")
    if skipped:
        with st.expander("Scan details"):
            for item in skipped:
                st.write("• " + item)

st.subheader("Today's signal log")
log = recent_signals(limit=30)
if log:
    st.dataframe(pd.DataFrame(log), use_container_width=True, hide_index=True)
else:
    st.info("No candidate signals recorded today.")

st.subheader("How automatic scanning works")
st.write(
    "When Auto-scan is enabled, the app checks selected markets whenever the page reruns. "
    "The 10-per-day limit is global across all selected markets and is stored in SQLite. "
    "Repeated checks of the same market/timeframe candle are ignored. Only CALL/PUT candidates "
    "are logged; WAIT results are not counted."
)
st.caption(
    "Important limitations: public Yahoo Finance data may be delayed, unavailable, or different "
    "from a broker's quote. Streamlit may sleep when inactive, so this is not a guaranteed 24/7 scanner. "
    "The daily cap limits logged candidates, not losses or risk. A 90% win rate cannot be promised."
)
