import random
import unittest
from a20.contract import Contract
from a20.history import d_opt, d_rob
from a20.policies import *
from a20.policies import sequence
from a20.scenarios import build_scenario
from a20.tasks import generate_person1_style


class C5(unittest.TestCase):
    def test_running_example(self):
        sc, why = build_scenario([], 0, Contract(2, 4), Contract(1, 4), 0, history_override="MXX", future_override="M" * 12)
        self.assertIsNone(why)
        r = run_all(sc)
        self.assertEqual(r["formula_opt"].delay, 2)
        self.assertEqual(r["formula_rob"].delay, 3)
        self.assertEqual(r["wait_k"].delay, 4)
        self.assertEqual(r["reset_history"].delay, 0)
        self.assertGreaterEqual(r["reset_history"].violations, 1)
        self.assertTrue(2 <= r["oracle"].delay <= 3)
        self.assertEqual(r["oracle"].delay, 2)   # all-M future: the optimistic bound is reachable
        self.assertEqual(r["formula_opt"].violations, 0)
        self.assertEqual(r["formula_rob"].violations, 0)
        self.assertTrue(r["formula_opt"].opt_assumption_held)
        print("\n[C5 running example] delays:", {k: v.delay for k, v in r.items()},
              "reset hidden violations:", r["reset_history"].violations)

    def test_hidden_violation_when_future_misses(self):
        # history MXX, (2,4)->(1,4), future MMMXXMMM... : seq = MXXMMMXXMMM...
        # formula_opt commits at c=5 (m_3(MXXMM)=1). First 3 new jobs = M X X -> assumption fails,
        # window ending at index 7 is MMXX... wait: seq[4:8] = M M X X -> 2 misses > 1 -> violation.
        sc, _ = build_scenario([], 0, Contract(2, 4), Contract(1, 4), 0, history_override="MXX",
                               future_override="MMMXXMMMMMMM")
        r = run_all(sc)
        fo = r["formula_opt"]
        self.assertEqual(fo.delay, 2)
        self.assertFalse(fo.opt_assumption_held)
        self.assertGreater(fo.violations, 0)
        # robust commits at c=6 (last 3 outcomes MMM). The new jobs X X M M themselves have 2 misses in
        # their first k'-window, so the robust assumption is broken and a crossing violation is allowed.
        fr = r["formula_rob"]
        self.assertEqual(fr.delay, 3)
        self.assertGreater(fr.crossing_violations, 0)
        seq = sequence(sc)
        self.assertGreater(seq[fr.commit:fr.commit + 4].count("X"), 1)

    def test_static_equals_online_on_all_M_future(self):
        rnd = random.Random(3)
        for _ in range(300):
            k2 = rnd.randint(2, 6)
            a2 = rnd.randint(0, k2 - 1)
            h = "".join(rnd.choice("MX") for _ in range(rnd.randint(k2 - 1, k2 + 3)))
            sc, why = build_scenario([], 0, Contract(a2, k2), Contract(a2, k2), 0,
                                     history_override=h, future_override="M" * (4 * k2))
            if sc is None:
                continue
            r = run_all(sc) if applicable(sc) else None
            # reflexive contract is "stricter than" itself, so applicable
            self.assertEqual(r["formula_opt"].delay, d_opt(h, a2, k2))
            self.assertEqual(r["formula_rob"].delay, d_rob(h, a2, k2))

    def test_random_200(self):
        pairs = [(Contract(2, 6), Contract(1, 4)), (Contract(2, 4), Contract(1, 4)), (Contract(3, 8), Contract(1, 5)),
                 (Contract(1, 4), Contract(2, 4)), (Contract(2, 5), Contract(1, 3)), (Contract(1, 3), Contract(1, 4))]
        n = skipped = 0
        stats = {"opt_viol": 0, "opt_assump_false": 0, "rob_cross_viol": 0, "rob_other": 0, "oracle_lt_dopt": 0}
        findings = []
        seed = 0
        while n + skipped < 200 and seed < 20000:
            seed += 1
            old, new = pairs[seed % len(pairs)]
            ts, _ = generate_person1_style(seed)
            sc, why = build_scenario(ts, 1, old, new, seed)
            if sc is None:
                continue
            if not applicable(sc):
                skipped += 1
                continue
            n += 1
            r = run_all(sc)
            a2, k2 = new.a, new.k
            if r["oracle"].delay is None:
                stats["oracle_" + r["oracle"].skipped] = stats.get("oracle_" + r["oracle"].skipped, 0) + 1
                continue
            stats["with_oracle"] = stats.get("with_oracle", 0) + 1
            dopt = d_opt(sc.history, a2, k2)
            if r["oracle"].delay < dopt:
                stats["oracle_lt_dopt"] += 1
            fo, fr = r["formula_opt"], r["formula_rob"]
            if fo.violations:
                stats["opt_viol"] += 1
            if fo.opt_assumption_held is False:
                stats["opt_assump_false"] += 1
            if fr.commit is not None and fr.crossing_violations:
                seq = sequence(sc)
                c = fr.commit
                if seq[c:c + k2].count("X") > a2:
                    stats["rob_cross_viol"] += 1
                else:
                    stats["rob_other"] += 1
                    findings.append((seed, sc.history, fr.commit, old, new))
        print(f"\n[C5 random] scenarios {n} (+{skipped} skipped, not tightening) stats {stats}")
        if findings:
            print("[C5 findings: robust crossing violation not explained by the new jobs' own k'-window]", findings[:5])
        self.assertEqual(stats["oracle_lt_dopt"], 0)
        self.assertEqual(stats["rob_other"], 0)
        self.assertGreater(n, 50)


if __name__ == "__main__":
    unittest.main()
