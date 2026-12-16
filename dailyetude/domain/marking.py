def merge_spans(spans):
    merged = []
    for start, end in sorted(spans):
        if start >= end:
            continue
        if merged and start <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], end))
        else:
            merged.append((start, end))
    return merged


def split_by_spans(body, spans):
    segments = []
    position = 0
    for start, end in merge_spans(spans):
        if position < start:
            segments.append((body[position:start], False))
        segments.append((body[start:end], True))
        position = end
    if position < len(body):
        segments.append((body[position:], False))
    return segments