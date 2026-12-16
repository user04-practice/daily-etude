from calendar import Calendar
from collections import Counter
from datetime import timedelta

ONE_DAY = timedelta(days=1)
PERIODS = {"7": 7, "30": 30, "all": None}


def current_streak(days, today):
    day_set = set(days)
    day = today if today in day_set else today - ONE_DAY
    count = 0
    while day in day_set:
        count += 1
        day -= ONE_DAY
    return count


def longest_streak(days):
    best = 0
    run = 0
    previous = None
    for day in sorted(set(days)):
        if previous is not None and day - previous == ONE_DAY:
            run += 1
        else:
            run = 1
        best = max(best, run)
        previous = day
    return best


def month_weeks(year, month):
    return Calendar(firstweekday=6).monthdatescalendar(year, month)


def shift_month(year, month, delta):
    index = year * 12 + (month - 1) + delta
    return index // 12, index % 12 + 1


def in_period(day, today, period):
    days = PERIODS[period]
    return days is None or day > today - timedelta(days=days)


def trend(points, today, period):
    selected = [p for p in sorted(points) if in_period(p[0].date(), today, period)]
    labels = [p[0].strftime("%m/%d") for p in selected]
    chars = [p[1] for p in selected]
    minutes = [round(p[2] / 60, 1) for p in selected]
    return labels, chars, minutes


def count_in_order(values, keys):
    counter = Counter(values)
    return [counter[key] for key in keys]