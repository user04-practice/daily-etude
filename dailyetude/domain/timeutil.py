from datetime import timedelta

JST_OFFSET = timedelta(hours=9)


def to_jst(utc_naive):
    return utc_naive + JST_OFFSET


def jst_date(utc_naive):
    return to_jst(utc_naive).date()


def elapsed_seconds(start, end):
    return max(0, int((end - start).total_seconds()))