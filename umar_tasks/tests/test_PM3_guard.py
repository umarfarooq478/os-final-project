import unittest
from a20.contract import Contract
from a20.mechanism import run_mechanism
from a20.tasks import Task

# tau0 = (C2, T4, D4) high priority, contract (0,4): no misses allowed.
# tau1 = (C3, T6, D6) target, plain FP outcomes XMXMXM...; request (2,4)->(1,4) at job 3 (history XMX).
TS = [Task(2, 4, 4, 0, 0), Task(3, 6, 6, 0, 1)]
OTHERS = {0: Contract(0, 4)}


class PM3(unittest.TestCase):
    def test_guard_on_protects_other_task(self):
        r = run_mechanism(TS, 1, Contract(2, 4), Contract(1, 4), 3, others=OTHERS, guard=True)
        print(f"\n[PM3 guard ON ] boosted {r.boosted[:4]}.. refused {r.refused[:4]}.. committed={r.committed} "
              f"others' violations {r.others_violations} (without mechanism {r.others_violations_base}), others hurt {len(r.others_hurt)}")
        # boosting job 3 or other odd jobs is harmless (they meet anyway); the harmful boost of job 4 is refused
        self.assertIn(4, r.refused)
        self.assertNotIn(4, r.boosted)
        self.assertEqual(r.others_violations, 0)
        self.assertEqual(r.others_hurt, [])
        self.assertFalse(r.committed)      # the commit is delayed (here: never, within the horizon)

    def test_guard_off_breaks_other_task(self):
        r = run_mechanism(TS, 1, Contract(2, 4), Contract(1, 4), 3, others=OTHERS, guard=False)
        print(f"[PM3 guard OFF] boosted {r.boosted} committed={r.committed} mode={r.mode} delay={r.delay} "
              f"others' violations {r.others_violations} (without mechanism {r.others_violations_base}), others hurt {r.others_hurt}")
        self.assertTrue(r.committed)
        self.assertEqual(r.delay, 3)
        self.assertGreater(r.others_violations, 0)
        self.assertEqual(r.others_violations_base, 0)
        self.assertGreater(len(r.others_hurt), 0)


if __name__ == "__main__":
    unittest.main()
