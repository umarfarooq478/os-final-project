"""Summarise results/mech.csv into results/mech_summary.md (task E3). Run: python3 -m a20.analyze_mech"""
import collections
import csv
import json

ORDER = ["reset_history", "wait_k", "formula_opt", "formula_rob", "oracle", "mechanism"]


def f(x):
    return None if x == "" else float(x)


def main(csv_path="results/mech.csv", out="results/mech_summary.md"):
    rows = list(csv.DictReader(open(csv_path)))
    cfg = json.load(open(csv_path.replace(".csv", ".config.json")))
    by = collections.defaultdict(dict)
    for r in rows:
        if r["policy"] != "-":
            by[r["seed"]][r["policy"]] = r
    kept = list(by)
    with_or = [s for s in kept if by[s]["oracle"]["delay_d"] != ""]
    L = ["# Mechanism vs baselines (task E3), exact WCET\n",
         f"Config: `{json.dumps(cfg, sort_keys=True)}`\n",
         f"Scenarios kept: **{len(kept)}** (oracle found a safe commit in {len(with_or)}; the others have no safe commit on the plain-FP future).\n",
         "Definitions. *Delay* = jobs between the request and the commit (mechanism: includes jobs spent waiting for an idle instant; the other policies report the idle wait separately, `wait_for_idle`, in ticks). "
         "*Crossing violation* = a window ending at commit..commit+k'-2 with more than a' misses (what the theory is about). *Any violation* = any window after the commit up to the end of the simulated stream "
         "(streams differ in length between the mechanism run and the plain run, so compare crossing violations first). The oracle is computed on the plain-FP future; the mechanism changes that future by boosting, "
         "so 'delay vs oracle' is only indicative.\n"]

    def table(scen, title):
        L.append(f"## {title} (n = {len(scen)})\n")
        L.append("| policy | committed | mean delay (jobs) | crossing violation | any violation | other-task jobs hurt (scenarios / jobs) | mean extra delay vs oracle |\n|---|---|---|---|---|---|---|")
        for p in ORDER:
            rs = [by[s][p] for s in scen]
            com = [r for r in rs if r["delay_d"] != ""]
            if not com:
                L.append(f"| {p} | 0 | - | - | - | - | - |")
                continue
            d = [f(r["delay_d"]) for r in com]
            cv = [r for r in com if f(r["crossing_violations"] or 0) > 0]
            av = [r for r in com if f(r["hidden_violations"] or 0) > 0]
            oh = [int(r["others_hurt"] or 0) for r in com]
            ex = [f(by[s][p]["delay_d"]) - f(by[s]["oracle"]["delay_d"]) for s in scen
                  if by[s][p]["delay_d"] != "" and by[s]["oracle"]["delay_d"] != ""]
            L.append(f"| {p} | {len(com)} | {sum(d)/len(d):.2f} | {len(cv)} ({100*len(cv)/len(com):.1f}%) | {len(av)} ({100*len(av)/len(com):.1f}%) | "
                     f"{sum(1 for x in oh if x)} / {sum(oh)} | {(sum(ex)/len(ex)) if ex else float('nan'):.2f} |")
        L.append("")

    table(kept, "All kept scenarios")
    table(with_or, "Scenarios where the oracle found a safe commit")
    ok = [s for s in with_or if by[s]["oracle"]["steady_ok"] == "1"]
    table(ok, "Oracle found and the plain-FP future satisfies the new contract (steady_ok)")

    # mechanism by mode
    L.append("## Mechanism split by commit mode (all kept scenarios)\n")
    L.append("| mode | n | mean delay | crossing violation | first k'-1 new jobs met | mean boosts | other-task jobs hurt (jobs) |\n|---|---|---|---|---|---|---|")
    for mode in ("robust", "optimistic-guaranteed"):
        ms = [by[s]["mechanism"] for s in kept if by[s]["mechanism"]["mode"] == mode]
        if not ms:
            L.append(f"| {mode} | 0 | | | | | |")
            continue
        d = [f(r["delay_d"]) for r in ms]
        cv = sum(1 for r in ms if f(r["crossing_violations"] or 0) > 0)
        held = [r for r in ms if r["opt_assumption_held"] != ""]
        hv = sum(1 for r in held if r["opt_assumption_held"] == "1")
        L.append(f"| {mode} | {len(ms)} | {sum(d)/len(d):.2f} | {cv} ({100*cv/len(ms):.1f}%) | {hv}/{len(held)} | "
                 f"{sum(int(r['boosts']) for r in ms)/len(ms):.2f} | {sum(int(r['others_hurt']) for r in ms)} |")
    nc = [by[s]["mechanism"] for s in kept if by[s]["mechanism"]["delay_d"] == ""]
    L.append(f"\nMechanism did **not commit** in {len(nc)} of {len(kept)} scenarios (within the simulated horizon).\n")

    # formula_opt assumption failure
    fo = [by[s]["formula_opt"] for s in kept if by[s]["formula_opt"]["delay_d"] != "" and by[s]["formula_opt"]["opt_assumption_held"] != ""]
    fail = [r for r in fo if r["opt_assumption_held"] == "0"]
    foc = [r for r in fo if f(r["crossing_violations"] or 0) > 0]
    L.append(f"## `formula_opt` (unguarded)\n\nCommits with a known outcome: {len(fo)}. The optimistic assumption (first k'-1 new jobs meet) **failed in {len(fail)} = {100*len(fail)/len(fo):.1f}%**; "
             f"crossing violations in {len(foc)} = {100*len(foc)/len(fo):.1f}%.\n")

    # cases where mechanism does not help
    L.append("## Where the mechanism does not help\n")
    mech_c = [s for s in kept if by[s]["mechanism"]["delay_d"] != ""]
    worse_rob = [s for s in mech_c if by[s]["formula_rob"]["delay_d"] != "" and f(by[s]["mechanism"]["delay_d"]) > f(by[s]["formula_rob"]["delay_d"])]
    same_rob = [s for s in mech_c if by[s]["formula_rob"]["delay_d"] != "" and f(by[s]["mechanism"]["delay_d"]) == f(by[s]["formula_rob"]["delay_d"])]
    better_rob = [s for s in mech_c if by[s]["formula_rob"]["delay_d"] != "" and f(by[s]["mechanism"]["delay_d"]) < f(by[s]["formula_rob"]["delay_d"])]
    refused = [s for s in kept if int(by[s]["mechanism"]["refused"] or 0) > 0]
    refused_nocommit = [s for s in refused if by[s]["mechanism"]["delay_d"] == ""]
    hurt = [s for s in kept if int(by[s]["mechanism"]["others_hurt"] or 0) > 0]
    L.append(f"- Mechanism delay vs `formula_rob` (both committed): shorter {len(better_rob)}, equal {len(same_rob)}, **longer {len(worse_rob)}**.")
    L.append(f"- No commit at all: {len(nc)} scenarios.")
    L.append(f"- Guard refused at least one boost in {len(refused)} scenarios; {len(refused_nocommit)} of them never committed.")
    L.append(f"- Other tasks lost at least one job to the boosting in {len(hurt)} scenarios (the guard protects each task's *contract*, not individual jobs).")
    ops = [int(by[s]["mechanism"]["ops"] or 0) for s in kept]
    rep = [int(by[s]["mechanism"]["replays"] or 0) for s in kept]
    L.append(f"- Cost: mean {sum(ops)/len(ops):.0f} priority-function calls and {sum(rep)/len(rep):.1f} look-ahead replays per scenario (each replay re-simulates the whole run, so the D6 look-ahead is expensive; an online implementation would need a cheaper test).\n")
    L.append("## What may and may not be claimed\n\nOnly the guarantees written in `docs/mechanism.md`: robust mode needs the new jobs to obey (a',k') among themselves; optimistic-guaranteed mode holds under exact WCETs because the look-ahead replays the scheduler. "
             "Below-WCET behaviour is not covered here (E4a). The comparison with the oracle uses a future the oracle was given; the mechanism had to work without it.\n")
    open(out, "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
