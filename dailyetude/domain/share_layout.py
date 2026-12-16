from dataclasses import dataclass

NO_START = set("、。」』）？！ー…")
SENTENCE_ENDS = ("。", "」", "！", "？")
VERTICAL_FORMS = {
    "、": "︑", "。": "︒", "「": "﹁", "」": "﹂", "『": "﹃", "』": "﹄",
    "（": "︵", "）": "︶", "…": "︙", "―": "︱",
}
ROTATED = set("ー〜～")

MAX_PAGES = 4
MIN_FONT_SIZE = 20
FONT_STEP = 2
MARGIN = 110
SIZES = {140: (1080, 1080, 44), 500: (1080, 1350, 28), 800: (1080, 1350, 28), 1000: (1080, 1350, 28)}


@dataclass
class Layout:
    width: int
    height: int
    font_size: int
    vertical: bool
    pages: list


def wrap_lines(text, per_line):
    lines = []
    for paragraph in text.split("\n"):
        current = ""
        for ch in paragraph:
            if len(current) >= per_line and ch not in NO_START:
                lines.append(current)
                current = ""
            current += ch
        lines.append(current)
    return lines


def split_pages(lines, per_page):
    total = len(lines)
    count = -(-total // per_page) if total else 1
    pages = []
    start = 0
    for left in range(count, 1, -1):
        rest = total - start
        target = start + -(-rest // left)
        cut = target
        for k in range(target, max(start, target - 6), -1):
            if lines[k - 1].endswith(SENTENCE_ENDS) and total - k <= (left - 1) * per_page:
                cut = k
                break
        pages.append(lines[start:cut])
        start = cut
    pages.append(lines[start:])
    return pages


def capacity(width, height, size, vertical):
    if vertical:
        per_line = (height - 330) // size
        per_page = (width - 2 * MARGIN) // int(size * 1.85)
    else:
        per_line = (width - 2 * MARGIN) // size
        per_page = (height - 350) // int(size * 1.75)
    return per_line, per_page


def make_layout(text, length_mode, vertical):
    width, height, size = SIZES[length_mode]
    while True:
        per_line, per_page = capacity(width, height, size, vertical)
        pages = split_pages(wrap_lines(text, per_line), per_page)
        if len(pages) <= MAX_PAGES or size - FONT_STEP < MIN_FONT_SIZE:
            return Layout(width, height, size, vertical, pages)
        size -= FONT_STEP


def to_vertical(ch):
    return VERTICAL_FORMS.get(ch, ch)


def is_rotated(ch):
    return ch in ROTATED