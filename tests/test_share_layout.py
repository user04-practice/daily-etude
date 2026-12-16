from dailyetude.domain.share_layout import (
    capacity, is_rotated, make_layout, split_pages, to_vertical, wrap_lines,
)


def test_wrap_short_line_stays():
    assert wrap_lines("あいう", 5) == ["あいう"]


def test_wrap_breaks_at_per_line():
    assert wrap_lines("あいうえおかき", 3) == ["あいう", "えおか", "き"]


def test_wrap_keeps_newlines_as_lines():
    assert wrap_lines("あい\n\nう", 5) == ["あい", "", "う"]


def test_wrap_does_not_start_line_with_period():
    assert wrap_lines("あいう。え", 3) == ["あいう。", "え"]


def test_wrap_does_not_start_line_with_closing_bracket():
    assert wrap_lines("「あいう」", 4) == ["「あいう」"]


def test_split_one_page_when_it_fits():
    lines = ["あ"] * 5
    assert split_pages(lines, 5) == [lines]


def test_split_empty_text_is_one_page():
    assert split_pages([""], 5) == [[""]]


def test_split_two_pages_at_sentence_end_near_middle():
    lines = ["あ", "い", "う。", "え", "お", "か", "き"]
    pages = split_pages(lines, 5)
    assert pages == [["あ", "い", "う。"], ["え", "お", "か", "き"]]


def test_split_without_sentence_end_uses_middle():
    lines = ["あ"] * 8
    pages = split_pages(lines, 5)
    assert [len(p) for p in pages] == [4, 4]


def test_split_every_page_fits():
    lines = ["あ。"] * 17
    pages = split_pages(lines, 5)
    assert len(pages) == 4
    assert all(len(p) <= 5 for p in pages)
    assert sum(len(p) for p in pages) == 17


def test_capacity_horizontal_140():
    assert capacity(1080, 1080, 44, False) == (19, 9)


def test_capacity_vertical_500():
    assert capacity(1080, 1350, 28, True) == (36, 16)


def test_layout_140_short_text_is_one_page():
    layout = make_layout("雨の匂いがした。", 140, False)
    assert (layout.width, layout.height, layout.font_size) == (1080, 1080, 44)
    assert len(layout.pages) == 1


def test_layout_1000_is_two_pages():
    layout = make_layout("あいうえお。" * 160, 1000, True)
    assert layout.font_size == 28
    assert len(layout.pages) == 2


def test_layout_many_newlines_shrinks_font_to_fit_four_pages():
    layout = make_layout("あ。\n" * 90, 500, False)
    assert layout.font_size < 28
    assert len(layout.pages) <= 4


def test_layout_stops_shrinking_at_20():
    layout = make_layout("あ\n" * 1000, 1000, False)
    assert layout.font_size == 20
    assert len(layout.pages) > 4


def test_vertical_forms():
    assert to_vertical("、") == "︑"
    assert to_vertical("「") == "﹁"
    assert to_vertical("あ") == "あ"


def test_rotated_chars():
    assert is_rotated("ー")
    assert is_rotated("〜")
    assert not is_rotated("あ")