import unicodedata

from .judge import Issue
from .length import count_chars

RULES = ("no_katakana", "no_symbols", "short_sentences", "no_dialogue", "need_dialogue")
RULE_NAMES = {
    "no_katakana": "カタカナ禁止",
    "no_symbols": "記号禁止",
    "short_sentences": "一文30字以内",
    "no_dialogue": "台詞禁止",
    "need_dialogue": "台詞必須",
}
SENTENCE_LIMIT = 30
SENTENCE_ENDS = "。！？」!?"


def is_katakana(ch):
    return (
        "\u30a1" <= ch <= "\u30fa"
        or "\u30fd" <= ch <= "\u30ff"
        or "\u31f0" <= ch <= "\u31ff"
        or "\uff66" <= ch <= "\uff6f"
        or "\uff71" <= ch <= "\uff9f"
    )


def is_symbol(ch):
    return unicodedata.category(ch)[0] in ("P", "S")


def runs(body, test):
    spans = []
    start = None
    for i, ch in enumerate(body):
        if test(ch):
            if start is None:
                start = i
        elif start is not None:
            spans.append((start, i))
            start = None
    if start is not None:
        spans.append((start, len(body)))
    return spans


def trim_start(body, start, end):
    while start < end and body[start].isspace():
        start += 1
    return (start, end)


def split_sentences(body):
    spans = []
    start = 0
    for i, ch in enumerate(body):
        is_last = i + 1 == len(body)
        if ch in SENTENCE_ENDS and (is_last or body[i + 1] not in SENTENCE_ENDS):
            spans.append((start, i + 1))
            start = i + 1
    spans.append((start, len(body)))
    return [trim_start(body, s, e) for s, e in spans if count_chars(body[s:e]) > 0]


def dialogue_spans(body):
    spans = []
    start = body.find("「")
    while start != -1:
        end = body.find("」", start)
        if end == -1:
            spans.append((start, len(body)))
            break
        spans.append((start, end + 1))
        start = body.find("「", end + 1)
    return spans


def issue_if_any(spans, message):
    return [Issue(message.format(n=len(spans)), spans)] if spans else []


def check_rule(body, rule):
    if rule is None:
        return []
    if rule not in RULES:
        raise ValueError(f"縛りが正しくありません: {rule}")
    if rule == "no_katakana":
        return issue_if_any(runs(body, is_katakana), "カタカナが{n}か所にあります")
    if rule == "no_symbols":
        return issue_if_any(runs(body, is_symbol), "記号が{n}か所にあります")
    if rule == "short_sentences":
        sentences = split_sentences(body)
        long = [(s, e) for s, e in sentences if count_chars(body[s:e]) > SENTENCE_LIMIT]
        return issue_if_any(long, "30字を超える文が{n}つあります")
    spans = dialogue_spans(body)
    if rule == "no_dialogue":
        return issue_if_any(spans, "台詞（「」）が{n}か所にあります")
    if any(body[e - 1] == "」" for s, e in spans):
        return []
    return [Issue("台詞（「」）がありません")]


def is_allowed(word_mode, rule):
    return not (word_mode == "include" and rule == "no_katakana")


def allowed_rules(word_mode):
    return [rule for rule in RULES if is_allowed(word_mode, rule)]