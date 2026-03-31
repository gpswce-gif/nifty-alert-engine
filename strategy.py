from datetime import datetime

def round_to_50(x):
    return int(round(x / 50) * 50)

def generate_trade_plan(symbol, signal_type, spot_price):
    spot = float(spot_price)
    spot_rounded = round_to_50(spot)

    if symbol.upper() == "NIFTY":
        width = 150
        offset = 150

    elif symbol.upper() == "BANKNIFTY":
        width = 300
        offset = 300

    else:
        return "Unsupported symbol"

    if signal_type == "bullish":
        sell_strike = spot_rounded - offset
        buy_strike = sell_strike - width

        return {
            "strategy": "Bull Put Spread",
            "sell_leg": f"SELL {sell_strike} PE",
            "buy_leg": f"BUY {buy_strike} PE",
            "bias": "Bullish Continuation"
        }

    elif signal_type == "bearish":
        sell_strike = spot_rounded + offset
        buy_strike = sell_strike + width

        return {
            "strategy": "Bear Call Spread",
            "sell_leg": f"SELL {sell_strike} CE",
            "buy_leg": f"BUY {buy_strike} CE",
            "bias": "Bearish Continuation"
        }

    else:
        return "Invalid signal type"

def format_alert(symbol, signal_type, spot_price):
    plan = generate_trade_plan(symbol, signal_type, spot_price)

    if isinstance(plan, str):
        return plan

    now = datetime.now().strftime("%I:%M %p")

    message = f"""
🚨 {symbol.upper()} {signal_type.upper()} SIGNAL

Type: {plan['strategy']}
Spot: {spot_price}
Bias: {plan['bias']}

Suggested Strikes:
{plan['sell_leg']}
{plan['buy_leg']}

Risk Rule:
Max loss per trade = ₹1,000 to ₹1,500
Time: {now}

Action:
Check VWAP + candle close before entry.
"""

    return message.strip()