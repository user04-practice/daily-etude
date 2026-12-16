from datetime import date

from dailyetude.domain.records import (
    average_minutes, current_streak, longest_streak, month_weeks, shift_month,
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


def test_average_minutes_by_length_mode():
    pairs = [(140, 60), (140, 180), (500, 600)]
    assert average_minutes(pairs, (140, 500, 800)) == [2.0, 10.0, None]


def test_average_minutes_without_works():
    assert average_minutes([], (140, 500)) == [None, None]