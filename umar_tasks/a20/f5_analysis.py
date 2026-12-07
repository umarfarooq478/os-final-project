"""F5: (1) split the 247 scenarios where the mechanism did not commit (E3 config),
(2) break down the jobs that are missed at reduced times but met at exact times (E4a anomalies).
Run: python3 -m a20.f5_analysis   -> results/f5_no_commit_split.md and results/f5_anomaly_breakdown.md"""
from __future__ import annotations
import csv, json, os
from collections import Counter

from .contract import Contract
from .execmodels import ExactWCET, RandomBelowWCET, inject_overload
from .experiments import make_tasks, others_contracts, _horizon
from .exec_var import after
from .mechanism import run_mechanism
from .policies import oracle, applicable
from .scenarios import build_scenario, violations
from .forever import forever_check
from .tasks import Task


def _scenarios(cfg, seeds):
    pairs = cfg["contract_pairs"]
    for seed in seeds:
        (a, k), (a2, k2) = pairs[seed % len(pairs)]
        old, new = Contract(a, k), Contract(a2, k2)
        tasks = make_tasks(cfg, seed)
        sc, why = build_scenario(tasks, cfg["target_index"], old, new, seed, horizon=_horizon(cfg, tasks))
        if sc is not None and applicable(sc):
            yield seed, tasks, old, new, sc


def no_commit_split(out="results"):
    cfg = json.load(open("configs/mech.json"))
    rows = list(csv.DictReader(open(os.path.join(out, "mech.csv"))))
    seeds = [int(r["seed"]) for r in rows if r["policy"] == "mechanism" and r["skipped_reason"] == "no_commit"]
    cnt = Counter()
    detail = Counter()
    extra = Counter()
    for seed, tasks, old, new, sc in _scenarios(cfg, seeds):
        et = inject_overload(ExactWCET(tasks), *sc.overload)
        oth = others_contracts(tasks, cfg["target_index"], et)
        m = run_mechanism(tasks, cfg["target_index"], old, new, sc.switch_job, et, oth)
        orc = oracle(sc)
        has_orc = orc.delay is not None
        t0 = sc.release_times[sc.switch_job]
        res = []
        for t in tasks:
            nr = t.offset
            while nr < t0:
                nr += t.T
            res.append(Task(t.C, t.T, t.D, nr - t0, t.priority))
        fr = forever_check(res, [new if i == cfg["target_index"] else Contract(49, 50) for i in range(len(tasks))])
        sustain = fr.per_task[cfg["target_index"]] if fr.decided else None
        last = m.log[-1][0] if m.log else "none"
        waits = any(e[0] == "wait" for e in m.log)
        jobs_after = len(m.target_outcomes) - sc.switch_job
        if m.ready_job is None:
            cls = "condition never held in the simulated stream"
            # does the plain future ever satisfy the new contract at all?
            f = sc.future or ""
            ok = len(f) >= new.k and not any(f[j - new.k + 1:j + 1].count("X") > new.a for j in range(new.k - 1, len(f)))
            detail[("never held", "plain-FP future satisfies new contract" if ok else "plain-FP future itself breaks new contract (or too short)")] += 1
        else:
            cls = "condition held but no commit (no idle instant or look-ahead failed)"
        cnt[(cls, "oracle found a commit" if has_orc else "oracle found no commit")] += 1
        extra[("steady state from the request (exact forever check) satisfies the new contract" if sustain else "steady state from the request breaks the new contract (forever check)" if sustain is False else "forever check undecided",
               "mechanism waited for an idle instant at least once" if waits else "never waited for an idle instant")] += 1
    total = sum(cnt.values())
    L = [f"# Split of the scenarios where the mechanism did not commit (E3 config)\n",
         f"Scenarios re-run: {total} (expected 247).\n", "| class | oracle | scenarios |", "|---|---|---|"]
    for (c, o), n in sorted(cnt.items()):
        L.append(f"| {c} | {o} | {n} |")
    L.append("\nWhen the condition never held:\n")
    for (a, b), n in sorted(detail.items()):
        L.append(f"- {b}: {n}")
    L.append("\nAll 247, by what the exact forever check (Theorem 5, task F3) says about the target's steady state from the request, and by whether the mechanism ever had to wait for an idle instant:\n")
    for (a, b), n in sorted(extra.items()):
        L.append(f"- {a}; {b}: {n}")
    open(os.path.join(out, "f5_no_commit_split.md"), "w").write("\n".join(L) + "\n")
    return cnt, detail


