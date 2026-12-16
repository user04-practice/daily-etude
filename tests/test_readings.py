import re

from dailyetude.domain.topic import load_genres, load_readings

KANJI = re.compile(r"[\u4e00-\u9fff\u3005]")
KANA_ONLY = re.compile(r"[\u3041-\u3096\u30a1-\u30fa\u30fc]+")


def all_words():
    return [word for g in load_genres() for word in g["words"]]


def test_every_reading_belongs_to_a_word():
    words = set(all_words())
    assert [w for w in load_readings() if w not in words] == []


def test_every_word_with_kanji_has_readings():
    readings = load_readings()
    assert [w for w in all_words() if KANJI.search(w) and not readings.get(w)] == []


def test_readings_are_kana_only():
    bad = [r for rs in load_readings().values() for r in rs if not KANA_ONLY.fullmatch(r)]
    assert bad == []