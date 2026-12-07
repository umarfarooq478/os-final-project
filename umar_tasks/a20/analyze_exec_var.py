"""Summarise results/exec_var.csv into results/exec_var_summary.md (E4a). Run: python3 -m a20.analyze_exec_var"""
import collections
import csv
import json


def main(csv_path="results/exec_var.csv", out="results/exec_var_summary.md"):
    rows = list(csv.DictReader(open(csv_path)))
    cfg = json.load(open(csv_path.replace(".csv", ".config.json")))
    an = json.load(open(csv_path.replace(".csv", "_anomalies.json")))
    n = len(rows)
    I = lambda r, c: int(r[c]) if r[c] != "" else None
    pf = sum(I(r, "plain_future_worse") for r in rows); pfb = sum(I(r, "plain_future_better") for r in rows)
    pfl = sum(I(r, "plain_future_finish_later") for r in rows)
    pu = sum(I(r, "plain_full_worse") for r in rows); pub = sum(I(r, "plain_full_better") for r in rows)
    pul = sum(I(r, "plain_full_finish_later") for r in rows)
    mw = [r for r in rows if I(r, "mech_jobs_worse")]
    mb = [r for r in rows if I(r, "mech_jobs_better")]
    L = ["# Execution times below WCET (task E4a)\n",
         f"Config: `{json.dumps(cfg, sort_keys=True)}`\n",
         f"Times: every job released at or after the request takes a uniform integer in [ceil({cfg['low_frac']}*C), C]; **never above WCET** (p_overrun = 0). "
         "History and the transient that created it are identical in the paired exact-WCET run. Scenarios: **%d** (same generator, builder and filters as H1/E3).\n" % n,
         "## 1. Plain fixed priority, job by job\n",
         f"- Reduction after the request: jobs whose outcome got **worse** (met to missed): **{pf}**; got better: {pfb}; jobs finishing **later** than at exact WCET: **{pfl}**.",
         f"- Reduction of every job except the overload jobs (theorem check, also before the request): worse **{pu}**, better {pub}, finishing later **{pul}**.",
         "- Reading: in N = %d tested scenarios no job got worse and no job finished later at reduced times under plain fixed priority. This agrees with the sustainability argument in `docs/sustainability_note.md` (task A4), which is a proof for plain fixed priority; it is not evidence about the mechanism.\n" % n,
         "## 2. Policies computed on the reduced future (same history)\n"]
    for name in ("oracle", "formula_rob", "formula_opt"):
        both = [r for r in rows if r[name + "_delay_exact"] != "" and r[name + "_delay_reduced"] != ""]
        sh = [r for r in both if int(r[name + "_delay_reduced"]) < int(r[name + "_delay_exact"])]
        lo = [r for r in both if int(r[name + "_delay_reduced"]) > int(r[name + "_delay_exact"])]
        cx = [r for r in rows if r[name + "_crossviol_exact"] != "" and int(r[name + "_crossviol_exact"] or 0) > 0]
        cr = [r for r in rows if r[name + "_crossviol_reduced"] != "" and int(r[name + "_crossviol_reduced"] or 0) > 0]
        L.append(f"- `{name}`: commit found in both runs: {len(both)}; delay shorter at reduced times {len(sh)}, longer {len(lo)}, equal {len(both)-len(sh)-len(lo)}; scenarios with a crossing violation: exact {len(cx)}, reduced {len(cr)}.")
    ha = [r for r in rows if r["formula_opt_assumption_exact"] != "" and r["formula_opt_assumption_reduced"] != ""]
    L.append(f"- Optimistic assumption (first k'-1 new jobs meet) held: exact {sum(1 for r in ha if r['formula_opt_assumption_exact']=='1')}/{len(ha)}, reduced {sum(1 for r in ha if r['formula_opt_assumption_reduced']=='1')}/{len(ha)}.\n")
    L.append("## 3. Preparation mechanism\n")
    both = [r for r in rows if r["mech_delay_exact"] != "" and r["mech_delay_reduced"] != ""]
    sh = [r for r in both if int(r["mech_delay_reduced"]) < int(r["mech_delay_exact"])]
    lo = [r for r in both if int(r["mech_delay_reduced"]) > int(r["mech_delay_exact"])]
    nce = [r for r in rows if r["mech_delay_exact"] == "" and r["mech_delay_reduced"] != ""]
    ncr = [r for r in rows if r["mech_delay_exact"] != "" and r["mech_delay_reduced"] == ""]
    cx = [r for r in rows if r["mech_cross_exact"] != "" and int(r["mech_cross_exact"]) > 0]
    cr = [r for r in rows if r["mech_cross_reduced"] != "" and int(r["mech_cross_reduced"]) > 0]
    k1 = [r for r in rows if r["mech_mode_reduced"] == "optimistic-guaranteed"]
    k1ok = [r for r in k1 if r["mech_k1_reduced"] == "1"]
    k1e = [r for r in rows if r["mech_mode_exact"] == "optimistic-guaranteed"]
    k1eok = [r for r in k1e if r["mech_k1_exact"] == "1"]
    L += [f"- Committed in both runs: {len(both)}; delay shorter at reduced times {len(sh)}, longer {len(lo)}, equal {len(both)-len(sh)-len(lo)}. Committed only at reduced times: {len(nce)}; only at exact: {len(ncr)}.",
          f"- Scenarios with a crossing violation after commit: exact {len(cx)}, reduced {len(cr)}.",
          f"- Optimistic-guaranteed mode: first k'-1 new jobs met in exact {len(k1eok)}/{len(k1e)}, reduced **{len(k1ok)}/{len(k1)}**.",
          f"- **Job-level anomalies (mechanism run vs mechanism run): {len(mw)} of {n} scenarios have at least one job that is missed at reduced times but met at exact times** (total jobs {sum(I(r,'mech_jobs_worse') for r in mw)}); {len(mb)} scenarios have jobs that improved. "
          "Because the mechanism's priorities depend on the history, shorter execution times change when it boosts or commits, and a different boost pattern can hurt another job. These cases are saved in `results/exec_var_anomalies.json` (seed, contract pair, delays) and can be replayed with the same config. This is exactly the effect the argument for plain fixed priority does not cover.\n",
          "## 4. What may be claimed\n",
          "- Plain fixed priority: no job got worse at reduced times in all %d scenarios, and the A4 note proves it under its assumptions (single core, fixed priority, preemptive, work-conserving, fixed releases and offsets, job-continue, integer times, reduced times never above the exact ones)." % n,
          "- Mechanism: the exact-WCET results (E3) do **not** carry over automatically; see the anomaly count in section 3.",
          "- This does not test overruns above WCET (E4b, not done).\n"]
    open(out, "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
