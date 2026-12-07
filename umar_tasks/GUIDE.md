# GUIDE: what was done for Umar (running log)

This file is updated after every task. For each task: inputs read, what was built, how to
re-run the check, the result, and anything that needs a decision. Work is done by Claude
on Umar's behalf; Umar should read each section before using the output in the report.

Plan: `../plan.md`. Decisions: `decisions.md`. Run everything: see `README.md`.

---

## A1 -- Agreement round  (status: message sent, replies pending)
- Umar texted Fakhiha and Yumna on 2026-12-07. D1 (test both) and D3 (exact WCET + below-WCET experiment) are decided; D2 and D4-D9 run on defaults until they answer.
- Nothing to run. When replies arrive, update `decisions.md` and tick A1 in `../plan.md`.

## A2 -- Repo skeleton
- Inputs read: plan section "Conventions" and task A2.
- Deviation from the plan, as Umar asked: all code lives in `umar_tasks/` (plan said repo root).
- Built: `a20/` package, `tests/` (with `__init__.py`), `results/`, `docs/`, `decisions.md`, `README.md`, this guide.
- Check: `python3 -m unittest discover -s tests -v` passes and `python3 -c "import a20"` works from `umar_tasks/`.

## B1 -- Contract and stricter_than()  (DONE)
- Inputs read: plan task B1 and section 2 ("Stricter test vectors"); Fakhiha's `thm5_theorem5_check.py` and the Definitions Sheet Sections 1-2.
- Built: `a20/contract.py` (`Contract`, `satisfies`, `window_miss_counts`, `stricter_than` = Bernat Thm 5 formula, `min_met_in_window` = our own dynamic programme, `stricter_than_bruteforce`, `stricter_than_bruteforce_full`); `tests/test_B1_contract.py`; `tests/reference_person1.py` (verbatim copy of her `min_ones` and `formula`, attribution inside; copying is under the default of decision D9).
- Check: `python3 -m unittest tests.test_B1_contract -v` (saved output: `results/B1_test_output.txt`).
- Result: all plan test vectors correct, including reflexive and `(1,3)` / `(2,7)` incomparable in both directions. (a) formula vs `min_met_in_window` over m<=8, q<=14: **5,236 cases, 0 mismatches** (same count as hers); our `min_met_in_window` equals her `min_ones` everywhere. (b) formula vs our word brute force over new.k<=6, old.k<=10: 1,155 pairs, 0 mismatches. (c) the reduction used in (b) vs enumerating all sequences of length old.k+2*new.k for k<=4: 100 pairs, 0 mismatches.
- Note: one test of mine failed first because I mis-derived by hand the window counts of `MXMMXMMM` (correct: 1,2,1,1,1). The code was right; the expected value in the test was fixed.
- Limits: check (b) rests on our own reduction argument (stated in the docstring) and (c) is finite-length evidence, not a proof. The "padding with met jobs" convention is the one Fakhiha's script uses; we did not read Bernat's thesis.

