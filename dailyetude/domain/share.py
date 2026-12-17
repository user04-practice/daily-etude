import secrets

from .rules import RULE_NAMES

AUTHOR_MAX = 10


def normalize_author(value):
    name = " ".join((value or "").split())
    if len(name) > AUTHOR_MAX:
        raise ValueError(f"書いた人の名前は{AUTHOR_MAX}字までです")
    return name


def heading_text(word1, word2, daily_date):
    words = "《" + word1 + "》" + ("／《" + word2 + "》" if word2 else "")
    if daily_date is not None:
        return daily_date.strftime("%m/%d") + "のデイリーお題" + words
    return "お題" + words


def info_text(length_mode, char_count, rule):
    rule_name = RULE_NAMES[rule] if rule else "縛りなし"
    return f"{length_mode}字以内・{char_count}字・{rule_name}"


def new_share_id():
    return secrets.token_urlsafe(16)