import yfinance as yf
import pandas as pd
import streamlit as st
from technical_analysis import apply_technical_analysis

def run_market_scan(tickers_list):
    # Download 60 days of data in bulk to calculate 50 SMA
    df_all = yf.download(tickers_list, period="60d", threads=True, progress=False)
    
    results = []
    
    for ticker_jk in tickers_list:
        try:
            # Extract data for a single ticker from MultiIndex columns
            if isinstance(df_all.columns, pd.MultiIndex):
                try:
                   ticker_data = df_all.xs(ticker_jk, axis=1, level=1).copy()
                except KeyError:
                   continue
            else:
                ticker_data = df_all.copy()
            
            ticker_data.dropna(subset=['Close', 'Volume'], inplace=True)
            if len(ticker_data) < 50:
                continue # Not enough data to calculate SMA 50
                
            ticker_data = apply_technical_analysis(ticker_data)
            
            # Check the absolute last recorded trading day
            last_day = ticker_data.iloc[-1]
            
            has_golden_cross = bool(last_day['Bullish_Cross'])
            has_vol_spike = bool(last_day['Volume_Spike'])
            
            if has_golden_cross or has_vol_spike:
                results.append({
                    "Ticker": ticker_jk.replace(".JK", ""),
                    "Alert Date": ticker_data.index[-1].strftime('%Y-%m-%d'),
                    "Golden Cross": "✅" if has_golden_cross else "-",
                    "Volume Spike": "🔥" if has_vol_spike else "-",
                    "Last Price": round(last_day['Close'], 2),
                    "Volume": int(last_day['Volume'])
                })
        except Exception as e:
            continue
            
    df_results = pd.DataFrame(results)
    return df_results
