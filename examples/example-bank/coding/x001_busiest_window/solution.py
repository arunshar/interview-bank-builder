"""x001: Busiest time window (reference solution)."""
from __future__ import annotations

from collections import deque
from typing import Iterable


def busiest_window(times: list[int], k: int) -> tuple[int, int]:
    """Return (start, count) of the half-open window [start, start + k) with the most requests."""
    if k <= 0:
        raise ValueError("k must be positive")
    if not times:
        return 0, 0
    ordered = sorted(times)
    best_start, best_count = ordered[0], 0
    right = 0
    for left, start in enumerate(ordered):
        if left > 0 and ordered[left - 1] == start:
            continue  # the same start was already measured
        right = max(right, left)
        while right < len(ordered) and ordered[right] < start + k:
            right += 1
        if right - left > best_count:
            best_start, best_count = start, right - left
    return best_start, best_count


def all_busiest_starts(times: list[int], k: int) -> list[int]:
    """Variant 1: every window start (an arrival time) that reaches the maximum count."""
    if k <= 0:
        raise ValueError("k must be positive")
    if not times:
        return []
    ordered = sorted(times)
    counts: list[tuple[int, int]] = []
    right = 0
    for left, start in enumerate(ordered):
        if left > 0 and ordered[left - 1] == start:
            continue
        right = max(right, left)
        while right < len(ordered) and ordered[right] < start + k:
            right += 1
        counts.append((start, right - left))
    peak = max(c for _, c in counts)
    return [s for s, c in counts if c == peak]


def trailing_counts(stream: Iterable[int], k: int) -> list[int]:
    """Variant 2: after each arrival t, the number of arrivals in (t - k, t]."""
    if k <= 0:
        raise ValueError("k must be positive")
    window: deque[int] = deque()
    out = []
    for t in stream:
        window.append(t)
        while window[0] <= t - k:
            window.popleft()
        out.append(len(window))
    return out
