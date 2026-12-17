from dailyetude.domain.listing import preview_text


def test_preview_keeps_short_text():
    assert preview_text("雨が降った。") == "雨が降った。"


def test_preview_joins_lines_with_space():
    assert preview_text("雨が降った。\n\n　傘はない。\n") == "雨が降った。 傘はない。"


def test_preview_cuts_long_text():
    assert preview_text("あ" * 70) == "あ" * 60 + "…"