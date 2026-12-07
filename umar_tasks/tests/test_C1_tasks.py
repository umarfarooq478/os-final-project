import unittest
from a20.tasks import *


class C1(unittest.TestCase):
    def test_basic(self):
        ts = [Task(1, 4, 4), Task(2, 6, 6), Task(3, 12, 12)]
        self.assertEqual(hyperperiod(ts), 12)
        self.assertAlmostEqual(utilisation(ts), 0.25 + 1 / 3 + 0.25)
        with self.assertRaises(ValueError):
            Task(5, 4, 4)
        with self.assertRaises(ValueError):
            Task(1, 4, 5)

    def test_determinism(self):
        self.assertEqual(generate_taskset(4, 0.7, 3), generate_taskset(4, 0.7, 3))
        self.assertEqual(generate_person1_style(9), generate_person1_style(9))
        self.assertNotEqual(generate_taskset(4, 0.7, 3), generate_taskset(4, 0.7, 4))

    def test_generate_taskset_1000(self):
        tot = 0.0
        for seed in range(1000):
            ts, u = generate_taskset(1 + seed % 5, 0.5 + 0.4 * (seed % 3) / 2, seed)
            self.assertLessEqual(u, 1 + 1e-12)
            for i, t in enumerate(ts):
                self.assertTrue(t.D <= t.T and t.C >= 1 and 0 <= t.offset < t.T and t.priority == i)
            self.assertEqual([t.T for t in ts], sorted(t.T for t in ts))
        # mean actual U vs target (fixed n=4, target 0.7)
        us = [generate_taskset(4, 0.7, s)[1] for s in range(1000)]
        mean = sum(us) / len(us)
        print(f"\n[C1] mean actual U for target 0.7 over 1000 sets: {mean:.3f}")
        self.assertLess(abs(mean - 0.7), 0.05)
        m = sum(generate_taskset(4, 0.9, s)[1] for s in range(1000)) / 1000
        print(f"[C1] target 0.9: mean actual U {m:.3f}")
        self.assertLess(abs(m - 0.9), 0.05)
        # Low targets with many short-period tasks are floored by C >= 1 (sum of 1/T): known limit
        m = sum(generate_taskset(4, 0.5, s)[1] for s in range(1000)) / 1000
        print(f"[C1] target 0.5, n=4 (floored by C>=1): mean actual U {m:.3f}")
        self.assertGreaterEqual(m, 0.5 - 0.02)
        self.assertLess(m, 0.5 + 0.10)

    def test_person1_style(self):
        for seed in range(1000):
            ts, u = generate_person1_style(seed)
            self.assertTrue(2 <= len(ts) <= 4)
            self.assertLessEqual(u, 1 + 1e-12)
            for i, t in enumerate(ts):
                self.assertTrue(t.C <= t.D <= t.T and t.T in PERSON1_PERIODS and t.priority == i)


if __name__ == "__main__":
    unittest.main()
