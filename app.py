import os
import time
from datetime import datetime
from zoneinfo import ZoneInfo

from flask import Flask, jsonify
from brapi import Brapi

# ---------------------------------------------
# Timezone fixo: America/Recife
# ---------------------------------------------
os.environ["TZ"] = "America/Recife"
time.tzset()

def now_recife():
    return datetime.now(tz=ZoneInfo("America/Recife"))

# ---------------------------------------------
# App Flask
# ---------------------------------------------
app = Flask(__name__)

# ---------------------------------------------
# Cliente BRAPI (API Key via variável de ambiente)
# ---------------------------------------------
client = Brapi(api_key=os.getenv("BRAPI_API_KEY"))

# ---------------------------------------------
# Endpoint
# ---------------------------------------------
@app.route('/quote/<string:ticker>', methods=['GET'])
def get_quote(ticker):
    try:
        quotes = client.quote.retrieve(
            tickers=ticker.upper(),
            range='5d',
            interval='1d',
            fundamental=True
        )

        if not quotes.results:
            return jsonify({
                "status": "error",
                "message": "Ticker não encontrado",
                "timestamp": now_recife().isoformat()
            }), 404

        asset = quotes.results[0]

        return jsonify({
            "status": "success",
            "timestamp": now_recife().isoformat(),
            "data": {
                "symbol": asset.symbol,
                "shortName": asset.short_name,
                "longName": asset.long_name,
                "currency": asset.currency,
                "marketCap": asset.market_cap,
                "regularMarketPrice": asset.regular_market_price,
                "logourl": asset.logourl
            }
        })

    except Exception as e:
        return jsonify({
            "status": "error",
            "message": "Falha na orquestração da requisição",
            "details": str(e),
            "timestamp": now_recife().isoformat()
        }), 500

# ---------------------------------------------
# Start
# ---------------------------------------------
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
