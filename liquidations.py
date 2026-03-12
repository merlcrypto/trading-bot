import requests

API_KEY = "TA_CLE_API_COINACT"  # si requis pour Coinact

def get_liquidations_all(exchange=None, symbol=None, limit=200):
    url = "https://api.coinact.gg/v1/liquidation-history"
    params = {}
    if exchange:
        params["exchange"] = exchange
    if symbol:
        params["symbol"] = symbol
    params["limit"] = limit

    headers = {
        "x-api-key": API_KEY
    }

    response = requests.get(url, params=params, headers=headers)
    data = response.json()
    return data

if __name__ == "__main__":
    liqs = get_liquidations_all()
    print(liqs)