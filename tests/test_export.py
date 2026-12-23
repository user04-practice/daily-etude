from dailyetude.domain.export import export_text

FIRST = ("お題《雨》", "2026-12-23", 140, 8, "雨の匂いがした。")
SECOND = ("お題《風》／《枕》", "2026-12-22", 500, 6, "風が鳴った。")


def test_export_one_work():
    expected = "お題《雨》\n2026-12-23（140字以内・8字）\n\n雨の匂いがした。\n"
    assert export_text([FIRST]) == expected


def test_export_separates_works():
    text = export_text([FIRST, SECOND])
    assert "雨の匂いがした。\n\n――――――\n\nお題《風》／《枕》\n" in text
    assert text.endswith("風が鳴った。\n")


def test_export_keeps_line_breaks():
    item = ("お題《雨》", "2026-12-23", 140, 4, "雨。\n\n風。")
    assert "雨。\n\n風。" in export_text([item])