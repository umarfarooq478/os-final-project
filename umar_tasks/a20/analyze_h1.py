"""Summarise results/h1.csv into results/h1_summary.md (task E2). Run: python3 -m a20.analyze_h1"""
import collections
import csv
import json


def main(csv_path="results/h1.csv", out="results/h1_summary.md"):
    rows = list(csv.DictReader(open(csv_path)))
    cfg = json.load(open(csv_path.replace(".csv", ".config.json")))
    by = collections.defaultdict(dict)
    rej = collections.Counter()
    for r in rows:
        if r["policy"] == "-":
            rej[r["skipped_reason"]] += 1
        else:
            by[r["seed"]][r["policy"]] = r
    kept = len(by)
    with_oracle = [s for s, p in by.items() if p["oracle"]["delay_d"] != ""]
    no_oracle = collections.Counter(p["oracle"]["skipped_reason"] for s, p in by.items() if p["oracle"]["delay_d"] == "")
    recs = []
    for s in with_oracle:
        p = by[s]
        recs.append(dict(seed=s, pair=p["oracle"]["old"] + "->" + p["oracle"]["new"], dopt=int(p["oracle"]["d_opt"]),
                         drob=int(p["oracle"]["d_rob"]), orc=int(p["oracle"]["delay_d"]),
                         fo=p["formula_opt"], fr=p["formula_rob"]))
    n = len(recs)
    lt = [r for r in recs if r["orc"] < r["drob"]]
    gt_opt = [r for r in recs if r["orc"] > r["dopt"]]
    above = [r for r in recs if r["orc"] > r["drob"]]
    below = [r for r in recs if r["orc"] < r["dopt"]]
    def mean(xs): return sum(xs) / len(xs) if xs else 0.0
    gap_rob = [r["drob"] - r["orc"] for r in recs if r["orc"] <= r["drob"]]
    gap_opt = [r["orc"] - r["dopt"] for r in recs if r["orc"] >= r["dopt"]]
    fo = [r for r in recs if r["fo"]["delay_d"] != "" and r["fo"]["opt_assumption_held"] != ""]
    held = [r for r in fo if r["fo"]["opt_assumption_held"] == "1"]
    fo_viol = [r for r in fo if int(r["fo"]["hidden_violations"] or 0) > 0]
    # robust / optimistic with steady state OK only
    ok = [r for r in recs if by[r["seed"]]["oracle"]["steady_ok"] == "1"]
    L = []
    L.append("# H1 summary (task E2)\n")
    L.append(f"Config: `{json.dumps(cfg, sort_keys=True)}`\n")
    L.append("**Mode: exact WCET.** In this mode the future is one known sequence (A1-A5), so the oracle is a value an online "
             "system would not have. The bounds matter when the future is not known exactly (below-WCET times, E4) or when the "
             "scheduler reacts to history. Do not conclude anything about H1 from this file alone.\n")
    L.append(f"- Seeds run: {cfg['seed_count']} (target task index {cfg['target_index']}, {len(cfg['contract_pairs'])} contract pairs).")
    L.append(f"- Rejected by the scenario builder: {dict(rej)}; not tightening included.")
    L.append(f"- **Scenarios kept: {kept}.** Of these, the oracle found a safe commit in **{n}**; no safe commit in {sum(no_oracle.values())} ({dict(no_oracle)}): the plain fixed-priority future itself violates the new contract, or the simulated future was too short. Those are excluded from the comparison below.\n")
    L.append("## Bounds vs the oracle (scenarios with an oracle commit, n = %d)\n" % n)
    L.append(f"- Oracle delay **below d_rob**: {len(lt)} of {n} = **{100*len(lt)/n:.1f}%**; mean gap d_rob - oracle (over scenarios with oracle <= d_rob) {mean(gap_rob):.2f}, max {max(gap_rob) if gap_rob else 0}.")
    L.append(f"- Oracle delay **above d_opt**: {len(gt_opt)} of {n} = {100*len(gt_opt)/n:.1f}%; mean gap oracle - d_opt {mean(gap_opt):.2f}, max {max(gap_opt) if gap_opt else 0}.")
    L.append(f"- Oracle exactly at d_opt: {n-len(gt_opt)-len(below)}; exactly at d_rob: {len([r for r in recs if r['orc']==r['drob']])}.")
    L.append(f"- **Oracle below d_opt (would be a bug): {len(below)}.**")
    L.append(f"- **Oracle above d_rob: {len(above)} of {n}.** This is possible: d_rob assumes the new jobs obey (a',k') among themselves; when the real future does not, the exact earliest safe switch can be later than d_rob. First few: {[(r['seed'], r['pair'], r['dopt'], r['orc'], r['drob']) for r in above[:5]]}.")
    L.append(f"- Restricted to scenarios whose steady-state future satisfies the new contract (steady_ok): n = {len(ok)}; oracle below d_rob in {len([r for r in ok if r['orc']<r['drob']])}.\n")
    L.append("## Does the optimistic assumption hold by itself? (plain fixed priority, no mechanism)\n")
    L.append(f"- `formula_opt` committed (online, at the first job whose history meets the optimistic condition) in {len(fo)} scenarios; the first k'-1 new jobs all met in **{len(held)} = {100*len(held)/len(fo) if fo else 0:.1f}%**; hidden violations in {len(fo_viol)} of them ({100*len(fo_viol)/len(fo) if fo else 0:.1f}%).\n")
    L.append("## By contract pair\n")
    L.append("| pair | n with oracle | oracle < d_rob | oracle > d_opt | oracle > d_rob |\n|---|---|---|---|---|")
    pairs = sorted({r["pair"] for r in recs})
    for pr in pairs:
        g = [r for r in recs if r["pair"] == pr]
        L.append(f"| {pr} | {len(g)} | {len([r for r in g if r['orc']<r['drob']])} | {len([r for r in g if r['orc']>r['dopt']])} | {len([r for r in g if r['orc']>r['drob']])} |")
    share = len(lt) / n if n else 0
    verdict = "supported in exact-WCET mode only (inconclusive until E4)" if (share >= 0.1 and not below) else ("inconclusive" if not below else "BUG: oracle below d_opt")
    L.append(f"\n## Verdict on H1\n\n**{verdict}.** The oracle is strictly below d_rob in {100*share:.1f}% of {n} scenarios, so a gap exists, "
             "but the oracle needs the exact future. The claim 'a history-aware scheduler can shorten the wait' is tested by E3, not here.\n")
    open(out, "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
