LENGTH_MODES = (140, 500, 800, 1000)


def count_chars(text):
    return sum(1 for ch in text if not ch.isspace())


def is_within_limit(text, mode):
    if mode not in LENGTH_MODES:
        raise ValueError(f"長さモードが正しくありません: {mode}")
    return count_chars(text) <= mode


def draw_length_mode(rng):
    return rng.choice(LENGTH_MODES)