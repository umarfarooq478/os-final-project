import unittest
from a20.contract import Contract, satisfies
from a20.scenarios import violations, build_scenario, count_rejections
from a20.tasks import generate_person1_style, generate_taskset


class C4(unittest.TestCase):
    def test_violations_by_hand(self):
        # "MXXMM", (1,4). Windows of 4 end at index 3 and 4 (0-based).
        #   end 3: M X X M -> 2 misses > 1 -> violation
        #   end 4: X X M M -> 2 misses > 1 -> violation
        self.assertEqual(violations("MXXMM", Contract(1, 4)), [3, 4])
        # "MXMMXMM", (1,4): end3 MXMM=1 ok; end4 XMMX=2 viol; end5 MMXM=1 ok; end6 MXMM=1 ok
        self.assertEqual(violations("MXMMXMM", Contract(1, 4)), [4])
        self.assertEqual(violations("MXMMXMM", Contract(1, 4), start_index=5), [])
        self.assertEqual(violations("XX", Contract(1, 4)), [])        # no full window
        self.assertEqual(violations("XXX", Contract(0, 1)), [0, 1, 2])

    def test_override(self):
        sc, why = build_scenario([], 0, Contract(2, 4), Contract(1, 4), 0,
                                 history_override="MXX", future_override="MM")
        self.assertIsNone(why)
        self.assertEqual(sc.history, "MXX")
        self.assertEqual(sc.future, "MM")
        sc, why = build_scenario([], 0, Contract(2, 4), Contract(1, 4), 0, history_override="MMM")
        self.assertEqual(why, "trivially_safe")
        sc, why = build_scenario([], 0, Contract(2, 4), Contract(1, 4), 0, history_override="MM")
        self.assertEqual(why, "too_short")
        sc, why = build_scenario([], 0, Contract(1, 4), Contract(1, 4), 0, history_override="XXXX")
        self.assertEqual(why, "old_violated")

    def test_built_scenarios_valid_and_counts(self):
        old, new = Contract(2, 6), Contract(1, 4)
        kept, rej = count_rejections(lambda s: generate_person1_style(s)[0], old, new, range(200), task_index=1)
        print(f"\n[C4] 200 seeds, old {old} -> new {new}: kept {len(kept)}, rejected {rej}")
        self.assertGreater(len(kept), 0)
        self.assertEqual(len(kept) + sum(rej.values()), 200)
        for sc in kept:
            self.assertTrue(len(sc.history) >= new.k - 1)
            if len(sc.history) >= old.k:
                self.assertTrue(satisfies(sc.history, old))
            self.assertIn("X", sc.history[-(new.k - 1):])
            # same seed -> same scenario
        a, _ = build_scenario(kept[0].tasks, 1, old, new, kept[0].seed)
        self.assertEqual(a.history, kept[0].history)


if __name__ == "__main__":
    unittest.main()
