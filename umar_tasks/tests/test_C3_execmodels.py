import unittest
from a20.tasks import Task, generate_person1_style
from a20.engine import simulate
from a20.execmodels import ExactWCET, RandomBelowWCET, inject_overload

TS = [Task(1, 4, 4, 0, 0), Task(2, 6, 6, 0, 1), Task(3, 12, 12, 0, 2)]


def sig(run):
    return [(j.task, j.index, j.finish) for j in run.jobs]


class C3(unittest.TestCase):
    def test_exact_equals_default(self):
        for s in range(100):
            ts, _ = generate_person1_style(s)
            self.assertEqual(sig(simulate(ts, 200)), sig(simulate(ts, 200, exec_time=ExactWCET(ts))))

    def test_random_reproducible_and_bounds(self):
        m1, m2 = RandomBelowWCET(TS, seed=5), RandomBelowWCET(TS, seed=5)
        for i in range(3):
            for k in range(200):
                v = m1(i, k, 0)
                self.assertEqual(v, m2(i, k, 0))
                self.assertTrue(1 <= v <= TS[i].C)
        self.assertEqual(sig(simulate(TS, 120, exec_time=m1)), sig(simulate(TS, 120, exec_time=m2)))
        # order independence
        self.assertEqual(m1(2, 7, 0), RandomBelowWCET(TS, seed=5)(2, 7, 0))
        self.assertNotEqual([m1(2, k, 0) for k in range(50)], [RandomBelowWCET(TS, seed=6)(2, k, 0) for k in range(50)])

    def test_overrun_only_when_requested(self):
        m = RandomBelowWCET(TS, seed=1, p_overrun=0.5, overrun_frac=0.5)
        self.assertTrue(any(m(2, k, 0) > 3 for k in range(100)))
        self.assertTrue(any(m(2, k, 0) == 3 + 2 for k in range(100)))  # C + ceil(0.5*3)

    def test_overload_semantics(self):
        m = inject_overload(ExactWCET(TS), 0, 4, 12, 2)
        self.assertEqual([m(0, k, 4 * k) for k in range(5)], [1, 3, 3, 1, 1])
        self.assertEqual(m(1, 0, 6), 2)

    def test_overload_creates_misses_then_drains(self):
        m = inject_overload(ExactWCET(TS), 0, 0, 12, 2)
        r = simulate(TS, 240, exec_time=m)
        xs = [j for j in r.jobs if j.outcome == "X"]
        self.assertGreaterEqual(len(xs), 1)
        last = max(j.finish for j in xs)
        print(f"\n[C3] overload task0 released in [0,12) extra 2: {len(xs)} X jobs, "
              f"last missed job finishes at tick {last} (= {last - 12} ticks after the window ends); no X after")
        self.assertEqual(last, 30)
        self.assertTrue(all(j.outcome == "M" for j in r.jobs if j.release >= 24 and j.finish is not None))
        self.assertEqual(simulate(TS, 240).outcomes(0), "M" * 60)

    def test_stacked_overloads(self):
        m = inject_overload(inject_overload(ExactWCET(TS), 0, 0, 4, 1), 0, 0, 4, 2)
        self.assertEqual(m(0, 0, 0), 4)


if __name__ == "__main__":
    unittest.main()
