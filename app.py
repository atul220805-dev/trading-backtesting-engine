import streamlit as st
import yfinance as yf
import pandas as pd
import matplotlib.pyplot as plt

st.title("Trading Backtesting Engine")
ticker = st.text_input("Enter Stock Ticker", value="RELIANCE.NS")
dates = st.date_input("Select Date Range", [])

if st.button("Run Backtest"):
    data = yf.download(ticker, start=dates[0], end=dates[1])
    data['SMA20'] = data['Close'].rolling(20).mean()
    data['SMA50'] = data['Close'].rolling(50).mean()
    data['Signal'] = 0
    data.loc[data['SMA20'] > data['SMA50'], 'Signal'] = 1
    data.loc[data['SMA20'] < data['SMA50'], 'Signal'] = -1
    
    fig, ax = plt.subplots(figsize=(12,6))
    ax.plot(data['Close'], label='Close Price')
    ax.plot(data['SMA20'], label='SMA20')
    ax.plot(data['SMA50'], label='SMA50')
    ax.legend()
    st.pyplot(fig)

    data['Daily_Return'] = data['Close'].pct_change()
    data['Position'] = data['Signal'].shift(1)
    data['Strategy_Return'] = data['Position'] * data['Daily_Return']

    total_return = (1 + data['Strategy_Return']).cumprod().iloc[-1] - 1
    sharpe_ratio = data['Strategy_Return'].mean() / data['Strategy_Return'].std() * (252**0.5)
    max_drawdown = ((1 + data['Strategy_Return']).cumprod() / (1 + data['Strategy_Return']).cumprod().cummax() - 1).min()

    st.metric("Total Return", f"{total_return:.2%}")
    st.metric("Sharpe Ratio", f"{sharpe_ratio:.2f}")
    st.metric("Max Drawdown", f"{max_drawdown:.2%}")