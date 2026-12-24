from dailyetude.domain.drafts import (
    can_redraw,
    can_start_new_draft,
    decode_genres,
    encode_genres,
    is_storable,
    usable_genres,
)


def test_can_start_new_draft_with_4_drafts():
    assert can_start_new_draft(4) is True


def test_cannot_start_new_draft_with_5_drafts():
    assert can_start_new_draft(5) is False


def test_can_redraw_empty_body():
    assert can_redraw("") is True


def test_can_redraw_body_with_only_spaces():
    assert can_redraw(" \n\u3000") is True


def test_cannot_redraw_after_writing():
    assert can_redraw("あ") is False


def test_genres_round_trip():
    assert decode_genres(encode_genres(["time", "food"])) == ["time", "food"]


def test_empty_genres_mean_all_genres():
    assert decode_genres("") is None
    assert decode_genres(None) is None


def test_body_up_to_10000_chars_is_storable():
    assert is_storable("あ" * 10000) is True


def test_body_over_10000_chars_is_not_storable():
    assert is_storable("あ" * 10001) is False


def test_usable_genres_drops_removed_genre():
    assert usable_genres(["time", "everyday"], {"time", "food"}, 1) == ["time"]


def test_usable_genres_uses_all_when_too_few_remain():
    assert usable_genres(["time", "everyday"], {"time", "food"}, 2) is None


def test_usable_genres_keeps_all_genres_choice():
    assert usable_genres(None, {"time"}, 1) is None