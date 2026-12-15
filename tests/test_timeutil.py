from datetime import datetime

from dailyetude.domain.timeutil import elapsed_seconds, to_jst


def test_to_jst_adds_nine_hours():
    assert to_jst(datetime(2026, 12, 15, 15, 0)) == datetime(2026, 12, 16, 0, 0)


def test_elapsed_seconds_counts_whole_seconds():
    start = datetime(2026, 12, 15, 0, 0, 0)
    end = datetime(2026, 12, 15, 0, 1, 30, 900000)
    assert elapsed_seconds(start, end) == 90


def test_elapsed_seconds_is_never_negative():
    start = datetime(2026, 12, 15, 0, 0, 10)
    end = datetime(2026, 12, 15, 0, 0, 0)
    assert elapsed_seconds(start, end) == 0