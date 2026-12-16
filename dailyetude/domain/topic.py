import json
from dataclasses import dataclass
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[2] / "data"
WORDS_PATH = DATA_DIR / "words.json"
READINGS_PATH = DATA_DIR / "readings.json"


@dataclass(frozen=True)
class TopicWord:
    word: str
    genre_id: str
    genre_name: str


def load_genres(path=WORDS_PATH):
    with open(path, encoding="utf-8") as f:
        return json.load(f)["genres"]


def load_readings(path=READINGS_PATH):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _select_genres(genres, genre_ids):
    if genre_ids is None:
        return list(genres)
    known_ids = {g["id"] for g in genres}
    unknown = set(genre_ids) - known_ids
    if unknown:
        raise ValueError(f"知らないジャンルです: {sorted(unknown)}")
    return [g for g in genres if g["id"] in genre_ids]


def draw_one(genres, rng, genre_ids=None):
    selected = _select_genres(genres, genre_ids)
    if not selected:
        raise ValueError("ジャンルを1つ以上選んでください")
    candidates = [
        TopicWord(word, g["id"], g["name"])
        for g in selected
        for word in g["words"]
    ]
    return [rng.choice(candidates)]


def draw_two(genres, rng, genre_ids=None):
    selected = _select_genres(genres, genre_ids)
    if len(selected) < 2:
        raise ValueError("単語2つのお題では、ジャンルを2つ以上選んでください")
    first, second = rng.sample(selected, 2)
    return [
        TopicWord(rng.choice(first["words"]), first["id"], first["name"]),
        TopicWord(rng.choice(second["words"]), second["id"], second["name"]),
    ]