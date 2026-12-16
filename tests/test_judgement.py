from dailyetude.domain.judgement import judge


def test_free_mode_without_rule_has_no_result():
    result = judge("晴れ。", ["雨"], "free", None)
    assert result.word_ok is None
    assert result.rule_ok is None
    assert result.issues == []


def test_all_kept_is_ok():
    result = judge("「雨だ」", ["雨"], "include", "need_dialogue")
    assert result.word_ok is True
    assert result.rule_ok is True


def test_missing_word_is_not_ok():
    result = judge("晴れ。", ["雨"], "include", None)
    assert result.word_ok is False


def test_spans_from_words_and_rule_are_collected():
    result = judge("雨のカサ", ["雨"], "exclude", "no_katakana")
    assert result.word_ok is False
    assert result.rule_ok is False
    assert sorted(result.spans) == [(0, 1), (2, 4)]