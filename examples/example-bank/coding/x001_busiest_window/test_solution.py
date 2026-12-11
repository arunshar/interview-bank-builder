import random
import time
import unittest

from solution import all_busiest_starts, busiest_window, trailing_counts


def brute(times, k):
    if not times:
        return 0, 0
    best = None
    for s in sorted(set(times)):
        c = sum(1 for t in times if s <= t < s + k)
        if best is None or c > best[1]:
            best = (s, c)
    return best


class TestBusiestWindow(unittest.TestCase):
    def test_examples(self):
        self.assertEqual(busiest_window([1, 2, 3, 10, 11], 3), (1, 3))
        self.assertEqual(busiest_window([5, 5, 6], 1), (5, 2))
        self.assertEqual(busiest_window([], 10), (0, 0))

    def test_half_open_boundary(self):
        self.assertEqual(busiest_window([0, 5, 10], 5), (0, 1))
        self.assertEqual(busiest_window([0, 4, 5], 5), (0, 2))

    def test_ties_pick_smallest_start(self):
        self.assertEqual(busiest_window([10, 11, 1, 2], 2), (1, 2))

    def test_unsorted_and_duplicates(self):
        self.assertEqual(busiest_window([9, 1, 1, 1, 9], 1), (1, 3))

    def test_bad_k(self):
        with self.assertRaises(ValueError):
            busiest_window([1], 0)

    def test_random_against_brute(self):
        rng = random.Random(7)
        for _ in range(400):
            times = [rng.randint(0, 30) for _ in range(rng.randint(0, 25))]
            k = rng.randint(1, 12)
            self.assertEqual(busiest_window(times, k), brute(times, k), (times, k))

    def test_large_input_is_fast(self):
        times = list(range(50_000))
        start = time.perf_counter()
        self.assertEqual(busiest_window(times, 1_000), (0, 1_000))
        self.assertLess(time.perf_counter() - start, 0.5, "the scan must be near-linear after the sort")


class TestVariants(unittest.TestCase):
    def test_all_starts(self):
        self.assertEqual(all_busiest_starts([1, 2, 10, 11], 2), [1, 10])
        self.assertEqual(all_busiest_starts([], 3), [])

    def test_trailing_counts(self):
        self.assertEqual(trailing_counts([1, 2, 3, 10], 3), [1, 2, 3, 1])
        self.assertEqual(trailing_counts([5, 5, 8], 3), [1, 2, 1])

    def test_variants_reject_bad_k(self):
        with self.assertRaises(ValueError):
            all_busiest_starts([1], 0)
        with self.assertRaises(ValueError):
            trailing_counts([1, 2], 0)


if __name__ == "__main__":
    unittest.main()
