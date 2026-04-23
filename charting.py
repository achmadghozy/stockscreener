import plotly.graph_objects as go
from plotly.subplots import make_subplots

def create_candlestick_chart(data, selected_ticker):
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, 
                        vertical_spacing=0.05, 
                        row_heights=[0.7, 0.3])

    # Candlestick chart
    fig.add_trace(go.Candlestick(x=data.index,
                                 open=data['Open'],
                                 high=data['High'],
                                 low=data['Low'],
                                 close=data['Close'],
                                 name='Price'),
                  row=1, col=1)

    # MA Lines
    fig.add_trace(go.Scatter(x=data.index, y=data['SMA_20'], line=dict(color='blue', width=1), name='SMA 20'), row=1, col=1)
    fig.add_trace(go.Scatter(x=data.index, y=data['SMA_50'], line=dict(color='orange', width=1), name='SMA 50'), row=1, col=1)

    # Volume Bar Chart
    colors = ['green' if row['Close'] >= row['Open'] else 'red' for index, row in data.iterrows()]
    
    # Highlight volume spikes
    for i in range(len(colors)):
        if data['Volume_Spike'].iloc[i]:
             colors[i] = 'magenta'
             
    fig.add_trace(go.Bar(x=data.index, y=data['Volume'], marker_color=colors, name='Volume'), row=2, col=1)
    fig.add_trace(go.Scatter(x=data.index, y=data['Vol_SMA_20'], line=dict(color='gray', width=1), name='Vol SMA 20'), row=2, col=1)

    # Markers for crossovers
    bullish_dates = data[data['Bullish_Cross']].index
    bullish_prices = data.loc[data['Bullish_Cross'], 'SMA_20']
    fig.add_trace(go.Scatter(x=bullish_dates, y=bullish_prices, mode='markers', 
                             marker=dict(symbol='triangle-up', size=12, color='green'), name='Bullish Cross'), row=1, col=1)

    bearish_dates = data[data['Bearish_Cross']].index
    bearish_prices = data.loc[data['Bearish_Cross'], 'SMA_20']
    fig.add_trace(go.Scatter(x=bearish_dates, y=bearish_prices, mode='markers', 
                             marker=dict(symbol='triangle-down', size=12, color='red'), name='Bearish Cross'), row=1, col=1)

    fig.update_layout(title=f'{selected_ticker} Price & Volume Analysis',
                      xaxis_rangeslider_visible=False,
                      height=700,
                      hovermode='x unified')
                      
    return fig
