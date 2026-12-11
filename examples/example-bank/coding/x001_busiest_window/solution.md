# x001 solution: Busiest time window

**Clarifying questions:** Ask whether the window is half-open, whether the times are sorted, how ties break, and what an empty log returns.

**Brute force:** For each distinct arrival time `s`, count the arrivals in `[s, s + k)`. That costs $O(n^2)$ time.

**Optimal approach:** Sort the times, then slide two pointers. The left pointer is the window start, and the right pointer moves forward until it reaches the first time that is at least `start + k`. The count is `right - left`. Neither pointer moves backward, so the scan is linear after the sort.

**Why it is optimal:** A best window can always slide right until its left edge touches an arrival without losing any request, so only arrival times need checking. In the comparison model, the problem with `k = 1` answers element distinctness, because the best count is 1 exactly when all times differ. Element distinctness needs $\Omega(n \log n)$ comparisons, so no comparison-based method beats the sort. On integers with a small range $R$, a counting sort gives $O(n + R)$.

**Complexity:** The scan costs $O(n \log n)$ time for the sort plus $O(n)$, and $O(n)$ space for the sorted copy. With sorted input, it is $O(n)$ time.

**Variants:** For Variant 1, record the count at every distinct start and keep the starts that reach the peak. For Variant 2, keep a deque of times and pop from the front while the oldest time is at most `t - k`.

**Follow-ups:**

1. **Sorted input:** Skip the sort, and the whole solution runs in $O(n)$.
2. **Many k values:** For each start, the count is the number of times below `start + k`. Precompute the sorted array, then answer each `k` with one binary search per start, or sort the queries and sweep.

**Pitfalls:** Using a closed window `[s, s + k]` counts one extra request at the boundary. Skipping duplicate starts only saves work. The strict `>` comparison already keeps the earliest start on a tie, and a `>=` there reports a later start. Resetting the right pointer for each start turns the scan quadratic.

**How to say it in the interview:**

1. State the half-open window and the tie rule.
2. Say that a best window can start at an arrival.
3. Give the brute force and its cost.
4. Explain the two pointers and why they never move back.
5. State $O(n \log n)$ and trace `[1, 2, 3, 10, 11]` with `k = 3`.
