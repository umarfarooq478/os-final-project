"""B2 tests: History class, closed forms vs brute force, Theorem 1, sandwich."""
import itertools
import random
import unittest

from a20.history import (History, d_bruteforce, d_opt, d_rob, safe_bruteforce,
                         safe_optimistic, safe_robust, safe_under_mu, crossing_ok)
from a20.contract import Contract, satisfies


class HistoryBasics(unittest.TestCase):
    def test_vectors(self):
        h = History("MXX")
        self.assertEqual(h.misses_last(0), 0)
        self.assertEqual(h.misses_last(1), 1)
        self.assertEqual(h.misses_last(3), 2)
        self.assertEqual(h.trailing_met(), 0)
        self.assertEqual(History("XMMM").trailing_met(), 3)
        self.assertEqual(History("MMM").trailing_met(), 3)
        self.assertEqual(History("MXMX").as_string(), "MXMX")

    def test_maxlen(self):
        h = History("", maxlen=3)
        for o in "MXXMX":
            h.push(o)
        self.assertEqual(h.as_string(), "XMX")
        self.assertEqual(len(h), 3)

    def test_errors(self):
        with self.assertRaises(ValueError):
            History("MQ")
        with self.assertRaises(ValueError):
            History("MX").misses_last(3)
        with self.assertRaises(ValueError):
            safe_optimistic("M", 1, 4)  # history too short (A4)

    def test_random_vs_string(self):
        rnd = random.Random(1)
        for _ in range(500):
            s = "".join(rnd.choice("MX") for _ in range(rnd.randint(0, 20)))
            h = History(s)
            for r in range(len(s) + 1):
                self.assertEqual(h.misses_last(r), s[len(s) - r:].count("X") if r else 0)
            self.assertEqual(h.trailing_met(), len(s) - len(s.rstrip("M")))


class RunningExample(unittest.TestCase):
    def test_example(self):  # history MXX, (2,4) -> (1,4)
        self.assertFalse(safe_optimistic("MXX", 1, 4))
        self.assertFalse(safe_robust("MXX", 1, 4))
        self.assertEqual(d_opt("MXX", 1, 4), 2)
        self.assertEqual(d_rob("MXX", 1, 4), 3)
        self.assertEqual(d_bruteforce("MXX", 1, 4, "optimistic"), 2)
        self.assertEqual(d_bruteforce("MXX", 1, 4, "robust"), 3)

    def test_a_zero(self):  # a'=0: robust needs last k'-1 all M, same as optimistic
        self.assertTrue(safe_robust("MMM", 0, 4))
        self.assertFalse(safe_robust("MXM", 0, 4))
        self.assertEqual(d_rob("XMM", 0, 4), 1)


class ExhaustiveVsBruteForce(unittest.TestCase):
    def test_exhaustive(self):
        n = bad = 0
        for k in range(2, 7):
            for a in range(0, k):
                for hl in range(k - 1, k + 3):
                    for h in map("".join, itertools.product("MX", repeat=hl)):
                        n += 1
                        c = []
                        c.append(safe_optimistic(h, a, k) == safe_bruteforce(h, a, k, "optimistic"))
                        c.append(safe_robust(h, a, k) == safe_bruteforce(h, a, k, "robust"))
                        c.append(d_opt(h, a, k) == d_bruteforce(h, a, k, "optimistic"))
                        c.append(d_rob(h, a, k) == d_bruteforce(h, a, k, "robust"))
                        c.append(d_opt(h, a, k) <= d_rob(h, a, k))
                        c.append((not safe_robust(h, a, k)) or safe_optimistic(h, a, k))
                        # safe iff delay 0
                        c.append(safe_optimistic(h, a, k) == (d_opt(h, a, k) == 0))
                        c.append(safe_robust(h, a, k) == (d_rob(h, a, k) == 0))
                        if not all(c):
                            bad += 1
        print(f"\n[B2 exhaustive] k=2..6, all a, history lengths k-1..k+2: cases={n} mismatches={bad}")
        self.assertEqual(bad, 0)

    def test_filtered_by_old_contract(self):
        """Histories that satisfy some old contract (a,k), k>=k'-1 outcomes checked.
        Counts cases where old-contract filter is applied; closed forms must still agree."""
        n = bad = 0
        for k2 in range(2, 7):
            for a2 in range(0, k2):
                for hl in range(k2 - 1, k2 + 3):
                    for h in map("".join, itertools.product("MX", repeat=hl)):
                        for k in range(2, 7):
                            if len(h) < k:
                                continue
                            for a in range(0, k):
                                if not satisfies(h, Contract(a, k)):
                                    continue
                                n += 1
                                if safe_optimistic(h, a2, k2) != safe_bruteforce(h, a2, k2, "optimistic") \
                                        or safe_robust(h, a2, k2) != safe_bruteforce(h, a2, k2, "robust"):
                                    bad += 1
        print(f"[B2 old-contract-filtered] (history, old contract, new contract) triples: cases={n} mismatches={bad}")
        self.assertEqual(bad, 0)


class Theorem1(unittest.TestCase):
    def test_random_futures(self):
        """safe_under_mu with mu(t) = max misses in first t+1 of a given allowed-future set
        must equal brute-force crossing_ok over that set."""
        rnd = random.Random(7)
        n = bad = 0
        for _ in range(3000):
            k2 = rnd.randint(2, 7)
            a2 = rnd.randint(0, k2 - 1)
            h = "".join(rnd.choice("MX") for _ in range(rnd.randint(k2 - 1, k2 + 3)))
            fs = ["".join(rnd.choice("MX") for _ in range(k2 - 1)) for _ in range(rnd.randint(1, 5))]
            mu = [max(f[:t + 1].count("X") for f in fs) for t in range(k2 - 1)]
            n += 1
            if safe_under_mu(h, a2, k2, mu) != all(crossing_ok(h, f, a2, k2) for f in fs):
                bad += 1
        print(f"[B2 theorem 1] random future sets: cases={n} mismatches={bad}")
        self.assertEqual(bad, 0)


if __name__ == "__main__":
    unittest.main()
