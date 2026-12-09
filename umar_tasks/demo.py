"""A20 demo. One command:  python demo.py
Options:  --pause  wait for Enter between parts     --animate  draw the live schedule tick by tick
          --tests  also run the 62 correctness tests (about 25 s)     --seed N  use another scenario seed (default 12957)
Python 3.10+, standard library only."""
import csv, json, os, sys, time, unittest, io

HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
sys.path.insert(0, HERE)
ARGS = sys.argv[1:]
PAUSE, ANIM, TESTS = "--pause" in ARGS, "--animate" in ARGS, "--tests" in ARGS
SEED = int(ARGS[ARGS.index("--seed") + 1]) if "--seed" in ARGS else 12957
RES = os.path.join(HERE, "..", "Results") if os.path.isdir(os.path.join(HERE, "..", "Results")) else os.path.join(HERE, "results")

from a20 import m1
from a20.contract import Contract
from a20.engine import simulate
from a20.execmodels import ExactWCET, inject_overload
from a20.experiments import make_tasks, others_contracts, run_experiment
from a20.mechanism import Mechanism, run_mechanism
from a20.policies import run_all
from a20.scenarios import build_scenario
from a20.tasks import hyperperiod, utilisation


def part(n, title):
    if PAUSE and n > 1:
        input("\n[Enter] for the next part ")
    print("\n" + "=" * 78 + f"\n PART {n}: {title}\n" + "=" * 78)


def table(rows, widths):
    for i, r in enumerate(rows):
        print("  " + "".join(str(c).ljust(w) for c, w in zip(r, widths)))
        if i == 0:
            print("  " + "-" * sum(widths))


# ------------------------------------------------------------------ part 1
part(1, "The problem on one history (running example)")
print("A task has missed deadlines (history MXX, M=met, X=missed). It must move from (2,4) to the")
print("stricter (1,4). Can it switch now? How long must it wait?\n")
print(m1.main())

# ------------------------------------------------------------------ part 2
part(2, "The configuration file (JSON) that drives every experiment")
cfg_path = os.path.join("configs", "demo.json")
print(f"File: {cfg_path}   (the full runs use h1.json, mech.json, exec_var.json; smoke.json is the 40-seed check)\n")
print(open(cfg_path).read())
print("  seed_count / seed_start : how many random task sets, and where the seeds start (fixed = reproducible)")
print("  generator               : 'person1' = Fakiha's random task-set distribution (2-4 tasks, U<=1)")
print("  contract_pairs          : (old)->(new) contracts; the pair is picked by seed % number of pairs")
print("  target_index            : which task is switched (task 1)")
print("  exec_model              : 'exact' = every job runs exactly its WCET")
print("  include_mechanism       : also run the preparation mechanism")
print("The same JSON is copied next to every result file as <name>.config.json, so a result can be re-run.")

# ------------------------------------------------------------------ part 3
part(3, f"Live scenario (seed {SEED}): the same history under every policy")
cfg = json.load(open(os.path.join("configs", "mech.json")))
(a, k), (a2, k2) = cfg["contract_pairs"][SEED % len(cfg["contract_pairs"])]
old, new = Contract(a, k), Contract(a2, k2)
tasks = make_tasks(cfg, SEED)
hz = max(cfg["horizon_min"], 6 * hyperperiod(tasks))
sc, why = build_scenario(tasks, cfg["target_index"], old, new, SEED, horizon=hz)
if sc is None:
    sys.exit(f"seed {SEED} is not a usable scenario ({why}); try --seed 12957")
