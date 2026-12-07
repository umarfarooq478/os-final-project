"""Experiment harness (plan task E1).
Run: python3 -m a20.experiments configs/<name>.json   (from umar_tasks/)

Config keys: name, generator ("person1" | "uunifast"), seed_start, seed_count, target_index,
contract_pairs [[[a,k],[a',k']],...] (pair chosen by seed % len), exec_model ("exact" | "below_wcet"),
include_mechanism, and for uunifast: n_tasks, u_target. Optional: low_frac (below_wcet).
All policies are run on the SAME scenario. Output: results/<name>.csv and results/<name>.config.json.
Rows are sorted by (seed, policy); no timestamps, so reruns are byte-identical.
"""
from __future__ import annotations
import csv
import json
import os
import sys

from .contract import Contract
from .engine import simulate
from .execmodels import ExactWCET, RandomBelowWCET, inject_overload
from .history import d_opt, d_rob
from .mechanism import run_mechanism
from .policies import POLICIES, applicable
from .scenarios import build_scenario
from .tasks import generate_person1_style, generate_taskset

COLUMNS = ["scenario_id", "seed", "old", "new", "policy", "delay_d", "wait_for_idle", "hidden_violations",
           "skipped_reason", "mode", "opt_assumption_held", "history", "d_opt", "d_rob", "steady_ok",
           "crossing_violations", "others_hurt", "boosts", "refused", "ops", "replays"]


def others_contracts(tasks, target, exec_time, horizon=400, k=6):
    """Current contract of every other task: (a,k) with a = most misses in any k-window of its plain run."""
    run = simulate(tasks, horizon, exec_time=exec_time)
    out = {}
    for j in range(len(tasks)):
        if j == target:
            continue
        o = run.outcomes(j)
        a = max([o[i:i + k].count("X") for i in range(max(1, len(o) - k + 1))] or [0])
        out[j] = Contract(min(a, k - 1), k)
    return out


def _fmt(v):
    return "" if v is None else (int(v) if isinstance(v, bool) else v)


def make_tasks(cfg, seed):
    if cfg["generator"] == "person1":
        return generate_person1_style(seed)[0]
    if cfg["generator"] == "uunifast":
        return generate_taskset(cfg["n_tasks"], cfg["u_target"], seed)[0]
    raise ValueError("unknown generator")


def exec_model(cfg, tasks, seed):
    if cfg.get("exec_model", "exact") == "exact":
        return ExactWCET(tasks)
    return RandomBelowWCET(tasks, seed=seed, low_frac=cfg.get("low_frac", 0.5))


def _horizon(cfg, tasks):
    if "horizon_min" not in cfg:
        return None
    from .tasks import hyperperiod
    return max(cfg["horizon_min"], 6 * hyperperiod(tasks))


def run_experiment(cfg: dict, out_dir: str = "results") -> str:
    rows = []
    pairs = cfg["contract_pairs"]
    for seed in range(cfg["seed_start"], cfg["seed_start"] + cfg["seed_count"]):
        (a, k), (a2, k2) = pairs[seed % len(pairs)]
        old, new = Contract(a, k), Contract(a2, k2)
        base = {"scenario_id": f"{cfg['name']}-{seed}", "seed": seed, "old": str(old), "new": str(new)}
        tasks = make_tasks(cfg, seed)
        sc, why = build_scenario(tasks, cfg["target_index"], old, new, seed, horizon=_horizon(cfg, tasks))
        if sc is None:
            rows.append({**base, "policy": "-", "skipped_reason": why})
            continue
        if not applicable(sc):
            rows.append({**base, "policy": "-", "skipped_reason": "not_tightening", "history": sc.history})
            continue
        h = sc.history
        info = {"history": h, "d_opt": d_opt(h, new.a, new.k), "d_rob": d_rob(h, new.a, new.k)}
        f = sc.future or ""
        steady_ok = len(f) >= new.k and not any(f[j - new.k + 1:j + 1].count("X") > new.a for j in range(new.k - 1, len(f)))
        info["steady_ok"] = steady_ok
        for pol in POLICIES:
            r = pol(sc)
            rows.append({**base, **info, "policy": r.policy, "delay_d": r.delay, "wait_for_idle": r.wait_for_idle,
                         "hidden_violations": r.violations, "skipped_reason": r.skipped,
                         "opt_assumption_held": r.opt_assumption_held, "crossing_violations": r.crossing_violations,
                         "others_hurt": 0, "boosts": 0, "refused": 0})
        if cfg.get("include_mechanism", True):
            et = inject_overload(exec_model(cfg, tasks, seed), *sc.overload)
            oth = others_contracts(tasks, cfg["target_index"], et)
            m = run_mechanism(tasks, cfg["target_index"], old, new, sc.switch_job, et, oth)
            rows.append({**base, **info, "policy": "mechanism", "delay_d": m.delay, "mode": m.mode,
                         "hidden_violations": m.all_violations_after_commit, "opt_assumption_held": m.first_k1_met,
                         "skipped_reason": None if m.committed else "no_commit",
                         "crossing_violations": m.crossing_violations, "others_hurt": len(m.others_hurt),
                         "boosts": len(m.boosted), "refused": len(m.refused), "ops": m.ops, "replays": m.replays})
    rows.sort(key=lambda r: (r["seed"], r["policy"]))
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, cfg["name"] + ".csv")
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(COLUMNS)
        for r in rows:
            w.writerow([_fmt(r.get(c)) for c in COLUMNS])
    with open(os.path.join(out_dir, cfg["name"] + ".config.json"), "w") as fh:
        json.dump(cfg, fh, indent=2, sort_keys=True)
        fh.write("\n")
    return path


if __name__ == "__main__":
    with open(sys.argv[1]) as fh:
        print(run_experiment(json.load(fh)))
