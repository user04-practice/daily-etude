import pytest

from dailyetude.domain.rules import allowed_rules, check_rule, split_sentences


def test_no_rule_has_no_issue():
    assert check_rule("カタカナ！", None) == []


def test_unknown_rule_raises_error():
    with pytest.raises(ValueError):
        check_rule("あ", "no_kanji")


def test_no_katakana_marks_each_run():
    issues = check_rule("ネコとイヌ", "no_katakana")
    assert issues[0].spans == [(0, 2), (3, 5)]


def test_no_katakana_ignores_long_vowel_and_middle_dot():
    assert check_rule("あー・い", "no_katakana") == []


def test_no_katakana_finds_half_width_katakana():
    assert check_rule("ｶﾀｶﾅ", "no_katakana") != []


def test_no_symbols_marks_punctuation_and_brackets():
    issues = check_rule("あ、い「う」", "no_symbols")
    assert issues[0].spans == [(1, 2), (3, 4), (5, 6)]


def test_no_symbols_allows_spaces_newlines_and_long_vowel():
    assert check_rule("あー い\nう", "no_symbols") == []


def test_split_sentences_ends_with_marks():
    body = "あい。うえ！お？"
    assert split_sentences(body) == [(0, 3), (3, 6), (6, 8)]


def test_split_sentences_keeps_closing_bracket_with_period():
    body = "「あ。」い。"
    assert split_sentences(body) == [(0, 4), (4, 6)]


def test_split_sentences_skips_leading_spaces():
    assert split_sentences("あ。\n\u3000い。") == [(0, 2), (4, 6)]


def test_sentence_of_30_chars_is_ok():
    assert check_rule("あ" * 29 + "。", "short_sentences") == []


def test_sentence_of_31_chars_is_issue():
    body = "い。" + "あ" * 30 + "。"
    issues = check_rule(body, "short_sentences")
    assert issues[0].spans == [(2, 33)]


def test_sentence_length_ignores_newlines():
    assert check_rule("あ" * 15 + "\n" + "あ" * 14 + "。", "short_sentences") == []


def test_no_dialogue_marks_each_dialogue():
    issues = check_rule("「あ」と「い」", "no_dialogue")
    assert issues[0].spans == [(0, 3), (4, 7)]


def test_need_dialogue_without_dialogue_is_issue():
    assert check_rule("あいう。", "need_dialogue") != []


def test_need_dialogue_with_dialogue_has_no_issue():
    assert check_rule("「あ」と言った。", "need_dialogue") == []


def test_double_angle_brackets_are_not_dialogue():
    assert check_rule("『本』を読む。", "need_dialogue") != []


def test_include_mode_cannot_use_no_katakana():
    assert "no_katakana" not in allowed_rules("include")
    assert "no_katakana" in allowed_rules("free")