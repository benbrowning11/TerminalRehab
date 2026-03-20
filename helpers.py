from datetime import date, datetime, timedelta
from routines import ROUTINES, REST_INFO


def today_key():
    now = datetime.now()
    # Before 4am counts as still the previous day
    if now.hour < 4:
        return (date.today() - timedelta(days=1)).isoformat()
    return date.today().isoformat()


def day_color(day_type):
    if day_type == "rest":
        return REST_INFO["color"]
    if day_type and day_type in ROUTINES:
        return ROUTINES[day_type]["color"]
    return "#333333"
