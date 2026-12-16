from datetime import date, datetime

from dailyetude.domain.records import (
    count_in_order, current_streak, in_period, longest_streak, month_weeks, shift_month, trend,
)

TODAY = date(2026, 12, 16)


def test_current_streak_counts_back_from_today():
    days = [date(2026, 12, 14), date(2026, 12, 15), date(2026, 12, 16)]
    assert current_streak(days, TODAY) == 3


def test_current_streak_continues_from_yesterday_when_today_is_empty():
    days = [date(2026, 12, 14), date(2026, 12, 15)]
    assert current_streak(days, TODAY) == 2


def test_current_streak_is_zero_after_a_gap():
    assert current_streak([date(2026, 12, 13)], TODAY) == 0


def test_current_streak_counts_same_day_once():
    assert current_streak([TODAY, TODAY], TODAY) == 1


def test_longest_streak_finds_the_longest_run():
    days = [date(2026, 12, 1), date(2026, 12, 2), date(2026, 12, 3), date(2026, 12, 10)]
    assert longest_streak(days) == 3


def test_longest_streak_of_no_days_is_zero():
    assert longest_streak([]) == 0


def test_month_weeks_start_on_sunday():
    weeks = month_weeks(2026, 12)
    assert weeks[0][0] == date(2026, 11, 29)
    assert all(len(week) == 7 for week in weeks)
    assert date(2026, 12, 31) in weeks[-1]


def test_shift_month_over_year_end():
    assert shift_month(2026, 12, 1) == (2027, 1)
    assert shift_month(2027, 1, -1) == (2026, 12)


def test_in_period_seven_days():
    assert in_period(date(2026, 12, 10), TODAY, "7")
    assert not in_period(date(2026, 12, 9), TODAY, "7")
    assert in_period(date(2020, 1, 1), TODAY, "all")


def test_trend_sorts_and_filters_by_period():
    points = [
        (datetime(2026, 12, 16, 9, 0), 120, 600),
        (datetime(2026, 12, 1, 9, 0), 300, 90),
        (datetime(2026, 12, 15, 9, 0), 80, 30),
    ]
    assert trend(points, TODAY, "7") == (["12/15", "12/16"], [80, 120], [0.5, 10.0])
    assert trend(points, TODAY, "all")[0] == ["12/01", "12/15", "12/16"]


def test_count_in_order_includes_zero():
    assert count_in_order([140, 500, 140], [140, 500, 800, 1000]) == [2, 1, 0, 0]