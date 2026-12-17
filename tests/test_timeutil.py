from datetime import date, datetime

from dailyetude.domain.timeutil import elapsed_seconds, jst_date, to_jst, until_next_day


def test_to_jst_adds_nine_hours():
    assert to_jst(datetime(2026, 12, 15, 15, 0)) == datetime(2026, 12, 16, 0, 0)


def test_jst_date_moves_to_next_day_at_15_utc():
    assert jst_date(datetime(2026, 12, 15, 15, 0)) == date(2026, 12, 16)


def test_jst_date_stays_before_15_utc():
    assert jst_date(datetime(2026, 12, 15, 14, 59)) == date(2026, 12, 15)


def test_elapsed_seconds_counts_whole_seconds():
    start = datetime(2026, 12, 15, 0, 0, 0)
    end = datetime(2026, 12, 15, 0, 1, 30, 900000)
    assert elapsed_seconds(start, end) == 90


def test_elapsed_seconds_is_never_negative():
    start = datetime(2026, 12, 15, 0, 0, 10)
    end = datetime(2026, 12, 15, 0, 0, 0)
    assert elapsed_seconds(start, end) == 0


def test_until_next_day_counts_hours_and_minutes():
    assert until_next_day(datetime(2026, 12, 17, 1, 52)) == (13, 8)


def test_until_next_day_rounds_up_seconds():
    assert until_next_day(datetime(2026, 12, 17, 14, 59, 30)) == (0, 1)


def test_until_next_day_at_midnight_is_24_hours():
    assert until_next_day(datetime(2026, 12, 16, 15, 0)) == (24, 0)