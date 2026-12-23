import re
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
TZ = ZoneInfo("Europe/Moscow")

def parse_time(text):
    text = text.lower().strip()
    now = datetime.now(TZ)

    m = re.search(r"через\s+(\d+)\s*(минут|минуту|минуты|час|часа|часов|день|дня|дней)", text)
    if m:
        n = int(m.group(1))
        unit = m.group(2)
        if unit.startswith("минут"):
            delta = timedelta(minutes=n)
        elif unit.startswith("час"):
            delta = timedelta(hours=n)
        else:
            delta = timedelta(days=n)
        return now + delta

    m = re.search(r"(сегодня|завтра)\s+в\s+(\d{1,2}):(\d{2})", text)
    if m:
        day = m.group(1)
        hh = int(m.group(2))
        mm = int(m.group(3))
        base = now if day == "сегодня" else now + timedelta(days=1)
        return base.replace(hour=hh, minute=mm, second=0, microsecond=0)

    return None