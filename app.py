import streamlit as st
from data_handling import get_idx_tickers, get_stock_data, get_raw_idx_tickers
from technical_analysis import apply_technical_analysis
from charting import create_candlestick_chart
from scanner import run_market_scan

# Set page configuration
st.set_page_config(page_title="IDX Stock Screener", layout="wide")

st.title("IDX Stock Screener & Dashboard")
st.markdown("Analyze IDX stocks using Technical Analysis (Moving Average Crossovers & Volume Spikes)")

with st.sidebar:
    st.header("Settings")
    tickers = get_idx_tickers()
    
    # Safely find a default index for BBCA
    default_index = 0
    for i, t in enumerate(tickers):
        if "BBCA.JK" in t:
            default_index = i
            break
            
    selected_option = st.selectbox("Search Company or Ticker", tickers, index=default_index)
    selected_ticker = selected_option.split(" - ")[-1]
    
    interval = st.selectbox("Interval", ["1d", "1h", "30m", "15m", "5m"], index=0)
    
    # yfinance has strict period limits for intraday data
    if interval == "1d":
        period_options = ["3mo", "6mo", "1y", "2y", "5y", "max"]
        default_period_idx = 2
    elif interval == "1h":
        period_options = ["5d", "1mo", "3mo", "6mo", "1y", "2y"]
        default_period_idx = 3
    else:
        period_options = ["1d", "5d", "1mo", "60d"]
        default_period_idx = 2
        
    period = st.selectbox("Time Period", period_options, index=default_period_idx)
    st.markdown("---")
    st.markdown("**Strategies:**")
    st.markdown("- **Moving Averages**: 20-day & 50-day SMA")
    st.markdown("- **Volume Spike**: Volume > 2x 20-day Average Volume")

tab1, tab2 = st.tabs(["Individual Analysis Dashboard", "Market Scanner"])

with tab1:
    with st.spinner(f"Loading data for {selected_ticker}..."):
        data = get_stock_data(selected_ticker, period, interval)

    if data.empty:
        st.error(f"No data found for {selected_ticker}")
    else:
        # Apply Technical Analysis
        data = apply_technical_analysis(data)

        # Recent Alerts
        st.subheader(f"Recent Signals for {selected_option}")
        recent_days = data.tail(5)
        
        col1, col2 = st.columns(2)
        with col1:
            latest_bullish = recent_days[recent_days['Bullish_Cross']]
            latest_bearish = recent_days[recent_days['Bearish_Cross']]
            
            if not latest_bullish.empty:
                st.success(f"📈 Bullish Crossover detected on {latest_bullish.index[-1].strftime('%Y-%m-%d')}")
            elif not latest_bearish.empty:
                st.error(f"📉 Bearish Crossover detected on {latest_bearish.index[-1].strftime('%Y-%m-%d')}")
            else:
                st.info("No moving average crossovers in the last 5 days.")
                
        with col2:
            latest_spikes = recent_days[recent_days['Volume_Spike']]
            if not latest_spikes.empty:
                st.warning(f"📊 Volume Spike detected on {latest_spikes.index[-1].strftime('%Y-%m-%d')}!")
            else:
                st.info("No volume spikes in the last 5 days.")

        # Plotting Candlesticks and Volume
        fig = create_candlestick_chart(data, selected_option)
        
        # Display Chart
        st.plotly_chart(fig, width='stretch')

        # Raw Data Table
        with st.expander("Show Raw Data"):
            st.dataframe(data.tail(50).sort_index(ascending=False))

with tab2:
    st.subheader("Market Momentum Scanner")
    st.write("Scan all ~950 IDX stocks simultaneously to find active **Golden Crosses** and **Volume Spikes** happening today.")
    st.info("Running a full market scan will take roughly 30-45 seconds to download all trading histories.")
    
    if st.button("Run Market Scanner 🚀"):
        raw_tickers = get_raw_idx_tickers()
        with st.spinner(f"Scanning {len(raw_tickers)} distinct IDX tickers... Please wait..."):
            results_df = run_market_scan(raw_tickers)
            
        if results_df.empty:
            st.warning("No active market signals (Golden Cross or Volume Spikes) detected today.")
        else:
            st.success(f"Market Scan Complete! Found {len(results_df)} stocks matching criteria.")
            # Present dataframe sorted by volume and index out the raw pandas indexes
            st.dataframe(
                results_df.sort_values(by="Volume", ascending=False).reset_index(drop=True),
                use_container_width=True
            )
