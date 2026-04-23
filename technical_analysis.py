def apply_technical_analysis(data):
    # Calculate SMAs
    data['SMA_20'] = data['Close'].rolling(window=20).mean()
    data['SMA_50'] = data['Close'].rolling(window=50).mean()
    
    # Identify Crossovers
    data['Previous_SMA_20'] = data['SMA_20'].shift(1)
    data['Previous_SMA_50'] = data['SMA_50'].shift(1)
    
    data['Bullish_Cross'] = (data['SMA_20'] > data['SMA_50']) & (data['Previous_SMA_20'] <= data['Previous_SMA_50'])
    data['Bearish_Cross'] = (data['SMA_20'] < data['SMA_50']) & (data['Previous_SMA_20'] >= data['Previous_SMA_50'])
    
    # Calculate Volume Spikes
    data['Vol_SMA_20'] = data['Volume'].rolling(window=20).mean()
    data['Volume_Spike'] = data['Volume'] > (2 * data['Vol_SMA_20'])
    
    return data
