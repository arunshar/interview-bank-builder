# x001 AI review answers

**Bug 1:** In `busiest_window`, the inner loop uses `<= start + k`, so the window is closed. For `[0, 5, 10]` with `k = 5`, it returns `(5, 2)` as written, or `(0, 2)` once Bug 2 is fixed, where the right answer is `(0, 1)`. The test `test_half_open_boundary` catches it. The fix is `ordered[right] < start + k`. Assistants often write `<=` when a statement says "within k seconds" without stressing the open end.

**Bug 2:** The comparison `>= best_count` replaces the best window on a tie, so a later start wins. For `[10, 11, 1, 2]` with `k = 2`, it returns `(10, 2)` where the right answer is `(1, 2)`. The test `test_ties_pick_smallest_start` catches it. The fix is a strict `>`. A habitual `>=` in an argmax loop is a common assistant slip.

**Bug 3:** The right pointer restarts at `left` for every start, so the scan costs $O(n \cdot w)$, where `w` is the number of requests in a window. On 50,000 evenly spaced times with `k = 1,000`, that is about 50 million steps. Once Bugs 1 and 2 are fixed, `test_large_input_is_fast` fails its 0.5 second budget. The fix keeps `right` from the previous start with `right = max(right, left)`. Assistants often write the obvious nested loop and still claim $O(n \log n)$.

**Scoring:** Count the bugs found out of 3, subtract one for each false alarm, and give credit for a failing test written before each fix.
