from .length import count_chars

MAX_OWN_DRAFTS = 5


def can_start_new_draft(own_draft_count):
    return own_draft_count < MAX_OWN_DRAFTS


def can_redraw(body):
    return count_chars(body) == 0


def encode_genres(genre_ids):
    return ",".join(genre_ids)


def decode_genres(text):
    if not text:
        return None
    return text.split(",")