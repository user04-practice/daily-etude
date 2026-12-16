from dataclasses import dataclass, field

WORD_MODES = ("include", "free", "exclude")


@dataclass
class Issue:
    message: str
    spans: list = field(default_factory=list)


def to_katakana(text):
    return "".join(
        chr(ord(ch) + 0x60) if "\u3041" <= ch <= "\u3096" else ch for ch in text
    )


def find_all(text, word):
    spans = []
    start = text.find(word)
    while start != -1:
        spans.append((start, start + len(word)))
        start = text.find(word, start + len(word))
    return spans


def contains_word(body, word, readings):
    candidates = [word]
    for reading in readings.get(word, []):
        candidates.extend([reading, to_katakana(reading)])
    return any(candidate in body for candidate in candidates)


def check_words(body, words, word_mode, readings=None):
    if word_mode not in WORD_MODES:
        raise ValueError(f"お題の語のモードが正しくありません: {word_mode}")
    readings = readings or {}
    issues = []
    if word_mode == "include":
        for word in words:
            if not contains_word(body, word, readings):
                issues.append(Issue(f"お題の語「{word}」が入っていません"))
    elif word_mode == "exclude":
        for word in words:
            spans = find_all(body, word)
            if spans:
                message = f"お題の語「{word}」が{len(spans)}か所に入っています"
                issues.append(Issue(message, spans))
    return issues