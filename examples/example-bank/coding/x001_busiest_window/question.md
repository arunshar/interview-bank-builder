# x001: Busiest time window

**Kind:** coding. **Topic:** C02. **Round:** phone screen. **Mentions:** 1 (written for this example).

## Problem

A service logs the second at which each request arrived. Given the list of arrival times and a window length `k` in seconds, find the half-open window `[s, s + k)` that holds the most requests. Return the pair `(s, count)`. The start `s` must be one of the arrival times. A best window can always slide right to start at an arrival, so this loses nothing. When several such windows tie, return the smallest `s`.

## Examples

- `times = [1, 2, 3, 10, 11]`, `k = 3` gives `(1, 3)`, because the window `[1, 4)` holds 1, 2 and 3.
- `times = [5, 5, 6]`, `k = 1` gives `(5, 2)`, because two requests arrive at second 5.
- `times = []`, `k = 10` gives `(0, 0)`.

## Constraints

- `0 <= len(times) <= 200000`, and the times are integers that are not necessarily sorted.
- `1 <= k <= 10^9`.

## Variants

1. Return every window start that reaches the maximum count, in increasing order.
2. The times arrive one at a time as a stream in non-decreasing order. After each arrival, report how many requests fall in the last `k` seconds, ending at that arrival.

## Follow-ups

1. How does the answer change when the times are already sorted?
2. How would you answer the question for many different `k` values over the same log?

## Assumptions

- An empty list returns `(0, 0)`.
- Duplicate times count as separate requests.
