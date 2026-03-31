import time
import json
import os
from datetime import datetime
from auto_levels import get_all_levels
from price_fetcher import get_live_price
from telegram_utils import send_telegram_message
from strategy import generate_trade_plan
from market_timer import is_market_open, is_opening_range_complete

STATE_FILE = "triggered_state.json"
LEVEL_CACHE = {}

def load_state():
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r") as f:
            return json.load(f)
    return {}

def save_state(state):
    with open(STATE_FILE, "w") as f:
        json.dump(state, f, indent=4)

def reset_daily_state():
    with open(STATE_FILE, "w") as f:
        json.dump({}, f, indent=4)

def format_direct_alert(symbol, level_name, breakout_type, spot_price):
    signal_type = "bullish" if breakout_type == "up" else "bearish"
    plan = generate_trade_plan(symbol, signal_type, spot_price)

    now = datetime.now().strftime("%I:%M %p")

    if isinstance(plan, str):
        return plan

    message = f"""
🚨 {symbol} {signal_type.upper()} BREAKOUT

Level Broken: {level_name}
Spot: {round(spot_price, 2)}

Suggested Trade:
{plan['strategy']}
{plan['sell_leg']}
{plan['buy_leg']}

Bias: {plan['bias']}
Time: {now}

Action:
Check VWAP + candle confirmation before entry.
"""
    return message.strip()

def refresh_levels():
    global LEVEL_CACHE
    print("🔄 Refreshing daily levels...")

    for symbol in ["NIFTY", "BANKNIFTY"]:
        levels = get_all_levels(symbol)

        if levels:
            LEVEL_CACHE[symbol] = levels
            print(f"{symbol} Levels Loaded: {levels}")
        else:
            print(f"❌ Failed to load levels for {symbol}")

def check_levels():
    state = load_state()

    for symbol, levels in LEVEL_CACHE.items():
        price = get_live_price(symbol)

        if price is None:
            print(f"[{symbol}] Price fetch failed.")
            continue

        print(f"[{symbol}] Live Price: {price}")

        for level_name, level_value in levels.items():
            if level_value is None:
                continue

            key = f"{symbol}_{level_name}"

            if key not in state:
                state[key] = {"up_triggered": False, "down_triggered": False}

            if price > level_value and not state[key]["up_triggered"]:
                msg = format_direct_alert(symbol, level_name, "up", price)
                send_telegram_message(msg)
                print(f"✅ UP ALERT: {symbol} {level_name}")
                state[key]["up_triggered"] = True

            elif price < level_value and not state[key]["down_triggered"]:
                msg = format_direct_alert(symbol, level_name, "down", price)
                send_telegram_message(msg)
                print(f"✅ DOWN ALERT: {symbol} {level_name}")
                state[key]["down_triggered"] = True

    save_state(state)

if __name__ == "__main__":
    print("🚀 Phase-2 Auto-Level Alert Engine Started...")

    last_refresh_date = None
    opening_range_loaded = False

    while True:
        today = datetime.now().date()

        # Daily reset at first run of new day
        if last_refresh_date != today:
            print("🆕 New trading day detected. Resetting state...")
            reset_daily_state()
            refresh_levels()
            last_refresh_date = today
            opening_range_loaded = False

        # Reload levels after 9:30 so ORH/ORL become available
        if is_opening_range_complete() and not opening_range_loaded:
            print("📈 Opening range complete. Reloading levels...")
            refresh_levels()
            opening_range_loaded = True

        if is_market_open():
            check_levels()
            print("⏳ Waiting 60 seconds...\n")
            time.sleep(60)
        else:
            print("🛌 Market closed or not yet open. Sleeping for 60 seconds...\n")
            time.sleep(60)