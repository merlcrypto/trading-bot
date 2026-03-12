import requests

print("Début du test.py")  # <- nouveau

url = "http://127.0.0.1:5000/webhook"
data = {"signal": "LONG BTC"}

try:
    response = requests.post(url, json=data)
    print("Réponse du serveur :", response.text)
except Exception as e:
    print("Erreur :", e)