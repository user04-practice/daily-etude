SEPARATOR = "――――――"


def export_text(items):
    blocks = [
        f"{title}\n{date}（{length_mode}字以内・{char_count}字）\n\n{body}"
        for title, date, length_mode, char_count, body in items
    ]
    return f"\n\n{SEPARATOR}\n\n".join(blocks) + "\n"