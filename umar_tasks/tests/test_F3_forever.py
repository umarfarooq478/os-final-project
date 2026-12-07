import random
import unittest
from a20.contract import Contract
from a20.forever import forever_check, brute_forever
from a20.tasks import Task, utilisation_exact

PER = [2, 3, 4, 5, 6, 8, 10, 12, 24]


def rand_set(rnd):
    while True:
        n = rnd.randint(2, 4)
        Ts = [rnd.choice(PER) for _ in range(n)]
        Cs = [rnd.randint(1, T) for T in Ts]
        ts = [Task(c, T, rnd.randint(c, T), rnd.randrange(T), i) for i, (c, T) in enumerate(zip(Cs, Ts))]
        if utilisation_exact(ts) <= 1:
            return ts


class Forever(unittest.TestCase):
    def test_trivial_ok(self):
        r = forever_check([Task(1, 4, 4)], [Contract(0, 2)])
        self.assertTrue(r.decided and r.ok)

    def test_always_late(self):
        # C=2, D=2? make a task whose one job is always late behind a higher priority task
        ts = [Task(2, 3, 3, 0, 0), Task(1, 3, 3, 0, 1)]   # U=1, low task finishes at 3 = deadline: meets
        self.assertTrue(forever_check(ts, [Contract(0, 2), Contract(0, 2)]).ok)
        ts = [Task(2, 3, 3, 0, 0), Task(1, 3, 2, 0, 1)]   # low task finishes at 3 > D=2: always misses
        r = forever_check(ts, [Contract(0, 2), Contract(1, 2)])
        self.assertFalse(r.ok)
        self.assertEqual(r.per_task, [True, False])

    def test_u_over_one_not_applicable(self):
        r = forever_check([Task(3, 4, 4, 0, 0), Task(2, 4, 4, 0, 1)], [Contract(0, 2)] * 2)
        self.assertFalse(r.decided)

    def test_matches_brute_force(self):
        rnd = random.Random(5)
        for _ in range(150):
            ts = rand_set(rnd)
            cs = []
            for _ in ts:
                k = rnd.randint(2, 7)
                cs.append(Contract(rnd.randint(0, k - 1), k))
            r = forever_check(ts, cs)
            self.assertTrue(r.decided)
            self.assertTrue(r.periodic_consistent)
            self.assertEqual(r.per_task, brute_forever(ts, cs), (ts, cs))


if __name__ == "__main__":
    unittest.main()
