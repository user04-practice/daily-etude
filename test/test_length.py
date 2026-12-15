import pytest

from dailyetude.domain.length import count_chars, is_within_limit


def test_count_chars_counts_letters():
    assert count_chars("あいう") == 3


def test_count_chars_ignores_newlines():
    assert count_chars("あい\nう\r\nえ") == 4


def test_count_chars_ignores_half_and_full_width_spaces():
    assert count_chars("あ い\u3000う") == 3


def test_count_chars_counts_punctuation_and_symbols():
    assert count_chars("「あ。」！") == 5


def test_count_chars_empty_text_is_zero():
    assert count_chars("") == 0


def test_within_limit_when_exactly_at_limit():
    assert is_within_limit("あ" * 140, 140) is True


def test_over_limit_by_one():
    assert is_within_limit("あ" * 141, 140) is False


def test_newlines_do_not_push_over_limit():
    assert is_within_limit("あ" * 140 + "\n\n", 140) is True


def test_unknown_mode_raises_error():
    with pytest.raises(ValueError):
        is_within_limit("あ", 100)