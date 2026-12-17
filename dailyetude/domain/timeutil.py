import math
from datetime import datetime, timedelta

JST_OFFSET = timedelta(hours=9)


def to_jst(utc_naive):
    return utc_naive + JST_OFFSET


def jst_date(utc_naive):
    return to_jst(utc_naive).date()


def elapsed_seconds(start, end):
    return max(0, int((end - start).total_seconds()))


def until_next_day(utc_naive):
    now = to_jst(utc_naive)
    next_day = datetime.combine(now.date() + timedelta(days=1), datetime.min.time())
    minutes = math.ceil((next_day - now).total_seconds() / 60)
    return divmod(minutes, 60)