tg = cfg["target_index"]
print("Task set (task 0 has the highest priority); C = WCET, T = period, D = deadline, offset = first release:")
table([["task", "C", "T", "D", "offset"]] + [[i, t.C, t.T, t.D, t.offset] for i, t in enumerate(tasks)], [8, 6, 6, 6, 8])
print(f"\nUtilisation U = {utilisation(tasks):.3f}   (<= 1, so the backlog stays bounded)")
ot, lo, hi, extra = sc.overload
print(f"Overload that creates the miss history: jobs of task {ot} released in [{lo},{hi}) run {extra} ticks longer than WCET.")
print(f"Target task {tg}: history before the request = {sc.history}  (oldest first)")
print(f"Request: switch {old} -> {new} at tick {sc.release_times[sc.switch_job]} (an idle instant, after the overload ended).\n")
res = run_all(sc)
et = inject_overload(ExactWCET(tasks), *sc.overload)
oth = others_contracts(tasks, tg, et)
mres = run_mechanism(tasks, tg, old, new, sc.switch_job, et, oth)
rows = [["policy", "delay d (jobs)", "windows broken after commit near the switch", "note"]]
note = {"reset_history": "switch at once: unsafe", "wait_k": "always wait k' jobs: safe, slow",
        "formula_opt": "optimistic condition (needs new jobs to meet)", "formula_rob": "robust condition: guaranteed",
        "oracle": "exact earliest safe switch (sees the future)"}
for n, r in res.items():
    rows.append([n, r.delay, r.crossing_violations, note[n]])
rows.append(["mechanism", mres.delay, mres.crossing_violations, f"preparation mechanism, mode: {mres.mode}"])
table(rows, [15, 16, 46, 48])
print(f"\nMechanism boosted target jobs {mres.boosted[:8] or 'none (the look-ahead already proved the first k\'-1 new jobs meet)'}; committed at tick {mres.t_commit} (job {mres.commit_job}).")
print("Reading: the unsafe baseline breaks a window; the robust rule waits longer than needed; the mechanism")
print("boosts the target's next job so it meets, which makes the history good sooner. The oracle is computed on")
print("the PLAIN future, so a mechanism that changes its own future can even commit earlier than it.\n")

# live schedule
t0 = sc.release_times[sc.switch_job]
mech = Mechanism(tasks, tg, old, new, et, sc.switch_job, oth)
span = getattr(mech, "_span", 60)
horizon = t0 + span + 2 * new.k * tasks[tg].T
plain = simulate(tasks, horizon, exec_time=et)
prep = simulate(tasks, horizon, priority=mech.priority, exec_time=et)
lo_t, hi_t = max(0, t0 - 12), min(horizon, t0 + 56)


