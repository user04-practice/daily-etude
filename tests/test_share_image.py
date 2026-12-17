from io import BytesIO

import pytest
from PIL import Image

from dailyetude.domain.share_image import author_label, footer_right, render_pages
from dailyetude.domain.share_layout import make_layout

LONG_TEXT = "あいうえお。" * 160


def open_png(data):
    return Image.open(BytesIO(data))


def test_author_label_with_name():
    assert author_label("alice") == "書いた人：alice"


def test_author_label_without_name():
    assert author_label("") == ""


def test_footer_right_one_page():
    assert footer_right(1, 1) == "Daily Etude"


def test_footer_right_many_pages():
    assert footer_right(2, 3) == "Daily Etude　2/3"


def test_render_short_text_is_one_png():
    pages = render_pages("雨の匂いがした。", 140, False, True, "お題：雨", "140字以内・8字・縛りなし", "alice")
    assert len(pages) == 1
    assert open_png(pages[0]).format == "PNG"


def test_render_140_is_square():
    pages = render_pages("雨の匂いがした。", 140, False, True, "お題：雨", "140字以内・8字・縛りなし", "alice")
    assert open_png(pages[0]).size == (1080, 1080)


def test_render_500_is_portrait():
    pages = render_pages("雨の匂いがした。", 500, True, True, "お題：雨", "500字以内・8字・縛りなし", "")
    assert open_png(pages[0]).size == (1080, 1350)


def test_render_page_count_matches_layout_horizontal():
    pages = render_pages(LONG_TEXT, 1000, False, True, "お題：雨", "1000字以内・960字・縛りなし", "alice")
    assert len(pages) == len(make_layout(LONG_TEXT, 1000, False).pages)


def test_render_page_count_matches_layout_vertical():
    pages = render_pages(LONG_TEXT, 1000, True, False, "お題：雨", "1000字以内・960字・縛りなし", "alice")
    assert len(pages) == len(make_layout(LONG_TEXT, 1000, True).pages)
    assert all(open_png(page).size == (1080, 1350) for page in pages)


def test_render_without_rules_differs_from_with_rules():
    ruled = render_pages("雨の匂いがした。", 140, False, True, "お題：雨", "140字以内・8字・縛りなし", "")
    plain = render_pages("雨の匂いがした。", 140, False, False, "お題：雨", "140字以内・8字・縛りなし", "")
    assert ruled[0] != plain[0]


def test_render_vertical_with_long_vowel_mark():
    pages = render_pages("コーヒーを「飲む」。", 140, True, True, "お題：珈琲", "140字以内・10字・縛りなし", "alice")
    assert len(pages) == 1
    assert open_png(pages[0]).format == "PNG"


def test_render_long_heading_with_long_author():
    heading = "12/31のデイリーお題：誕生日ケーキ"
    pages = render_pages("雨の匂いがした。", 140, False, True, heading, "140字以内・8字・一文30字以内", "あ" * 10)
    assert len(pages) == 1
    assert open_png(pages[0]).format == "PNG"


def test_render_gothic_differs_from_mincho():
    args = ("雨の匂いがした。", 140, False, True, "お題：雨", "140字以内・8字・縛りなし", "alice")
    mincho = render_pages(*args, "mincho")
    gothic = render_pages(*args, "gothic")
    assert open_png(gothic[0]).size == (1080, 1080)
    assert gothic[0] != mincho[0]


def test_render_unknown_font_raises_error():
    with pytest.raises(ValueError):
        render_pages("雨の匂いがした。", 140, False, True, "お題：雨", "140字以内・8字・縛りなし", "alice", "pop")