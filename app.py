from flask import Flask, request, jsonify
from telegram_utils import send_telegram_message
from strategy import format_alert

app = Flask(__name__)

@app.route("/")
def home():
    return "Nifty Alert Engine Cloud Running"

@app.route("/health")
def health():
    return jsonify({"status": "ok", "message": "Cloud engine healthy"})

@app.route("/webhook", methods=["POST"])
def webhook():
    try:
        data = request.json

        symbol = data.get("symbol", "NIFTY")
        signal_type = data.get("signal_type", "").lower()
        spot_price = data.get("spot_price", None)

        if not spot_price or signal_type not in ["bullish", "bearish"]:
            return jsonify({"status": "error", "message": "Invalid payload"}), 400

        message = format_alert(symbol, signal_type, spot_price)

        send_telegram_message(message)

        return jsonify({"status": "success", "message": "Alert sent"})

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500