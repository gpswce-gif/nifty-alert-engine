import threading
import time
from app import app
from direct_alert_engine_v2 import refresh_levels, check_levels, reset_daily_state
from market_timer import is_market_open, is_opening_range_complete
from datetime import datetime

def background_engine():
    print("🚀 Cloud Alert Engine Background Thread Started...")

    last_refresh_date = None
    opening_range_loaded = False

    while True:
        today = datetime.now().date()

        # Daily reset
        if last_refresh_date != today:
            print("🆕 New trading day detected. Resetting state...")
            reset_daily_state()
            refresh_levels()
            last_refresh_date = today
            opening_range_loaded = False

        # Reload levels after 9:30
        if is_opening_range_complete() and not opening_range_loaded:
            print("📈 Opening range complete. Reloading levels...")
            refresh_levels()
            opening_range_loaded = True

        if is_market_open():
            check_levels()
            print("⏳ Waiting 60 seconds...\n")
            time.sleep(60)
        else:
            print("🛌 Market closed or not yet open. Sleeping 60 seconds...\n")
            time.sleep(60)

if __name__ == "__main__":
    t = threading.Thread(target=background_engine, daemon=True)
    t.start()

    app.run(host="0.0.0.0", port=5000)