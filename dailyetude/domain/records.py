from calendar import Calendar
from datetime import timedelta

ONE_DAY = timedelta(days=1)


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


def average_minutes(pairs, keys):
    result = []
    for key in keys:
        seconds = [value for mode, value in pairs if mode == key]
        result.append(round(sum(seconds) / len(seconds) / 60, 1) if seconds else None)
    return result