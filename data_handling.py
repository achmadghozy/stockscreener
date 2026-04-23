import pandas as pd
import yfinance as yf
import streamlit as st

@st.cache_data(ttl=86400)
def get_idx_tickers():
    try:
        df = pd.read_csv("StockandTicker_Clean.csv")
        # Format as "Company Name - TICKER.JK" for searchable dropdown
        tickers = (df['Company'] + ' - ' + df['Ticker'] + '.JK').tolist()
        return sorted(tickers)
    except Exception as e:
        st.error(f"Failed to read from CSV: {e}")
    
    # Fallback if the file fails
    return ['Bank Central Asia Tbk. - BBCA.JK', 'Bank Rakyat Indonesia - BBRI.JK']

@st.cache_data(ttl=86400)
def get_raw_idx_tickers():
    try:
        df = pd.read_csv("StockandTicker_Clean.csv")
        return (df['Ticker'] + '.JK').tolist()
    except Exception:
        return ["BBCA.JK", "BBRI.JK"]

@st.cache_data(ttl=3600)
def get_stock_data(ticker, period, interval="1d"):
    # Tickers now include the .JK suffix from the loaded text file
    df = yf.download(ticker, period=period, interval=interval)
    
    # Flatten MultiIndex columns if present (yfinance sometimes returns MultiIndex)
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
        
    df.index = df.index.tz_localize(None) # Remove timezone for plotting
    return df
