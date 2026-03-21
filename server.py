from flask import Flask, request, jsonify
import os
import requests

# Import de ton fichier liquidations.py
from liquidations import get_liquidations_all

app = Flask(__name__)

# Route de test simple
@app.route("/")
def home():
    return "Trend Trading Bot est en ligne !"

# Webhook pour recevoir les signaux TradingView ou autre
@app.route("/webhook", methods=["POST"])
def webhook():
    try:
        # Limite de 50 liquidations pour tester
        liqs = get_liquidations_all(limit=50)
        # Ici tu peux traiter les liquidations comme tu veux
        print("Signal reçu :", liqs)
        return jsonify({"status": "success", "data": liqs})
    except Exception as e:
        # Gestion simple des erreurs pour ne pas crasher le serveur
        print("Erreur dans webhook :", e)
        return jsonify({"status": "error", "message": str(e)}), 500

if __name__ == "__main__":
    # Port dynamique fourni par Railway
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)
