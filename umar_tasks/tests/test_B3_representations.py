import itertools
import unittest
from a20.history import safe_optimistic, safe_robust, History
from a20.representations import *


def histories(n_min, n_max):
    for n in range(n_min, n_max + 1):
        for h in map("".join, itertools.product("MX", repeat=n)):
            yield h


class Reps(unittest.TestCase):
    def test_bitmask_yes(self):
        bad = n = 0
        for k2 in range(2, 8):
            for a2 in range(k2):
                for h in histories(k2 - 1, k2 + 3):
                    st = bitmask_state(h, k2 - 1)
                    for rule, f in (("optimistic", safe_optimistic), ("robust", safe_robust)):
                        n += 1
                        bad += decide_from_bitmask(st, a2, k2, rule) != f(h, a2, k2)
        print(f"\n[B3 bitmask] cases={n} mismatches={bad}")
        self.assertEqual(bad, 0)

    def test_ring_equals_bitmask(self):
        for h in histories(3, 9):
            buf, cnt = ring_state(h, 5)
            self.assertEqual(buf, bitmask_state(h, 5))
            self.assertEqual(cnt, buf.count("X"))

    def test_counter_robust_yes_all_a(self):
        bad = n = 0
        for k2 in range(2, 8):
            for a2 in range(k2):
                for h in histories(k2 - 1, k2 + 3):
                    n += 1
                    bad += decide_robust_from_counter(since_last_miss(h), a2, k2) != safe_robust(h, a2, k2)
        print(f"[B3 jobs-since-last-miss, robust, every a'] cases={n} mismatches={bad}")
        self.assertEqual(bad, 0)

    def test_counter_optimistic_no(self):
        # same counter value, different optimistic answer under (1,4)
        h1, h2 = "XXM", "MXM"
        self.assertEqual(since_last_miss(h1), since_last_miss(h2))
        self.assertEqual(job_class(h1, 3), job_class(h2, 3))
        self.assertFalse(safe_optimistic(h1, 1, 4))   # m_3 = 2 > 1
        self.assertTrue(safe_optimistic(h2, 1, 4))    # m_3 = 1 <= 1

    def test_optimistic_no_counterexample_exists_for_every_counter_value(self):
        # for each (a',k') with a'>=1 and k'>=3 the counter alone fails: find a pair
        for k2 in range(3, 8):
            for a2 in range(1, k2 - 1):
                found = False
                by = {}
                for h in histories(k2 - 1, k2 - 1):
                    by.setdefault(since_last_miss(h), set()).add(safe_optimistic(h, a2, k2))
                self.assertTrue(any(len(v) == 2 for v in by.values()), (a2, k2))

    def test_dbp_no(self):
        # distance computed for (2,4); question asked for (1,6) (needs m_5). Note: for the
        # same-window switch (2,4)->(1,4) the distance happens to suffice on length-3 histories.
        pairs = []
        hs = list(histories(5, 5))
        for h1, h2 in itertools.combinations(hs, 2):
            if dbp_distance(h1, 2, 4) == dbp_distance(h2, 2, 4) and \
               safe_optimistic(h1, 1, 6) != safe_optimistic(h2, 1, 6):
                pairs.append((h1, h2))
        print(f"[B3 DBP (2,4) -> (1,6)] indistinguishable-but-different pairs among length-5 histories: {len(pairs)}; e.g. {pairs[0]}")
        self.assertTrue(pairs)
        h1, h2 = pairs[0]
        self.assertEqual(dbp_distance(h1, 2, 4), dbp_distance(h2, 2, 4))

    def test_dbp_same_contract_is_fine(self):
        # sanity: for its own contract the distance does say whether one more miss is OK
        self.assertEqual(dbp_distance("MMM", 2, 4), 3)


if __name__ == "__main__":
    unittest.main()
