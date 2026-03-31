from datetime import datetime, time

def is_market_open():
    now = datetime.now()

    market_start = time(9, 15)
    market_end = time(15, 30)

    # Monday = 0, Sunday = 6
    is_weekday = now.weekday() < 5

    return is_weekday and market_start <= now.time() <= market_end

def is_opening_range_complete():
    now = datetime.now()
    return now.time() >= time(9, 30)

def is_pre_market():
    now = datetime.now()
    return time(8, 45) <= now.time() < time(9, 15)

def is_after_market():
    now = datetime.now()
    return now.time() > time(15, 30)