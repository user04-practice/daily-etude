from .length import count_chars

MAX_OWN_DRAFTS = 5
MAX_DRAFT_LENGTH = 10000


def can_start_new_draft(own_draft_count):
    return own_draft_count < MAX_OWN_DRAFTS


def can_redraw(body):
    return count_chars(body) == 0


def is_storable(body):
    return len(body) <= MAX_DRAFT_LENGTH


def encode_genres(genre_ids):
    return ",".join(genre_ids)


def decode_genres(text):
    if not text:
        return None
    return text.split(",")