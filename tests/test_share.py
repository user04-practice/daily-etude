from datetime import date

import pytest

from dailyetude.domain.share import heading_text, info_text, new_share_id, normalize_author


def test_author_strips_spaces():
    assert normalize_author("  alice  ") == "alice"


def test_author_empty_is_allowed():
    assert normalize_author("") == ""
    assert normalize_author(None) == ""


def test_author_newline_becomes_space():
    assert normalize_author("あい\nうえ") == "あい うえ"


def test_author_ten_chars_is_allowed():
    assert normalize_author("あ" * 10) == "あ" * 10


def test_author_eleven_chars_is_rejected():
    with pytest.raises(ValueError):
        normalize_author("あ" * 11)


def test_heading_one_word():
    assert heading_text("雨", None, None) == "お題：雨"


def test_heading_two_words():
    assert heading_text("雨", "待ち合わせ", None) == "お題：雨／待ち合わせ"


def test_heading_daily():
    assert heading_text("雨", None, date(2026, 12, 16)) == "12/16のデイリーお題：雨"


def test_info_without_rule():
    assert info_text(500, 180, None) == "500字以内・180字・縛りなし"


def test_info_with_rule():
    assert info_text(140, 90, "no_katakana") == "140字以内・90字・カタカナ禁止"


def test_share_id_is_long_and_different_each_time():
    first = new_share_id()
    assert len(first) >= 20
    assert first != new_share_id()