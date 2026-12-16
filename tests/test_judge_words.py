import pytest

from dailyetude.domain.judge import check_words, to_katakana

READINGS = {"林檎": ["りんご"], "雨": ["あめ"]}


def test_include_with_word_has_no_issue():
    assert check_words("夜の雨が降る", ["雨"], "include") == []


def test_include_without_word_is_issue():
    issues = check_words("晴れた日", ["雨"], "include")
    assert len(issues) == 1
    assert "雨" in issues[0].message


def test_include_two_words_one_missing_is_one_issue():
    issues = check_words("雨の駅", ["雨", "鐘"], "include")
    assert len(issues) == 1
    assert "鐘" in issues[0].message


def test_include_accepts_reading():
    assert check_words("りんごを食べた", ["林檎"], "include", READINGS) == []


def test_include_accepts_katakana_of_reading():
    assert check_words("リンゴを食べた", ["林檎"], "include", READINGS) == []


def test_include_without_readings_data_needs_same_spelling():
    assert check_words("りんごを食べた", ["林檎"], "include") != []


def test_free_never_has_issue():
    assert check_words("晴れた日", ["雨"], "free") == []


def test_exclude_without_word_has_no_issue():
    assert check_words("晴れた日", ["雨"], "exclude") == []


def test_exclude_with_word_marks_every_place():
    issues = check_words("雨と雨", ["雨"], "exclude")
    assert len(issues) == 1
    assert issues[0].spans == [(0, 1), (2, 3)]


def test_exclude_ignores_reading():
    assert check_words("あめが降る", ["雨"], "exclude", READINGS) == []


def test_unknown_mode_raises_error():
    with pytest.raises(ValueError):
        check_words("雨", ["雨"], "maybe")


def test_to_katakana_keeps_long_vowel_mark():
    assert to_katakana("こーひー") == "コーヒー"