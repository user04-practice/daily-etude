import random

import pytest

from dailyetude.domain.topic import TopicWord, draw_one, draw_two, load_genres

GENRES = [
    {"id": "time", "name": "時間", "words": ["深夜", "正午"]},
    {"id": "food", "name": "食べ物", "words": ["林檎", "弁当"]},
    {"id": "sound", "name": "音", "words": ["足音", "鐘"]},
]


def test_draw_one_returns_one_word_from_data():
    topic = draw_one(GENRES, random.Random(1))
    assert len(topic) == 1
    assert topic[0] in [
        TopicWord(word, g["id"], g["name"]) for g in GENRES for word in g["words"]
    ]


def test_draw_one_uses_only_selected_genre():
    for seed in range(50):
        topic = draw_one(GENRES, random.Random(seed), genre_ids=["food"])
        assert topic[0].genre_id == "food"


def test_draw_one_with_no_genre_selected_raises_error():
    with pytest.raises(ValueError):
        draw_one(GENRES, random.Random(1), genre_ids=[])


def test_draw_two_picks_words_from_different_genres():
    for seed in range(50):
        topic = draw_two(GENRES, random.Random(seed))
        assert len(topic) == 2
        assert topic[0].genre_id != topic[1].genre_id


def test_draw_two_uses_only_selected_genres():
    for seed in range(50):
        topic = draw_two(GENRES, random.Random(seed), genre_ids=["time", "sound"])
        assert {w.genre_id for w in topic} == {"time", "sound"}


def test_draw_two_with_one_genre_raises_error():
    with pytest.raises(ValueError):
        draw_two(GENRES, random.Random(1), genre_ids=["food"])


def test_unknown_genre_raises_error():
    with pytest.raises(ValueError):
        draw_one(GENRES, random.Random(1), genre_ids=["unknown"])


def test_word_matches_its_genre():
    for seed in range(50):
        for word in draw_two(GENRES, random.Random(seed)):
            genre = next(g for g in GENRES if g["id"] == word.genre_id)
            assert word.word in genre["words"]
            assert word.genre_name == genre["name"]


def test_words_json_has_11_genres_and_840_words():
    genres = load_genres()
    assert len(genres) == 11
    assert sum(len(g["words"]) for g in genres) == 840

def test_words_json_has_no_duplicate_words():
    words = [word for g in load_genres() for word in g["words"]]
    assert len(words) == len(set(words))