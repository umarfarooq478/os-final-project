import random
import unittest
from a20.tasks import Task, generate_person1_style, hyperperiod
from a20.engine import simulate
from tests import reference_person1 as ref


class Exact(unittest.TestCase):
    def test_guide1_example(self):
        ts = [Task(1, 4, 4, 0, 0), Task(2, 6, 6, 0, 1), Task(3, 12, 12, 0, 2)]
        r = simulate(ts, 24)
        for i in range(3):
            self.assertNotIn("X", r.outcomes(i))
        self.assertEqual(r.max_response(2), 10)

    def test_job_continue(self):
        # C=3,T=4,D=2 violates C<=D in Task; build via a looser task for this test
        class T_:  # minimal duck type
            C, T, D, offset, priority = 3, 4, 2, 0, 0
        r = simulate([T_()], 12)
        self.assertEqual(r.outcomes(0), "XXX")
        for j in r.jobs:
            self.assertEqual(j.finish, j.release + 3)

    def test_idle(self):
        r = simulate([Task(1, 4, 4)], 12)
        self.assertEqual([t for t in r.idle_ticks_strict()], [1, 2, 3, 5, 6, 7, 9, 10, 11])
        self.assertEqual(r.idle_instants(), list(range(12)))  # job done within its tick: no carried work at any tick

    def test_deterministic(self):
        ts, _ = generate_person1_style(5)
        a, b = simulate(ts, 100), simulate(ts, 100)
        self.assertEqual([j.finish for j in a.jobs], [j.finish for j in b.jobs])


class CrossCheck(unittest.TestCase):
    def test_vs_person1(self):
        rnd = random.Random(2026)
        n = bad = ov_n = idle_bad = 0
        for s in range(300):
            ts, _ = generate_person1_style(s)
            hp = hyperperiod(ts)
            hor = 40 * hp
            tup = [(t.C, t.D, t.T) for t in ts]
            offs = [t.offset for t in ts]
            for with_ov in (False, True):
                ov = None
                if with_ov:
                    j = rnd.randrange(len(ts))
                    lo = rnd.randint(0, 20)
                    ov = (j, lo, lo + rnd.randint(1, 20), rnd.randint(1, 4))
                    ov_n += 1
                et = None if ov is None else (lambda i, k, rel, ov=ov, ts=ts:
                                              ts[i].C + ov[3] if (i == ov[0] and ov[1] <= rel < ov[2]) else ts[i].C)
                mine = simulate(ts, hor, exec_time=et)
                res, W, idle, _ = ref.simulate(tup, offs, hor, overload=ov)
                n += 1
                for i in range(len(ts)):
                    a = mine.outcomes(i)
                    b = "".join(res[i])
                    if a != b:
                        bad += 1
                        print("MISMATCH", s, with_ov, i, a[:40], b[:40])
                if mine.pending_at != W or [r is None for r in mine.ran] != idle:
                    idle_bad += 1
        print(f"\n[C2 cross-check] runs={n} (with overload {ov_n}) outcome mismatches={bad} pending/idle-tick mismatches={idle_bad}")
        self.assertEqual(bad, 0)
        self.assertEqual(idle_bad, 0)


if __name__ == "__main__":
    unittest.main()
