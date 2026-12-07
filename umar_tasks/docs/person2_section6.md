# Section 6 input: experimental methodology (Person 2, Umar Farooq)

Every number below is in a file under `results/` or `configs/`; the file is named in brackets.

## 6.1 Model and what it preserves
Single core, fixed priority (task index 0 highest), preemptive, unit ticks, job-continue (a late job runs to completion; its outcome is X if it finishes after its absolute deadline), constrained deadlines, fixed offsets and periods, integer WCETs. Priority is a function `priority(job, state)` and execution time a function `exec_time(task, job, release)` so the mechanism and the execution-time models plug in without changing the engine [`a20/engine.py`]. Assumptions A1–A5 are those of Person 1's Definitions Sheet; one of them (A5, the switch at an idle instant) is enforced in the scenario builder [`a20/scenarios.py`].

## 6.2 Workload
- **Task sets:** Person 1's random distribution (2–4 tasks, periods from {2,3,4,5,6,8,10,12,24}, C in [1,T], D in [C,T], random offsets, U ≤ 1, priority = index), so results are comparable with her scripts [`a20/tasks.py::generate_person1_style`]. A UUniFast generator also exists but was not used for the reported results.
- **Transient and history:** one random overload per scenario (random task, window, extra of 1–4 ticks); the target is task 1. The switch request is issued after the overload window ends and at a theory idle instant, so every earlier outcome is known (assumptions A3, A5) [`a20/scenarios.py`].
- **Kept scenarios:** the history must satisfy the old contract, have at least k′−1 outcomes and contain at least one miss in its last k′−1 outcomes (otherwise the switch is trivially safe). Rejected seeds are counted by reason, not silently dropped [`results/h1_summary.md`].
- **Contract pairs (8, chosen by seed modulo 8):** (2,6)→(1,4), (2,4)→(1,4), (3,8)→(1,5), (2,5)→(1,3), (3,6)→(2,5), (2,5)→(1,4), (4,8)→(2,6), (3,7)→(1,6). Requests that do not tighten the contract are skipped and counted [`configs/h1.json`, `configs/mech.json`].
- **Size:** 40,000 seeds per experiment; 1,658 scenarios kept; in 713 of them a safe commit exists on the plain future; in the remaining 945 the plain-FP future itself breaks the new contract (604) or the simulated stream is too short (341). These are reported separately, never dropped [`results/h1_summary.md`].
- **Why these choices:** random sets of this size keep hyperperiods small and let the oracle be computed exactly; they are not a claim about real workloads. The generator was chosen to match Person 1's checks, not tuned on any results.

## 6.3 Policies compared (all on the same scenario, i.e. paired)
`reset_history` (unsafe baseline: commit at once), `wait_k` (commit after k′ more jobs), `formula_opt` (commit when the optimistic condition holds; unguarded), `formula_rob` (commit when the robust condition holds), `oracle` (exact earliest safe commit computed on the known future; it uses information an online system would not have), `mechanism` (preparation mechanism, `docs/mechanism.md`) [`a20/policies.py`, `a20/mechanism.py`]. The formula policies run online on the true history. Each policy sees the same history; the future of the baselines is the plain-FP future, the mechanism boosts and so changes its own future, which is why delay against the oracle is only indicative.

## 6.4 Metrics
Request-to-commit delay in jobs (the mechanism's delay includes jobs spent waiting for an idle instant, the other policies report that wait in ticks separately); crossing violations (a window ending at commit … commit+k′−2 with more than a′ misses); any violation after the commit; jobs of other tasks lost to boosting; operation counts (priority-function calls and look-ahead replays per scenario) [`results/tables.md`, `results/mech_summary.md`]. No wall-clock time is reported.

## 6.5 Validation before the experiments
54 tests, all passing [`results/*_test_output.txt`]: hand-derived vectors; exhaustive checks (4,800 cases for the safety formulas and delays, 5,236 for the harder-than formula); a brute force that enumerates futures; Person 1's simulator copied verbatim into `tests/reference_person1.py` and compared with my engine on 600 runs (0 mismatches); determinism (same config gives byte-identical CSV). What the validation does not cover: Person 1's Lemmas 2–4 and Theorems 4–5; the reduction used in one brute-force check is my own argument; finite checks are not proofs [`docs/handoff_to_person1.md`].

## 6.6 Repetitions, spread and pairing
No repeated random draws: each scenario is a fixed seed, and all policies run on the same scenario (paired). Differences are reported as counts and means over scenarios; **no confidence intervals or significance tests were computed**. For E4a the exact and reduced runs of one scenario are paired (same releases, same overload, same seed for the reduced times) [`a20/exec_var.py`].

## 6.7 Environment and reproduction
Python 3.13 (3.10 or newer needed), standard library only, except `matplotlib` 3.11.2 for the figures. Linux container. Commands from `umar_tasks/`: `python3 -m unittest discover -s tests`; `python3 -m a20.experiments configs/<name>.json`; `python3 -m a20.analyze_h1`; `python3 -m a20.analyze_mech`; `python3 -m a20.exec_var configs/exec_var.json && python3 -m a20.analyze_exec_var`; `python3 -m a20.plots`. Configs saved next to each CSV: `results/<name>.config.json`. Run times: H1 about 70 s, mechanism experiment about 2 min, E4a about 4 min.

## 6.8 Not tuned, and held-out
Nothing was tuned on the results; the mechanism's defaults (urgency, exact look-ahead) were fixed before the experiments. There is no separate held-out workload.
