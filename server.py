from flask import Flask, request

app = Flask(__name__)

@app.route("/webhook", methods=["POST"])
def webhook():
    data = request.json
    signal = data.get("signal")
    print("Signal reçu :", signal)

    # Données factices pour tester
    liqs = {
        "data": [
            {"amountUsd": 150000, "symbol": "BTCUSDT", "exchange": "Binance"},
            {"amountUsd": 50000, "symbol": "ETHUSDT", "exchange": "Binance"},
            {"amountUsd": 200000, "symbol": "SOLUSDT", "exchange": "Bybit"}
        ]
    }

    grosses = [x for x in liqs.get("data", []) if float(x.get("amountUsd", 0)) > 100000]

    if grosses:
        print("Grosses liquidations détectées :", grosses)
    else:
        print("Pas de grosses liquidations pour ce signal.")

    return {"status": "ok"}

if __name__ == "__main__":
    app.run(port=5000, debug=True)