def anomaly_breakdown(out="results"):
    cfg = json.load(open("configs/exec_var.json"))
    an = json.load(open(os.path.join(out, "exec_var_anomalies.json")))
    seeds = [a["seed"] for a in an if a["kind"].startswith("mechanism")]
    tgt = cfg["target_index"]
    jobs = Counter()
    scen = Counter()
    for seed, tasks, old, new, sc in _scenarios(cfg, seeds):
        exact = inject_overload(ExactWCET(tasks), *sc.overload)
        red = after(sc.release_times[sc.switch_job], exact, RandomBelowWCET(tasks, seed=seed, low_frac=cfg.get("low_frac", 0.5)))
        oth = others_contracts(tasks, tgt, exact)
        me = run_mechanism(tasks, tgt, old, new, sc.switch_job, exact, oth)
        mr = run_mechanism(tasks, tgt, old, new, sc.switch_job, red, oth)

        def contract(i, j, m):
            if i != tgt:
                return oth[i]
            return new if (m.committed and j >= m.commit_job) else old

        def viol(m, i):
            o = m.outcomes_all[i]
            k = max(old.k, new.k)
            bad = set()
            for j in range(len(o)):
                c = contract(i, j, m)
                if j >= c.k - 1 and o[j - c.k + 1:j + 1].count("X") > c.a:
                    bad.add(j)
            return bad
        tot_e = tot_r = 0
        any_in_viol = False
        for i in range(len(tasks)):
            oe, orr = me.outcomes_all[i], mr.outcomes_all[i]
            ve, vr = viol(me, i), viol(mr, i)
            tot_e += len(ve)
            tot_r += len(vr)
            for j, (x, y) in enumerate(zip(oe, orr)):
                if x == "M" and y == "X":
                    who = "target" if i == tgt else "other task"
                    when = "n/a"
                    if i == tgt:
                        when = "after commit" if (mr.committed and j >= mr.commit_job) else "before commit or no commit"
                    inw = any(w for w in vr if w >= j and w <= j + max(old.k, new.k, 6))
                    jobs[(who, when)] += 1
                    jobs[("in a window that breaks that task's contract at reduced times" if inw else "no contract broken around it", "")] += 1
                    any_in_viol |= inw
        scen["scenarios analysed"] += 1
        scen["reduced run has more contract-violating windows than exact run"] += tot_r > tot_e
        scen["reduced run has fewer"] += tot_r < tot_e
        scen["equal number"] += tot_r == tot_e
        scen["at least one anomalous job lies near a contract violation"] += any_in_viol
        scen["mechanism committed at exact / at reduced"] += 0
    total_jobs = sum(n for (a, b), n in jobs.items() if a in ("target", "other task"))
    L = ["# Break-down of the jobs missed at reduced times but met at exact times (mechanism runs, E4a)\n",
         f"Scenarios with such a job: {scen['scenarios analysed']}; anomalous jobs: {total_jobs}.\n", "| job | when | jobs |", "|---|---|---|"]
    for (a, b), n in sorted(jobs.items()):
        if a in ("target", "other task"):
            L.append(f"| {a} | {b} | {n} |")
    L.append("")
    for (a, b), n in sorted(jobs.items()):
        if a not in ("target", "other task"):
            L.append(f"- {a}: {n} jobs")
    L.append("")
    for k, n in scen.items():
        if n and k != "mechanism committed at exact / at reduced":
            L.append(f"- {k}: {n}")
    L.append("\nContract of other tasks = the contract they met in the plain exact run (k = 6); target: old before the commit, new after. 'Near' means a violating window ends within the next max(k, k', 6) jobs.")
    open(os.path.join(out, "f5_anomaly_breakdown.md"), "w").write("\n".join(L) + "\n")
    return jobs, scen


if __name__ == "__main__":
    c, d = no_commit_split()
    print(open("results/f5_no_commit_split.md").read())
    j, s = anomaly_breakdown()
    print(open("results/f5_anomaly_breakdown.md").read())
