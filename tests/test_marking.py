from dailyetude.domain.marking import merge_spans, split_by_spans


def test_merge_sorts_spans():
    assert merge_spans([(4, 5), (0, 1)]) == [(0, 1), (4, 5)]


def test_merge_joins_overlapping_spans():
    assert merge_spans([(0, 3), (2, 5)]) == [(0, 5)]


def test_merge_joins_touching_spans():
    assert merge_spans([(0, 2), (2, 4)]) == [(0, 4)]


def test_merge_drops_empty_spans():
    assert merge_spans([(3, 3)]) == []


def test_split_without_spans_is_one_plain_segment():
    assert split_by_spans("あいう", []) == [("あいう", False)]


def test_split_marks_middle():
    assert split_by_spans("あいう", [(1, 2)]) == [("あ", False), ("い", True), ("う", False)]


def test_split_marks_start_and_end():
    assert split_by_spans("あいう", [(0, 1), (2, 3)]) == [
        ("あ", True),
        ("い", False),
        ("う", True),
    ]


def test_split_of_empty_body_is_empty():
    assert split_by_spans("", []) == []