def rows_for(run, name):
    lines = [f"  {name}"]
    for i in range(len(tasks)):
        cells = "".join(("#" if run.ran[t] == i else ".") for t in range(lo_t, hi_t))
        lines.append(f"   {('task '+str(i)+(' (target)' if i == tg else '')).ljust(18)} |{cells}|")
    ruler = "".join(str((t // 10) % 10) if t % 10 == 0 else " " for t in range(lo_t, hi_t))
    lines.append(f"   {('tick '+str(lo_t)).ljust(18)} |{ruler}|  (# = running, . = other; digits = tens of the tick number)")
    rel = "".join("R" if any(j.release == t for j in run.jobs if j.task == tg) else " " for t in range(lo_t, hi_t))
    lines.append(f"   {'target releases'.ljust(18)} |{rel}|")
    req = "".join("^" if t == t0 else (("C" if mres.t_commit == t else " ") if name.startswith("with") else " ") for t in range(lo_t, hi_t))
    lines.append(f"   {'request ^  commit C'.ljust(18)} |{req}|")
    return lines


print("Live schedule around the request (one row per task, one column per tick):")
blocks = [rows_for(plain, "plain fixed priority"), rows_for(prep, "with the preparation mechanism")]
if ANIM and sys.stdout.isatty():
    print("(animating; Ctrl-C to skip)")
    try:
        for upto in range(lo_t, hi_t + 1, 2):
            out = []
            for run, name in ((plain, "plain fixed priority"), (prep, "with the preparation mechanism")):
                lines = [f"  {name}"]
                for i in range(len(tasks)):
                    cells = "".join(("#" if run.ran[t] == i else ".") for t in range(lo_t, upto)).ljust(hi_t - lo_t)
                    lines.append(f"   {('task '+str(i)+(' (target)' if i == tg else '')).ljust(18)} |{cells}|")
                out += lines
            print("\n".join(out))
            time.sleep(0.12)
            if upto < hi_t:
                print(f"\033[{len(out)}A", end="")
    except KeyboardInterrupt:
        pass
for b in blocks:
    print("\n".join(b)); print()
print("Target outcomes with the mechanism (oldest first):", mres.target_outcomes[:sc.switch_job + 14],
      f"  <- request at job {sc.switch_job}")

# ------------------------------------------------------------------ part 4
part(4, "Quick experiment: 3,000 seeds, all policies, then the summary table")
scfg = json.load(open(cfg_path))
t_start = time.time()
out_csv = run_experiment(scfg, RES)
print(f"Ran in {time.time()-t_start:.1f} s. Raw results: {out_csv}")
rows = list(csv.DictReader(open(out_csv)))
allk = [r for r in rows if r["policy"] != "-"]
safe_seeds = {r["seed"] for r in allk if r["policy"] == "oracle" and r["delay_d"] not in ("", None)}
kept = [r for r in allk if r["seed"] in safe_seeds]
skipped = [r for r in rows if r["policy"] == "-"]
print(f"{len({r['seed'] for r in allk})} scenarios kept, {len(skipped)} seeds skipped (reasons are recorded, never hidden).")
print(f"Table below = the {len(safe_seeds)} scenarios where a safe commit exists (as in Table 7.1 of the report).\n")
agg = {}
for r in kept:
    a_ = agg.setdefault(r["policy"], {"n": 0, "d": [], "v": 0})
    if r["delay_d"] not in ("", None):
        a_["n"] += 1
        a_["d"].append(float(r["delay_d"]))
        a_["v"] += 1 if r["crossing_violations"] not in ("", "0", None) else 0
table([["policy", "committed", "mean delay", "with a crossing violation"]] +
      [[p, v["n"], f"{sum(v['d'])/len(v['d']):.2f}" if v["d"] else "-", v["v"]] for p, v in agg.items()], [16, 12, 14, 26])
pair = {}
for r in kept:
    if r["policy"] in ("mechanism", "formula_rob") and r["delay_d"] not in ("", None):
        pair.setdefault(r["seed"], {})[r["policy"]] = float(r["delay_d"])
both = [v for v in pair.values() if len(v) == 2]
if both:
    print(f"\nPaired on the {len(both)} scenarios where both committed: mean delay mechanism "
          f"{sum(v['mechanism'] for v in both)/len(both):.2f} vs robust formula {sum(v['formula_rob'] for v in both)/len(both):.2f} jobs.")
print("(3,000 seeds is a quick check. The full run uses 40,000 seeds: python run_experiments.py --full)")

# ------------------------------------------------------------------ part 5
part(5, "Where everything is")
print(f"Results folder: {os.path.abspath(RES)}")
for f in ["h1_summary.md", "mech_summary.md", "exec_var_summary.md", "thm5_compare.txt", "lemma_checks.txt",
          "f5_no_commit_split.md", "f5_anomaly_breakdown.md", "tables.md", "m1_running_example.txt"]:
    if os.path.exists(os.path.join(RES, f)):
        print("  ", f)
print("   plots/fig1..fig6 *.png  and  CAPTIONS.md   (figures used in the report)")
print("   mech.csv, h1.csv, exec_var.csv  (raw rows)   *.config.json  (the JSON that produced each CSV)")

if TESTS:
    part(6, "Correctness tests")
    suite = unittest.defaultTestLoader.discover("tests")
    unittest.TextTestRunner(verbosity=1).run(suite)
print("\nDemo finished.")
