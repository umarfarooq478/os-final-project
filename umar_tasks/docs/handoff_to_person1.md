# Hand-off to Fakhiha Rameen (Person 1): what my code re-confirms, what is new, what is not tested

From: Umar Farooq (Person 2), 2026-12-07. All paths are relative to `umar_tasks/`. Re-run everything with `python3 -m unittest discover -s tests` (54 tests, about 20 s) and the experiments with `python3 -m a20.experiments configs/<name>.json`.

**Files to read first:** `results/m1_running_example.txt` (MXX, (2,4)→(1,4)), `results/h1_summary.md`, `results/mech_summary.md`, `results/exec_var_summary.md`, `docs/sustainability_note.md`, `docs/mechanism.md`, `results/tables.md`.

## 1. Your claims against my independent code

"Independent" means my code was written without copying your logic (my own DP, brute force or simulator). Where I copied your function on purpose it is marked.

| Your claim (Definitions Sheet) | Status | Evidence (file) |
|---|---|---|
| Bernat Thm 5 formula (harder-than) | **Re-confirmed independently** (own dynamic programme and own word-level brute force; also equals your `min_ones`, which I copied only as a reference) | `tests/test_B1_contract.py`, `results/B1_test_output.txt`: 5,236 cases vs DP, 1,155 contract pairs vs word brute force, 100 pairs vs full enumeration; 0 mismatches |
| Lemma 1 (crossing window count) | **Re-confirmed indirectly**: not tested as a stand-alone count; it is exercised through Theorem 1 | `tests/test_B2_history.py::Theorem1` |
| Theorem 1 (safety under an assumption) | **Re-confirmed**: closed form with μ(t) equals direct window checking on 3,000 random sets of futures | `tests/test_B2_history.py`, `results/B2_test_output.txt` |
| Corollary 1 (optimistic) and Corollary 2 (robust) | **Re-confirmed**: closed forms equal brute force over all futures, k′=2..6, every a′, history lengths k′−1..k′+2 (4,800 cases) and 32,558 (history, old contract, new contract) triples | `tests/test_B2_history.py` |
| Corollary 3 (sandwich) | **Re-confirmed** (robust ⇒ optimistic in all 4,800 cases) | same |
| Theorem 2 (d_opt, d_rob, d_opt ≤ d_rob) | **Re-confirmed**: closed forms equal brute-force delays in all 4,800 cases; MXX gives 2 and 3 | same, `results/m1_running_example.txt` |
| Theorem 3 (certified guarantee) | **Partly tested**: the crossing-window half is supported by the mechanism runs (see section 2). The post-transition half is **not tested** | `results/mech_summary.md` |
| Lemma 2 (fresh start) | **Not tested** by me | – (your 471 runs only) |
| Lemma 3 (bounded backlog) | **Not tested** | – |
| Theorem 4 and Theorem 5, Corollary 4 ("forever" test) | **Not tested, not implemented** | – |
| Lemma 4 (idle instant exists when U < 1) | **Not tested.** Observation only: in my random scenarios about 27% of candidate scenarios had no idle switch point after the overload (rejection reason `no_idle_switch`, 11,006 of 40,000 seeds in H1), which is consistent with high utilisation making idle instants rare | `results/h1_summary.md` |
| Remark (exact earliest switch) | **Implemented as the oracle** and run on 713 scenarios; it is computed by window checking on the known future, independent of the closed forms | `a20/policies.py`, `results/h1_summary.md` |
| Your simulator (`simulate`) as a model of A1–A5 | **Re-confirmed**: my engine gives identical outcomes, pending work and idle ticks on 600 runs (300 sets of your distribution, with and without overload) | `tests/test_C2_engine.py`, `results/C2_test_output.txt` |

## 2. New evidence (not in your documents)

| Result | Where |
|---|---|
| Oracle delay is below d_rob in 637 of 713 scenarios (89.3%), equals d_opt in 704 (98.7%), is never below d_opt, above d_rob in 2. **Exact WCET only**; the oracle uses the exact future | `results/h1_summary.md` |
| Plain fixed priority: after a commit at d_opt the first k′−1 new jobs all meet in 48.2% of 713 (the optimistic assumption is not free) | `results/h1_summary.md` |
| Policies compared (reset, wait k′, optimistic formula, robust formula, oracle, mechanism): crossing violations on the 713: 5.8%, 0%, 1.0%, 0%, 0%, 0% | `results/tables.md` (Tables 1-2) |
| Mechanism, optimistic-guaranteed mode: first k′−1 new jobs met in 525 of 525 commits (exact WCET) | `results/mech_summary.md` |
| **Below WCET, plain fixed priority:** 0 jobs worse and 0 jobs finishing later, over 1,658 scenarios, in two variants. A proof is in `docs/sustainability_note.md` (mine; please review) | `results/exec_var_summary.md` |
| **Below WCET, mechanism:** 108 of 1,658 scenarios (414 jobs) have a job missed at reduced times but met at exact times; the exact-WCET guarantees do not carry over automatically | `results/exec_var_summary.md`, `results/exec_var_anomalies.json` |
| Correction to Guide 2: "jobs since last miss" decides the robust rule for every a′, not only a′=1; it cannot decide the optimistic rule | `docs/history_representations.md`, `tests/test_B3_representations.py` |

## 3. Differences between your setup and mine (please look)

1. **Idle instants.** Your `idle` list marks a tick idle only if nothing is pending and nothing is released at that tick. The theory (and my `idle_instants()`) says: no work carried over from earlier ticks, before the releases of the tick. A job that finishes inside its tick leaves no carried work, so for a single task (C=1, T=4) every tick is an idle instant by the theory but only ticks 1-3 of each period are idle by yours (`tests/test_C2_engine.py::test_idle`). Which one does A5 mean?
2. **Count 18,836.** Your `safety_independent_recheck.py` reports 18,836 cases for Theorem 2 on histories satisfying a real old contract. My analogous run gives 32,558 triples because I enumerate every old contract (k=2..6) a history satisfies. Both have 0 mismatches. What exact ranges and filter do you use?
3. **Switch point in my scenarios.** I choose the switch after the overload window has ended and at a theory idle instant (A3, A5). An earlier version of my builder chose it at a random job, possibly before the transient; I fixed that, and the earlier intermediate numbers were discarded.

## 4. Questions for you

1. **Urgency (decision D5):** the mechanism ranks a task being prepared by `urgency = a′ − m_{k′−1}(h)`, smaller more urgent, and the switch is blocked when urgency < 0 (my first plan text said ≤ 0, which was wrong: urgency 0 is safe with no room left). Consistent with Lemma 1?
2. **Admission test (D6):** exact look-ahead with exact WCETs (a replay of the whole run) over two hyperperiods. Acceptable, or do you want a response-time test?
3. **Can the mechanism prove that the first k′−1 new jobs meet?** My reading: yes, under exact WCETs, because the look-ahead replays the same scheduler. It decides what `docs/mechanism.md` may claim.
4. **Sustainability note:** is my proof (`docs/sustainability_note.md`) correct? I could not read Baruah and Burns (RTSS 2006; the host was blocked), so the note does not cite it for this claim. If you agree, the two "not proven" lines in your documents can be changed for the plain fixed-priority case, and kept for the mechanism.
5. Is Theorem 5 (the "forever" test) something you want me to implement in the simulator so that the post-transition half of Theorem 3 can be tested against the mechanism runs?

## 5. Reply (to fill in)
- Fakhiha: ___ (date ___)
