import os
import time
import requests
import pandas as pd
import numpy as np
from flask import Flask
from binance.client import Client
from ta.momentum import RSIIndicator
from ta.trend import EMAIndicator

# =================== CONFIG ===================
app = Flask(__name__)

BINANCE_API_KEY = os.environ.get("BINANCE_API_KEY", "")
BINANCE_API_SECRET = os.environ.get("BINANCE_API_SECRET", "")
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN", "")
TELEGRAM_CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "")

SYMBOL = "BTCUSDT"
INTERVAL = "1h"  # intervalle des bougies
RSI_PERIOD = 14
EMA_PERIOD = 20
RSI_OVERBOUGHT = 70
RSI_OVERSOLD = 30
CHECK_INTERVAL = 60 * 5  # toutes les 5 minutes

client = Client(BINANCE_API_KEY, BINANCE_API_SECRET)

# =================== FUNCTIONS ===================
def send_telegram(message):
    if TELEGRAM_TOKEN and TELEGRAM_CHAT_ID:
        url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
        requests.get(url, params={"chat_id": TELEGRAM_CHAT_ID, "text": message})
    print("[TELEGRAM] ", message)

def get_historical_prices(symbol, interval, limit=100):
    klines = client.get_klines(symbol=symbol, interval=interval, limit=limit)
    df = pd.DataFrame(klines, columns=[
        "open_time", "open", "high", "low", "close", "volume", 
        "close_time", "quote_asset_volume", "number_of_trades", 
        "taker_buy_base", "taker_buy_quote", "ignore"
    ])
    df["close"] = df["close"].astype(float)
    return df

def generate_signal(df):
    df["ema"] = EMAIndicator(close=df["close"], window=EMA_PERIOD).ema_indicator()
    df["rsi"] = RSIIndicator(close=df["close"], window=RSI_PERIOD).rsi()

    latest = df.iloc[-1]
    previous = df.iloc[-2]

    signal = None
    # Achat : RSI < 30 et prix au-dessus de l'EMA
    if latest["rsi"] < RSI_OVERSOLD and latest["close"] > latest["ema"]:
        signal = "ACHAT"
    # Vente : RSI > 70 et prix en dessous de l'EMA
    elif latest["rsi"] > RSI_OVERBOUGHT and latest["close"] < latest["ema"]:
        signal = "VENTE"

    return signal, latest["close"], latest["rsi"], latest["ema"]

# =================== ROUTE FLASK ===================
@app.route("/")
def index():
    df = get_historical_prices(SYMBOL, INTERVAL)
    signal, price, rsi, ema = generate_signal(df)

    message = f"Signal: {signal}\nPrix BTC: {price}\nRSI: {rsi:.2f}\nEMA: {ema:.2f}"
    send_telegram(message)
    return message

# =================== MAIN ===================
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)