## B2 -- History, safety checks, d_opt / d_rob  (DONE)
- Inputs read: plan task B2, Definitions Sheet Sections 3-6, Fakhiha's `safety_closed_forms_check.py`.
- Built: `a20/history.py` (`History` bitmask with `misses_last`, `trailing_met`, optional `maxlen`; closed forms `safe_optimistic`, `safe_robust`, `safe_under_mu` (Theorem 1), `d_opt`, `d_rob`; brute force `crossing_ok`, `safe_bruteforce`, `d_bruteforce`); `tests/test_B2_history.py`. Both assumptions are implemented (decision D1: test both).
- Re-run: `python3 -m unittest tests.test_B2_history -v` (output in `results/B2_test_output.txt`).
- Results: running example MXX, (2,4)->(1,4): d_opt=2, d_rob=3, closed forms equal brute force. Exhaustive check (k'=2..6, every a', history lengths k'-1..k'+2): **4,800 cases, 0 mismatches** (safety, d_opt, d_rob, d_opt<=d_rob, robust => optimistic, safe iff delay 0). Theorem 1 vs brute force over 3,000 random future sets: 0 mismatches. Old-contract-filtered run (histories that satisfy some old (a,k), k=2..6): 32,558 triples, 0 mismatches.
- Open point: the plan expected 18,836 for the filtered run (from Fakhiha's ranges). My count is 32,558 because I enumerate every old contract (k=2..6) a history satisfies, not her exact ranges, so the numbers are not comparable. Both show 0 mismatches. I did not try to reproduce her exact count.

## B3 -- History representations  (DONE)
- Built: `a20/representations.py`, `tests/test_B3_representations.py`, `docs/history_representations.md`. Re-run: `python3 -m unittest tests.test_B3_representations -v` (output `results/B3_test_output.txt`).
- Result: bitmask/ring buffer decide both rules (47,616 cases, 0 mismatches); jobs-since-last-miss decides the robust rule for every a' (23,808 cases, 0 mismatches) but not the optimistic rule; job-class index same, capped; DBP distance of one contract does not carry over (28 pairs found).
- Correction to Guide 2 stated in the doc (robust works for all a', not only a'=1). Tell Yumna (decision D5).
- My first DBP test used (2,4)->(1,4) and found no counterexample: the distance happens to be enough there. I changed the example to (1,6).

## C1 -- Task model and generators  (DONE)
- Built: `a20/tasks.py` (`Task`, `utilisation`, `hyperperiod`, `generate_taskset` with UUniFast + nudging of C, `generate_person1_style` = her distribution), `tests/test_C1_tasks.py`. Re-run: `python3 -m unittest tests.test_C1_tasks -v`.
- Result: same seed gives identical sets; 1,000 sets satisfy D<=T, C>=1, 0<=offset<T, U<=1, priority = index and periods sorted; person1-style sets satisfy C<=D<=T, U<=1, 2-4 tasks, her period list.
- Issue found: plain `round(u*T)` with C>=1 biased mean U upward (n=4, target 0.7 gave 0.79, more than the 0.05 allowed). Fix: after rounding, nudge C by +-1 toward the target. Now n=4: target 0.7 -> 0.717, 0.9 -> 0.902.
- Known limit: for low targets with many short-period tasks (n=4, target 0.5 gives about 0.565) U cannot go below sum(1/T). Acceptance (within 0.05) holds for targets 0.7 and 0.9; use targets >= 0.7 or fewer tasks in experiments, or widen the period range.
- Her generator note: my `generate_person1_style` redraws periods when U>1 exactly as in her script, but draws Cs and Ds in a different order, so it matches her distribution, not her exact sets for a given seed.

## C2 -- Fixed-priority engine, job-continue  (DONE)
- Built: `a20/engine.py` (`simulate(tasks, horizon, priority=..., exec_time=...)` returning a `Run` with jobs, per-task outcome strings, `idle_instants()` (theory: no carried work before releases), `idle_ticks_strict()` (her notion), `max_response`); `tests/test_C2_engine.py`; her `simulate` copied verbatim into `tests/reference_person1.py`. Re-run: `python3 -m unittest tests.test_C2_engine -v` (about 6 s).
- Results: Guide 1 example (C1/T4, C2/T6, C3/T12): all jobs M over 24 ticks, max response of the lowest task = 10. Job-continue (C=3,T=4,D=2): all X, finish = release+3. Single task C=1,T=4: strictly idle at ticks 1,2,3 of each period. Deterministic. **Cross-check against her simulator: 300 Fakhiha-style sets, each with and without an overload, horizon 40 x hyperperiod = 600 runs; 0 outcome mismatches and 0 mismatches in per-tick pending work and idle ticks.**
- Priority is a function `priority(job, state)` (default task index) so PM2 can plug in; execution time is a function `exec_time(task, job, release)` so C3 can plug in models/overload.
- Notes: (1) My first expected value for `idle_instants` in the single-task test was wrong (I forgot a job that finishes inside its tick leaves no carried work, so every tick is an idle instant under the theory definition while only ticks 1-3 are strictly idle). Fixed the test. (2) The job-continue test uses a duck-typed task because `Task` requires C <= D (her sets also have C <= D).

## C3 -- Execution-time models and overload injector  (DONE)
- Built: `a20/execmodels.py` (`ExactWCET`, `RandomBelowWCET(seed, low_frac, p_overrun, overrun_frac)`, `inject_overload(base, task, t_lo, t_hi, extra)` stackable), `tests/test_C3_execmodels.py`. The engine hook already existed from C2 (`exec_time=` argument). Re-run: `python3 -m unittest tests.test_C3_execmodels -v`.
- Models depend only on (seed, task, job), not on call order, so the same scenario can be replayed at exact WCET and at reduced times (needed for E4a).
- Results: `ExactWCET` reproduces the default engine output exactly on 100 sets; `RandomBelowWCET` reproducible, always in [1, C], order independent; with p_overrun=0 never above C; overrun gives C + ceil(overrun_frac*C). Overload semantics match hers (released in [t_lo, t_hi)).
- Example on the C2 task set (C1/T4, C2/T6, C3/T12): overload on task 0, releases in [0,12), extra 2 -> 4 X jobs; the last missed job finishes at tick 30, i.e. 18 ticks after the overload window ends, and there is no X afterwards (checked to tick 240). Without overload task 0 has 60 M and 0 X.

## C4 -- Window checker and scenario builder  (DONE)
- Built: `a20/scenarios.py` (`violations`, `Scenario`, `build_scenario` returning `(scenario, None)` or `(None, reason)`, `count_rejections`), `tests/test_C4_scenarios.py`. Re-run: `python3 -m unittest tests.test_C4_scenarios -v`.
- `violations("MXXMM", Contract(1,4))` = [3, 4] (hand derivation is in the test, plus three more cases).
- Overrides: `history_override="MXX"` gives history exactly `MXX`; `future_override` is stored on the scenario for C5/C6. The override path also applies the same checks (too short, old contract violated, trivially safe).
- Result for 200 seeds on Fakhiha-style sets, target = task 1, old (2,6) -> new (1,4): kept 26, rejected 174 (old_violated 65, too_short 29, trivially_safe 80). Every kept history satisfies the old contract (when it has >= k outcomes), has >= k'-1 outcomes and an X in its last k'-1 outcomes. Same seed gives the same scenario.
- Important for later experiments: the yield depends strongly on the target's priority. Task 0 (highest priority) almost never misses: with UUniFast sets (3 tasks, U 0.85) and task 0 I kept 0 of 200 (160 trivially safe). Task 1 or lower-priority targets, or more seeds, are needed. E1 should say which target index and how many scenarios were kept.
- Design choices (mine, not from the plan): one random overload per scenario (random task, window start in [0, horizon/4], length up to horizon/6, extra 1-4); switch point = random job index of the target; the switch is not forced to an idle instant (assumption A5 is dealt with in later tasks).

## C5 -- Baseline policies and oracle  (DONE)
- Built: `a20/policies.py` (`reset_history`, `wait_k`, `formula_opt`, `formula_rob`, `oracle`, `run_all`, `applicable` for D4), `tests/test_C5_policies.py`; `Scenario` now also stores release times and idle instants. Re-run: `python3 -m unittest tests.test_C5_policies -v`.
- Design choice (mine): the two formula policies run **online**: at each job c >= s they test the true history seq[:c] and commit at the first c where their condition holds. With an all-M future this equals the static closed forms (tested on 300 random cases). Reason: in simulated scenarios the extra jobs can miss, and the static `d` would then be computed for a history that does not exist.
- Running example (MXX, (2,4)->(1,4), future all M): formula_opt 2, formula_rob 3, wait_k 4, reset 0 with **2 hidden violations**, oracle 2 (inside the required 2..3). With future MMMXXMMM: formula_opt commits at delay 2, its assumption fails and it gets a violation; formula_rob commits at 3 and gets a crossing violation only because the new jobs themselves have 2 misses in their first 4 (the robust assumption is broken).
- 200 random scenarios (six contract pairs, Fakhiha-style sets, target task 1): 184 tightening requests + 16 skipped (not tightening, D4). Oracle never earlier than d_opt (0 cases). Of the 184, the oracle found a safe commit in only 65; 70 had no safe point because the plain-FP future itself violates the new contract (the task set cannot sustain it even without the transient), and 49 had too short a future. Among the 65: `formula_opt` assumption failed in the cases counted in the output (see `results/C5_test_output.txt`), 0 robust crossing violations unexplained by the new jobs' own window.
- **Warning for E1/E3:** about 65% of random scenarios have no safe commit at all. Experiments must filter (or report separately) scenarios where the steady-state future satisfies the new contract, otherwise every policy looks "unsafe" for reasons unrelated to the transition. Oracle reports `future_violates_new` / `future_too_short` for those.
- Job-index oracle only: idle-instant wait is reported per policy as `wait_for_idle` (ticks from the commit job's release to the next theory idle instant), not used to restrict the oracle (decision D2 default).

## C6 -- Milestone M1: running example  (DONE)
- Built: `a20/m1.py` (run `python3 -m a20.m1` from `umar_tasks/`), `tests/test_C6_m1.py`, output `results/m1_running_example.txt`.
- Exact numbers reproduced. d = 0: misses already in old part 2, 2, 1 against limit 1, room -1, -1, 0. d = 2 (history MXXMM): 1, 0, 0, room 0, +1, +1. Delays: d_opt = 2, d_rob = 3, wait_k = 4, reset = 0 with 2 hidden violating windows, oracle 2 on the all-met future.
- Full test suite (`python3 -m unittest discover -s tests`) passes.
- To do: send `results/m1_running_example.txt` to Yumna and Fakhiha (this is the Dec 9 deliverable and the input to F1).

## PM1 -- Preparation-mechanism design note  (DRAFT, awaiting confirmation)
- Written with the plan defaults D5 and D6: `docs/mechanism.md` (pseudocode for steps 1-5, worked run on MXX, guarantee per mode, limits). Fakhiha and Yumna have NOT confirmed yet; the confirmation block at the bottom is empty.
- Found while writing: the plan's D5 text says "urgency <= 0 means blocked", but the optimistic condition m_{k'-1}(h) <= a' means urgency = a' - m >= 0 is safe. Blocked is urgency < 0. Plan text corrected; tell Fakhiha.

## PM2 -- Mechanism implementation  (DONE, on defaults D5/D6)
- Built: `a20/mechanism.py` (`Mechanism` = stateful priority function for the engine, `run_mechanism(...)` returning a `MechResult` with commit job/mode/delay, boosted and refused jobs, log, jobs of other tasks hurt, operation counts, crossing violations, first-k'-1-met flag, d_opt, d_rob, and other tasks' contract violations with and without the mechanism). Tests: `tests/test_PM2_mechanism.py`. Re-run: `python3 -m unittest tests.test_PM2_mechanism -v` (about 4 s).
- How it works (matches `docs/mechanism.md`): decisions at each target job release; commit only when every earlier target job has finished and the instant is an idle instant; mode `robust` if the robust condition holds, mode `optimistic-guaranteed` if the optimistic condition holds and a replay of the run (look-ahead, D6) shows the next k'-1 target jobs meet; otherwise boost the job if the admission guard passes (replay with the boost must not make other tasks break their contracts more than the replay without it).
- Example (tasks (C2,T5,D5) and (C3,T6,D4), target = second task, history XMMXX ending in MXX, (2,4)->(1,4)): boosts jobs 5 and 6; at job 7 the optimistic condition holds but the look-ahead says the next 3 jobs would not all meet, so it boosts job 7 as well; commits `robust` at job 8, delay 3 (d_opt 2, d_rob 3, inside [d_opt, d_rob]).
- 200 random scenarios (four contract pairs, Fakhiha-style sets, target task 1), numbers AFTER the fix described under PM3: committed 116 (41 optimistic-guaranteed, 75 robust), never committed 84. **Delay below d_opt: 0. Delay below d_rob: 28 of 116.** Optimistic-guaranteed mode: the first k'-1 new jobs met in all 41. 30 crossing violations, all in robust mode and all explained by the new jobs' own k'-window having more than a' misses (no unexplained case). Guard: 0 scenarios where another task broke its own contract more often than without the mechanism. Boosts 1,259, refused by guard 582, 3,971 replays.
- **Honest caveats:** (1) 84 of 200 never committed: mostly no idle instant occurs at a target release (high utilisation, A5) or the new contract cannot be sustained; I did not separate the two reasons yet (E1/E3 should). (2) "Others hurt" counts jobs (272 over the 200 scenarios) that missed with the mechanism but not without it. Many are within the other tasks' contracts; the guard only protects the contract, not individual jobs. (3) Other tasks' "current contracts" in these tests are my choice: (a,6) with a = the most misses the task shows in any 6-window of its plain run. (4) Operation count is total priority calls (80,692 over the 200 runs); a per-decision figure is still to be reported in E3. (5) The look-ahead is a replay from tick 0 with the decisions so far, exact only for the known execution-time model.

## PM3 -- Admission-guard test  (DONE)
- Built: `tests/test_PM3_guard.py`. Hand-built case: tau0 = (C2,T4,D4) with contract (0,4) (no misses allowed), target tau1 = (C3,T6,D6) whose plain outcomes are XMXMXM..., request (2,4)->(1,4) at job 3 (history XMX).
- Guard ON: boosting the harmful jobs (4, 6, 8, ...) is refused (the harmless odd jobs are boosted); tau0 breaks its contract 0 times (0 without mechanism); the switch never commits within the horizon, i.e. the commit is delayed. Guard OFF: boosts jobs 3, 4, 5, commits `robust` at delay 3, but tau0 breaks its contract in 5 windows (0 without the mechanism; jobs 6 and 7 of tau0 miss). Both outcomes asserted: the guard matters.
- **Bug found by this test (in my PM2 code):** when the optimistic condition held but the instant was not idle or the look-ahead failed, my code only waited and did not boost, which contradicted `docs/mechanism.md` (that case should keep preparing). Fixed: it now boosts unless the robust condition already holds (then it only waits for an idle instant). PM2 numbers above are the ones after the fix (before: 84 commits, after: 116).

## E1 -- Experiment harness  (DONE)
- Built: `a20/experiments.py`, `configs/smoke.json`, `tests/test_E1_harness.py`. Run an experiment: `python3 -m a20.experiments configs/<name>.json` (from `umar_tasks/`); writes `results/<name>.csv` and `results/<name>.config.json`.
- Config keys: name, generator (`person1` or `uunifast` with n_tasks and u_target), seed_start, seed_count, target_index, contract_pairs (pair chosen by seed modulo the list), exec_model (`exact` or `below_wcet` with low_frac), include_mechanism.
- CSV columns: `scenario_id, seed, old, new, policy, delay_d, wait_for_idle, hidden_violations, skipped_reason, mode, opt_assumption_held, history, d_opt, d_rob, steady_ok` (the first eight asked for by the plan appear in it; the rest are extras). Rejected scenarios get one row with policy `-` and the reason (old_violated, too_short, trivially_safe, not_tightening). `steady_ok` = the plain-FP future satisfies the new contract on its own (needed to filter out scenarios with no safe commit, see C5).
- Check: the smoke config run twice gives byte-identical CSVs (also across processes with different PYTHONHASHSEED: same sha256), and the config is saved next to the CSV. Smoke run: 40 seeds, 5 scenarios kept (18 trivially safe, 10 old contract violated, 7 too short): the yield is low, so real experiments need a few thousand seeds.
- Notes: for the mechanism row, `hidden_violations` = windows after the commit breaking the new contract; `delay_d` counts jobs including any wait for an idle instant.

## E2 -- Experiment H1  (DONE, exact-WCET mode)
- Built: `configs/h1.json` (40,000 seeds, Fakhiha-style sets, target task 1, 8 contract pairs, horizon at least 400 ticks, no mechanism), `a20/analyze_h1.py`. Re-run: `python3 -m a20.experiments configs/h1.json && python3 -m a20.analyze_h1` (about 70 s). Outputs: `results/h1.csv`, `results/h1.config.json`, `results/h1_summary.md`.
- **Result (exact WCET):** 1,658 scenarios kept; the oracle found a safe commit in 713 (945 had none: 604 because the plain-FP future itself violates the new contract, 341 because the simulated future was too short). In those 713: **oracle below d_rob in 637 (89.3%)**, mean gap 1.76 jobs, max 5; **oracle exactly at d_opt in 704 (98.7%)**; oracle below d_opt in 0 (no bug); oracle above d_rob in 2 (both (2,5)->(1,3), where the real future itself breaks the new contract after the switch). Plain fixed priority: after a commit at d_opt the first k'-1 new jobs all meet in 48.2% of the 713; only 9 (1.3%) of the commits had a violation (a' >= 1 lets some of the new jobs miss without a violation).
- Verdict: H1 supported in exact-WCET mode only, inconclusive until E4. The oracle uses the exact future, which an online system would not have. Also note: with the switch at an idle instant after the transient, the exact future is mostly all-met, so the oracle sits at d_opt almost always; that says the optimistic bound is tight when nothing goes wrong, not that it is safe.
- **Two design flaws I found and fixed while running E2 (they change the earlier C4/C5/PM2 numbers):**
  1. `build_scenario` chose the switch point at a random job, possibly *before* the overload, so the transient that causes the misses happened after the request (violating A3). A first E2 run therefore showed oracle delays up to 200 jobs and 21% of scenarios with the oracle above d_rob. Now the switch job must be released after the overload window ends **and** at an idle instant (A3 and A5), so every earlier outcome is known. New rejection reason `no_idle_switch`.
  2. The oracle could pass "trivially" by committing near the end of the finite stream, where few windows remain. It now requires 3 x k' outcomes after the commit.
  Re-run numbers: C4 (200 seeds, old (2,6)->(1,4)): kept 14 (49 old violated, 4 too short, 77 trivially safe, 56 no idle switch); C5: oracle found in 38 of 186; PM2: committed 165 of 200 (92 optimistic-guaranteed, 73 robust), 90 below d_rob, 0 below d_opt, 0 guard leaks, 24 crossing violations (all explained by the new jobs' own window). The numbers I gave you for C4, C5 and PM2 earlier are superseded by these.

## E3 -- Mechanism vs baselines  (DONE, exact WCET)
- Built: `configs/mech.json` (same 40,000 seeds and 8 contract pairs as H1, mechanism included), `a20/analyze_mech.py`; the harness now also writes `crossing_violations, others_hurt, boosts, refused, ops, replays`. Re-run: `python3 -m a20.experiments configs/mech.json && python3 -m a20.analyze_mech` (about 2 min). Outputs: `results/mech.csv`, `results/mech.config.json`, `results/mech_summary.md`.
- Result, 1,658 scenarios kept; the 713 where the oracle found a safe commit (mean delay in jobs; share of commits with a crossing violation): reset_history 0.00, 5.8%; wait_k 4.92, 0%; formula_opt 0.09, 1.0%; formula_rob 1.87, 0% (committed in 618 of 713); mechanism 1.20, **0%** (committed in 655); oracle 0.19.
- Over ALL 1,658 kept scenarios (including those whose plain future cannot sustain the new contract): reset 40.8% crossing violations, formula_opt 34.9%, formula_rob 5.4%, mechanism 9.1%, wait_k 33.0%. In this wider set `formula_opt`'s optimistic assumption failed in 67.9% of its commits.
- Mechanism by mode: `optimistic-guaranteed` 525 commits, mean delay 0.54, **0 crossing violations, first k'-1 jobs met in 525 of 525**; `robust` 886 commits, mean delay 3.11, 128 crossing violations (14.4%), all in scenarios where the new contract cannot be sustained anyway (0 in the steady-state-OK subset).
- Where it does not help: no commit at all in 247 of 1,658; guard refused a boost in 164 scenarios (123 never committed); mechanism delay longer than `formula_rob` in 100 of 825 comparable scenarios (shorter in 468, equal in 257); other tasks lost at least one job in 47 scenarios (101 jobs; the guard protects contracts, not individual jobs). Cost: 17.1 look-ahead replays per scenario on average, each re-simulating the full run, so an online version needs a cheaper admission test.
- Reading: inside the scenarios that can be switched at all, the mechanism commits sooner than `formula_rob` with the same safety (mean delays 1.20 vs 1.87 over different committed sets; paired over the 576 scenarios where both committed: 0.90 vs 1.88), but it is slower than the unsafe `formula_opt` and the oracle. This is exact-WCET evidence only; E4 must repeat it with variable execution times.

## A4 -- Sustainability note  (DONE as my own proof; NOT yet reviewed by Fakhiha)
- `docs/sustainability_note.md`: precise claim (single core, fixed priority, preemptive, work-conserving, job-continue, fixed releases, integer times: if every execution time is reduced, no job finishes later; hence no met job becomes missed and no window gains a miss), a proof by monotonicity of the backlog recursion for the jobs of equal or higher priority, the scope limits (plain fixed priority only, not the mechanism), the citation status and an empty review line for Fakhiha.
- Citation status: I tried to open Baruah and Burns (RTSS 2006) but the network proxy refused the host (403). So the paper was NOT read. The note says so and tells readers not to cite it for this claim.
- Per the plan: the paper wording stays "in N tested scenarios ..." and the Definitions Sheet "not proven" lines may only be changed after Fakhiha reviews the proof.

## E4a -- Execution times below WCET  (DONE; E4b overruns NOT done)
- Built: `a20/exec_var.py`, `a20/analyze_exec_var.py`, `configs/exec_var.json`, `tests/test_E4_exec_var.py`; run `python3 -m a20.exec_var configs/exec_var.json && python3 -m a20.analyze_exec_var` (about 4 min). Outputs: `results/exec_var.csv`, `results/exec_var.config.json`, `results/exec_var_anomalies.json`, `results/exec_var_summary.md`.
- Design: same 1,658 scenarios as H1/E3. Reduced run: every job released at or after the request takes a uniform integer in [ceil(0.5*C), C]; history and the overload transient unchanged (the transient exceeds WCET by definition, so it is the given event, not a reduced time). A second "full" variant reduces every non-overload job, also before the request, to check the proof.
- **Plain fixed priority: 0 jobs worse and 0 jobs finishing later, in both variants, over all 1,658 scenarios** (11,966 jobs improved after the request; 33,220 in the full variant). Matches the A4 proof.
- Policies: oracle delay shorter at reduced times in 2, never longer; `formula_rob` shorter in 25, never longer; `formula_opt` shorter in 6. Optimistic assumption held in 479/1,494 (exact) vs 835/1,494 (reduced).
- **Mechanism: not safe to assume it carries over.** 108 of 1,658 scenarios (414 jobs in total) have at least one job that is missed at reduced times but met at exact times, because shorter times change the history and so the boosts and commit decisions. Commit delay: shorter in 421, longer in 0, committed only at reduced times in 223 more. Crossing violations after commit 128 (exact) vs 54 (reduced). Optimistic-guaranteed mode: first k'-1 new jobs met in 968 of 968 at reduced times. The anomalies are saved with seeds for replay.
- Not yet analysed: whether the 414 anomalous jobs are target jobs or other tasks' jobs, and whether any of them breaks a contract (not just a job). That is needed before the paper says anything about the mechanism below WCET.

## E5 -- Plots and tables  (DONE)
- Built: `a20/plots.py`. Run `python3 -m a20.plots` (needs `matplotlib`, installed with `pip install matplotlib`; allowed for plots only, decision D8 default; everything else stays standard library). Reads only `results/h1.csv`, `results/mech.csv`, `results/exec_var.csv`; writes `results/tables.md` (5 tables) and `results/plots/fig1..fig6*.png` plus `results/plots/CAPTIONS.md` (one line per figure naming its source CSV).
- Figures: 1 delay per policy (box plots), 2 crossing-violation share per policy (the reset baseline is the unsafe one), 3 histogram of d_rob minus oracle, 4 delay-vs-safety trade-off, 5 the MXX strip (d_opt 2, d_rob 3, wait_k 4, reset 0; computed with the closed forms), 6 mechanism at reduced vs exact times with the anomaly count.
- Check: re-running regenerates identical `tables.md` (same md5 on two runs) and identical PNGs (md5 checked for the six figures).
- Notes: the box plot and histogram show a few long outliers (oracle delays up to 42 jobs, d_rob minus oracle down to -41, scenarios where the future itself breaks the new contract for a long time); they are real rows of the CSV, not removed. The tables repeat the numbers of `h1_summary.md`, `mech_summary.md` and `exec_var_summary.md`; they agree.

## F1 -- Hand-off to Fakhiha  (DONE, awaiting her reply)
- Written: `docs/handoff_to_person1.md`: each of her claims marked re-confirmed independently / re-confirmed indirectly / partly tested / not tested, with the evidence file; the new evidence; three differences between her setup and mine (idle-instant definition, the 18,836 count, my switch-point rule); five questions (D5, D6, can the mechanism prove the first k'-1 jobs meet, review of the A4 proof, whether to implement Theorem 5). Her reply line at the bottom is empty.
- Not tested by me: Lemma 2, Lemma 3, Lemma 4, Theorems 4 and 5, Corollary 4, the post-transition half of Theorem 3. Lemma 1 is only covered indirectly through Theorem 1.
- To do: send her this file together with `results/m1_running_example.txt` (I cannot message her).

## F2 -- Write-up input for Yumna  (DONE, without an AI-assistance paragraph by request)
- Written: `docs/person2_section6.md` (methodology), `docs/person2_results_for_sections_7_8.md` (results A robust / B optimistic / C mechanism / D below WCET, limits, three slide notes), `docs/person2_section9_note.md` (contribution line only). Every file path cited in them exists; every number comes from a file under `results/`.
- The AI note was left out because Umar asked. The submission guidelines (section 09) say to "explain individual contributions and any AI assistance", and Part C.5 of `Research.pdf` already holds a short AI statement; the group should decide whether Section 9 must repeat it.
- Corrected while writing: my earlier "about 0.7 jobs sooner than formula_rob" compared means over different sets of committed scenarios. The paired figure over 576 scenarios is 0.90 vs 1.88 (about 1 job).
- No confidence intervals or significance tests were computed; Section 6 says so.

## F3. Theorem 5 "forever" check (Fakhiha's request, 2026-12-07)
- Written: `a20/forever.py` (`forever_check(tasks, contracts)`, `brute_forever`), independent of Person 1's script. Start from an empty processor with the given (residual) offsets, find the hyperperiod n0 and period p after which the pending-work state repeats, then test every window that starts in the first k0 + r jobs of each task. Exact for U <= 1, exact WCET, fixed priority, job-continue. Returns "not decided" for U > 1.
- Tests: `tests/test_F3_forever.py` (4 tests, `results/F3_test_output.txt`). Comparison: `python3 -m a20.thm5_compare` writes `results/thm5_compare.txt`.
- Result: on 600 random sets (offsets, 2-4 tasks, U <= 1) the check agreed with an 80-hyperperiod brute force and with Person 1's procedure run on her simulator in 600/600 sets (1,038 task contracts satisfied, 264 violated, 0 disagreements). Outcomes repeated with the predicted period in every case.
- On 135 E3-style scenarios the verdict for the target's new contract equals a 60-hyperperiod brute force in 135/135. It differs from the old `steady_ok` flag in 6: the flag looks only at the finite future of the real run, which is very short in those scenarios (1 to 10 jobs). So `steady_ok` is a finite-horizon proxy; the new check is the exact version. The H1/E3 numbers that use `steady_ok` were not recomputed.
- Not done: applying it inside the mechanism as a commit test, and certifying the other tasks' contracts after a commit.

## F4. Lemmas 2-4 tested directly (2026-12-07)
- Written: `a20/lemma_checks.py`, `tests/test_F4_lemmas.py` (`results/F4_test_output.txt`), output `results/lemma_checks.txt`.
- Lemma 3: 800 random sets (112 with U = 1), pending work never above the sum of WCETs (0 violations; the bound is reached exactly). Lemma 2: 684 runs with an injected transient, from the first theory idle instant after it the run equals a fresh start with the residual offsets, finish times identical (0 mismatches). Lemma 4: 1,200 cases with U < 1, an idle instant occurs within (W(X)+sum C)/(1-U) of the end of the overload, for the theory instant and for Person 1's stricter idle tick (0 violations; worst actual/bound 0.96 and 0.97).
- These are tests, not proofs.

## F5. The 247 no-commit scenarios and the 414 anomalous jobs (2026-12-07)
- Written: `a20/f5_analysis.py`; outputs `results/f5_no_commit_split.md`, `results/f5_anomaly_breakdown.md`.
- No-commit (247 of 1658, E3): condition never held in the stream 23 (the plain future itself breaks the new contract); condition held but no commit 224 (oracle found a commit in 58, none in 166). By the exact forever check, the plain-FP steady state from the request breaks the new contract in 163 of the 247 (72 of them waited for an idle instant at least once) and satisfies it in 84.
- Anomalous jobs (E4a mechanism, 414 jobs in 108 scenarios): 374 are target jobs after the commit, 1 target job before it, 39 jobs of other tasks. 198 lie near a window that breaks that task's contract at reduced times, 216 do not. The reduced run has more contract-violating windows than the exact run in 40 scenarios, fewer in 43, equal in 25.
