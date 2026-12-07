"""E4a: execution times below WCET. Run: python3 -m a20.exec_var configs/exec_var.json

For every kept scenario (same generator as H1) the SAME scenario is run
  exact   : exact WCET, plus the overload transient that created the history;
  reduced : same, but every job released at or after the request time takes a uniform integer time in
            [ceil(low_frac*C), C] (never above WCET); history and transient identical;
  full    : (plain FP only, theorem check) every job that is not an overload job is reduced, also before the request.
Compared: plain fixed priority job by job (outcome and finish time), the policies, and the mechanism.
"""
from __future__ import annotations
import csv
import dataclasses
import json
import os
import sys

from .contract import Contract
from .engine import simulate
from .execmodels import ExactWCET, RandomBelowWCET, inject_overload
from .experiments import make_tasks, others_contracts, _horizon
from .mechanism import run_mechanism
from .policies import POLICIES, applicable
from .scenarios import build_scenario
from .history import d_rob, d_opt
from .tasks import hyperperiod


def after(t_req, exact, reduced):
    def m(i, j, rel):
        return reduced(i, j, rel) if rel >= t_req else exact(i, j, rel)
    return m


def full_reduce(tasks, ov, reduced):
    """Reduce every job except the overload ones (those keep C+extra, they are the transient itself)."""
    def m(i, j, rel):
        if i == ov[0] and ov[1] <= rel < ov[2]:
            return tasks[i].C + ov[3]
        return reduced(i, j, rel)
    return m


def compare_runs(a, b, ntasks):
    """a = exact run, b = reduced run. Returns (worse, better, same, finish_later)."""
    worse = better = same = later = 0
    for i in range(ntasks):
        ja = {j.index: j for j in a.jobs if j.task == i and j.finish is not None}
        jb = {j.index: j for j in b.jobs if j.task == i and j.finish is not None}
        for k in set(ja) & set(jb):
            oa, ob = ja[k].outcome, jb[k].outcome
            if oa == "M" and ob == "X":
                worse += 1
            elif oa == "X" and ob == "M":
                better += 1
            else:
                same += 1
            if jb[k].finish > ja[k].finish:
                later += 1
    return worse, better, same, later


def run(cfg, out_dir="results"):
    rows = []
    anomalies = []
    pairs = cfg["contract_pairs"]
    for seed in range(cfg["seed_start"], cfg["seed_start"] + cfg["seed_count"]):
        (a, k), (a2, k2) = pairs[seed % len(pairs)]
        old, new = Contract(a, k), Contract(a2, k2)
        tasks = make_tasks(cfg, seed)
        hz = _horizon(cfg, tasks)
        sc, why = build_scenario(tasks, cfg["target_index"], old, new, seed, horizon=hz)
        if sc is None or not applicable(sc):
            continue
        tgt = cfg["target_index"]
        exact = inject_overload(ExactWCET(tasks), *sc.overload)
        red_base = RandomBelowWCET(tasks, seed=seed, low_frac=cfg.get("low_frac", 0.5))
        t_req = sc.release_times[sc.switch_job]
        reduced = after(t_req, exact, red_base)
        full = full_reduce(tasks, sc.overload, red_base)
        horizon = hz or max(60, 6 * hyperperiod(tasks))
        r_ex = simulate(tasks, horizon, exec_time=exact)
        r_fut = simulate(tasks, horizon, exec_time=reduced)
        r_full = simulate(tasks, horizon, exec_time=full)
        w1, b1, s1, l1 = compare_runs(r_ex, r_fut, len(tasks))
        w2, b2, s2, l2 = compare_runs(r_ex, r_full, len(tasks))
        row = dict(seed=seed, pair=f"{old}->{new}", plain_future_worse=w1, plain_future_better=b1, plain_future_finish_later=l1,
                   plain_full_worse=w2, plain_full_better=b2, plain_full_finish_later=l2)
        if w1 or w2 or l1 or l2:
            anomalies.append({"seed": seed, "kind": "plain FP job got worse or finished later", "w_future": w1, "w_full": w2, "l_future": l1, "l_full": l2})
        # policies on exact vs reduced future
        h = sc.history
        fut_red = r_fut.outcomes(tgt)[sc.switch_job:]
        sc_red = dataclasses.replace(sc, future=fut_red,
                                     release_times=[j.release for j in sorted((x for x in r_fut.jobs if x.task == tgt and x.finish is not None), key=lambda x: x.index)],
                                     idle_instants=frozenset(r_fut.idle_instants()))
        res_ex = {p.__name__: p(sc) for p in POLICIES}
        res_rd = {p.__name__: p(sc_red) for p in POLICIES}
        for name in ("oracle", "formula_rob", "formula_opt"):
            row[name + "_delay_exact"] = res_ex[name].delay
            row[name + "_delay_reduced"] = res_rd[name].delay
            row[name + "_crossviol_exact"] = res_ex[name].crossing_violations
            row[name + "_crossviol_reduced"] = res_rd[name].crossing_violations
        row["formula_opt_assumption_exact"] = res_ex["formula_opt"].opt_assumption_held
        row["formula_opt_assumption_reduced"] = res_rd["formula_opt"].opt_assumption_held
        # mechanism
        oth = others_contracts(tasks, tgt, exact)
        m_ex = run_mechanism(tasks, tgt, old, new, sc.switch_job, exact, oth)
        m_rd = run_mechanism(tasks, tgt, old, new, sc.switch_job, reduced, oth)
        row.update(mech_delay_exact=m_ex.delay, mech_delay_reduced=m_rd.delay, mech_mode_exact=m_ex.mode, mech_mode_reduced=m_rd.mode,
                   mech_cross_exact=m_ex.crossing_violations, mech_cross_reduced=m_rd.crossing_violations,
                   mech_k1_exact=m_ex.first_k1_met, mech_k1_reduced=m_rd.first_k1_met)
        # job-by-job comparison of mechanism runs (finished jobs, outcome strings per task)
        mw = mb = 0
        for i in range(len(tasks)):
            oa, ob = m_ex.outcomes_all[i], m_rd.outcomes_all[i]
            for x, y in zip(oa, ob):
                mw += (x == "M" and y == "X")
                mb += (x == "X" and y == "M")
        row.update(mech_jobs_worse=mw, mech_jobs_better=mb)
        # misses outcome strings differ in length/boost decisions can differ; note the anomaly
        if mw:
            anomalies.append({"seed": seed, "kind": "mechanism: a job is missed at reduced times but met at exact times", "jobs": mw,
                              "pair": row["pair"], "exact_delay": m_ex.delay, "reduced_delay": m_rd.delay})
        rows.append(row)
    os.makedirs(out_dir, exist_ok=True)
    cols = sorted({c for r in rows for c in r})
    first = ["seed", "pair"]
    cols = first + [c for c in cols if c not in first]
    with open(os.path.join(out_dir, cfg["name"] + ".csv"), "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(cols)
        for r in rows:
            w.writerow(["" if r.get(c) is None else (int(r[c]) if isinstance(r.get(c), bool) else r.get(c)) for c in cols])
    with open(os.path.join(out_dir, cfg["name"] + ".config.json"), "w") as fh:
        json.dump(cfg, fh, indent=2, sort_keys=True)
        fh.write("\n")
    with open(os.path.join(out_dir, cfg["name"] + "_anomalies.json"), "w") as fh:
        json.dump(anomalies, fh, indent=1)
    return rows, anomalies


if __name__ == "__main__":
    cfg = json.load(open(sys.argv[1]))
    rows, an = run(cfg)
    print(len(rows), "scenarios,", len(an), "anomalies")
