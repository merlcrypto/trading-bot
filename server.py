from flask import Flask
import requests
import threading
import time

app = Flask(__name__)

# ----------------------------
# CONFIGURATION
# ----------------------------
SYMBOL = "BTCUSDT"       # Crypto à trader
INTERVAL = 10            # secondes entre chaque check
SMA_PERIOD = 5           # période pour la moyenne mobile simple
HISTORY = []             # Historique des prix
ACTIONS = []             # Historique des décisions (BUY/SELL/HOLD)

# ----------------------------
# FONCTIONS
# ----------------------------
def get_price(symbol=SYMBOL):
    """Récupère le prix actuel du BTC en USDT depuis Binance"""
    url = f"https://api.binance.com/api/v3/ticker/price?symbol={symbol}"
    try:
        response = requests.get(url, timeout=5)
        data = response.json()
        return float(data['price'])
    except Exception as e:
        print(f"[ERROR] Impossible de récupérer le prix: {e}")
        return None

def simple_strategy():
    """Stratégie simple basée sur la moyenne mobile"""
    if len(HISTORY) < SMA_PERIOD:
        return "HOLD"
    sma = sum(HISTORY[-SMA_PERIOD:]) / SMA_PERIOD
    current_price = HISTORY[-1]
    # Décision simple
    if current_price > sma * 1.01:
        return "SELL"
    elif current_price < sma * 0.99:
        return "BUY"
    else:
        return "HOLD"

def trading_loop():
    """Boucle principale du bot autonome"""
    while True:
        price = get_price()
        if price:
            HISTORY.append(price)
            action = simple_strategy()
            ACTIONS.append(action)
            print(f"[INFO] Prix: {price:.2f} | Action: {action}")
        time.sleep(INTERVAL)

# ----------------------------
# ROUTE FLASK
# ----------------------------
@app.route("/")
def home():
    """Page principale pour suivre le bot"""
    if HISTORY:
        last_price = HISTORY[-1]
        last_action = ACTIONS[-1]
        return f"Trend Trading Bot est en ligne !<br>Prix actuel: {last_price:.2f}<br>Dernière action: {last_action}"
    else:
        return "Trend Trading Bot est en ligne !<br>Récupération des prix en cours..."

# ----------------------------
# LANCEMENT DU BOT EN ARRIÈRE-PLAN
# ----------------------------
threading.Thread(target=trading_loop, daemon=True).start()

# ----------------------------
# LANCEMENT DU SERVEUR
# ----------------------------
if __name__ == "__main__":
    import os
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)