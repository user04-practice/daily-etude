from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from dailyetude.domain.share_layout import capacity, is_rotated, make_layout, to_vertical

FONT_DIR = Path(__file__).resolve().parents[2] / "data" / "fonts"
FONTS = {
    "mincho": FONT_DIR / "NotoSerifJP_Regular.otf",
    "gothic": FONT_DIR / "NotoSansJP_Regular.ttf",
    }
DEFAULT_FONT = "mincho"
APP_NAME = "Daily Etude"
MARGIN = 110
PAPER = (255, 255, 255)
INK = (40, 40, 40)
GRAY = (120, 120, 120)
RULE = (205, 215, 230)
HEADING_SIZE = 30
FOOTER_SIZE = 26
AUTHOR_SIZE = 26
MIN_AUTHOR_SIZE = 20
HEADING_GAP = 30
HORIZONTAL_TOP = 180
VERTICAL_TOP = 170


def author_label(author):
    if author:
        return "書いた人：" + author
    return ""


def footer_right(page_no, page_count):
    if page_count > 1:
        return APP_NAME + "　" + str(page_no) + "/" + str(page_count)
    return APP_NAME


def render_pages(text, length_mode, vertical, ruled, heading, info, author, font=DEFAULT_FONT):
    if font not in FONTS:
        raise ValueError(f"書体が正しくありません: {font}")
    layout = make_layout(text, length_mode, vertical)
    body_font = load_font(layout.font_size, font)
    heading_font = load_font(HEADING_SIZE, font)
    footer_font = load_font(FOOTER_SIZE, font)
    count = len(layout.pages)
    result = []
    for page_no, lines in enumerate(layout.pages, start=1):
        image = Image.new("RGB", (layout.width, layout.height), PAPER)
        draw = ImageDraw.Draw(image)
        draw_heading(draw, layout, heading, author, heading_font, font)
        draw_footer(draw, layout, info, footer_right(page_no, count), footer_font)
        if vertical:
            draw_vertical(image, draw, layout, lines, body_font, ruled)
        else:
            draw_horizontal(draw, layout, lines, body_font, ruled)
        result.append(to_png(image))
    return result


def load_font(size, font=DEFAULT_FONT):
    return ImageFont.truetype(str(FONTS[font]), size)


def draw_heading(draw, layout, heading, author, font, font_name):
    title = "○" + heading
    draw.text((MARGIN, 70), title, font=font, fill=INK)
    draw.line((MARGIN, 122, layout.width - MARGIN, 122), fill=GRAY, width=2)
    label = author_label(author)
    if not label:
        return
    room = layout.width - 2 * MARGIN - font.getlength(title) - HEADING_GAP
    size = AUTHOR_SIZE
    author_font = load_font(size, font_name)
    while author_font.getlength(label) > room and size > MIN_AUTHOR_SIZE:
        size -= 2
        author_font = load_font(size, font_name)
    baseline = 70 + font.getmetrics()[0]
    draw.text((layout.width - MARGIN, baseline), label, font=author_font, fill=GRAY, anchor="rs")


def draw_footer(draw, layout, left_text, right_text, font):
    y = layout.height - 110
    draw.text((MARGIN, y), left_text, font=font, fill=GRAY)
    draw.text((layout.width - MARGIN, y), right_text, font=font, fill=GRAY, anchor="ra")


def draw_horizontal(draw, layout, lines, font, ruled):
    size = layout.font_size
    step = size * 1.75
    if ruled:
        per_page = capacity(layout.width, layout.height, size, False)[1]
        for i in range(per_page):
            y = HORIZONTAL_TOP + i * step + size + size * 0.35
            draw.line((MARGIN, y, layout.width - MARGIN, y), fill=RULE, width=2)
    for i, line in enumerate(lines):
        draw.text((MARGIN, HORIZONTAL_TOP + i * step), line, font=font, fill=INK)


def draw_vertical(image, draw, layout, lines, font, ruled):
    size = layout.font_size
    column = size * 1.85
    right = layout.width - MARGIN
    if ruled:
        per_page = capacity(layout.width, layout.height, size, True)[1]
        for k in range(per_page + 1):
            x = right - k * column
            draw.line((x, VERTICAL_TOP - 10, x, layout.height - 160 + 10), fill=RULE, width=2)
    for i, line in enumerate(lines):
        x = right - (i + 1) * column + (column - size) / 2
        for j, ch in enumerate(line):
            center = (x + size / 2, VERTICAL_TOP + j * size + size / 2)
            if is_rotated(ch):
                paste_rotated(image, ch, font, size, center)
            else:
                draw.text(center, to_vertical(ch), font=font, fill=INK, anchor="mm")


def paste_rotated(image, ch, font, size, center):
    tile = Image.new("RGBA", (size * 2, size * 2), (0, 0, 0, 0))
    ImageDraw.Draw(tile).text((size, size), ch, font=font, fill=INK, anchor="mm")
    tile = tile.rotate(-90)
    image.paste(tile, (int(center[0] - size), int(center[1] - size)), tile)


def to_png(image):
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()