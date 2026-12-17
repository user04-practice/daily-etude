PREVIEW_LIMIT = 60


def preview_text(text, limit=PREVIEW_LIMIT):
    joined = " ".join(line.strip() for line in text.splitlines() if line.strip())
    if len(joined) <= limit:
        return joined
    return joined[:limit] + "…"