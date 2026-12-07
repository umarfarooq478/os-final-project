import collections
import unittest
from a20.contract import Contract
from a20.execmodels import ExactWCET, inject_overload
from a20.mechanism import run_mechanism
from a20.policies import applicable
from a20.engine import simulate
from a20.scenarios import build_scenario
from a20.tasks import Task, generate_person1_style


def others_contracts(tasks, target, exec_time, horizon=400, k=6):
    """Each other task gets the contract (a,k) with a = the most misses it shows in any k-window of the plain run."""
    run = simulate(tasks, horizon, exec_time=exec_time)
    out = {}
    for j in range(len(tasks)):
        if j == target:
            continue
        o = run.outcomes(j)
        a = max([o[i:i + k].count("X") for i in range(max(1, len(o) - k + 1))] or [0])
        out[j] = Contract(min(a, k - 1), k)
    return out


class PM2(unittest.TestCase):
    def test_c6_style_example(self):
        ts = [Task(2, 5, 5, 0, 0), Task(3, 6, 4, 0, 1)]
        r = run_mechanism(ts, 1, Contract(2, 4), Contract(1, 4), request_job=5)
        print(f"\n[PM2 example] history {r.target_outcomes[:5]} (ends in MXX), mode {r.mode}, delay {r.delay}, "
              f"d_opt {r.d_opt}, d_rob {r.d_rob}, boosted {r.boosted}, log {r.log}")
        self.assertTrue(r.committed)
        self.assertTrue(r.d_opt <= r.delay <= r.d_rob)
        self.assertEqual(r.boosted, [5, 6, 7])  # job 7: optimistic holds, look-ahead fails -> still boosted

    def test_random_200(self):
        pairs = [(Contract(2, 6), Contract(1, 4)), (Contract(2, 4), Contract(1, 4)), (Contract(3, 8), Contract(1, 5)),
                 (Contract(2, 5), Contract(1, 3))]
        n = 0
        st = collections.Counter()
        findings = []
        modes = collections.Counter()
        seed = 0
        while n < 200 and seed < 20000:
            seed += 1
            old, new = pairs[seed % len(pairs)]
            ts, _ = generate_person1_style(seed)
            sc, why = build_scenario(ts, 1, old, new, seed)
            if sc is None or not applicable(sc):
                continue
            et = inject_overload(ExactWCET(ts), *sc.overload)
            oth = others_contracts(ts, 1, et)
            r = run_mechanism(ts, 1, old, new, sc.switch_job, et, oth)
            n += 1
            st["ops"] += r.ops
            st["replays"] += r.replays
            st["boosts"] += len(r.boosted)
            st["refused"] += len(r.refused)
            st["others_hurt"] += len(r.others_hurt)
            if r.others_violations > r.others_violations_base:
                st["guard_leak"] += 1
                findings.append(("others' contract violated more than without mechanism (guard leak)", seed))
            if not r.committed:
                st["no_commit"] += 1
                continue
            st["committed"] += 1
            modes[r.mode] += 1
            if r.delay < r.d_opt:
                findings.append(("delay < d_opt", seed))
            if r.delay < r.d_rob:
                st["delay_lt_drob"] += 1
            if r.mode == "optimistic-guaranteed" and not r.first_k1_met:
                findings.append(("optimistic-guaranteed but first k'-1 not met", seed))
            if r.cross if False else r.crossing_violations:
                st["crossing_viol"] += 1
                if r.mode == "robust":
                    c = r.commit_job
                    if r.target_outcomes[c:c + new.k].count("X") <= new.a:
                        findings.append(("robust crossing violation not explained by new jobs' own window", seed))
                else:
                    findings.append(("optimistic-guaranteed crossing violation", seed))
            self.assertTrue(any(e[0] == "commit" for e in r.log))
            self.assertEqual(len([e for e in r.log if e[0] == "boost"]), len(r.boosted))
        print(f"\n[PM2 random] scenarios {n}: {dict(st)}; modes {dict(modes)}")
        if st["committed"]:
            print(f"[PM2 random] share committed with delay < d_rob: {st['delay_lt_drob']}/{st['committed']}; "
                  f"mean ops per scheduling call {st['ops']:.0f} total, replays {st['replays']}")
        print("[PM2 findings]", findings if findings else "none")
        self.assertFalse([f for f in findings if f[0] == "delay < d_opt"])
        self.assertFalse([f for f in findings if f[0].startswith("optimistic-guaranteed")])
        self.assertFalse([f for f in findings if f[0].startswith("robust crossing")])
        print(f"[PM2 guard] scenarios where another task broke its contract more often than without the mechanism: {st['guard_leak']}")
        self.assertGreater(n, 150)


if __name__ == "__main__":
    unittest.main()
