# A20 Person 1 checks (foundations and guarantees)

These scripts check the claims in the A20 definitions sheet and in Section 4–5 of the research
document. They use only the Python 3 standard library. Run each from this folder.
All scripts print a summary line. A result is good only if the mismatch or violation count is 0.

| Script | What it checks | Run | Saved output |
| --- | --- | --- | --- |
| `thm5_theorem5_check.py` | Bernat's Theorem 5 (when "n of m" is harder than "p of q"): the formula read from the 1999 report's PostScript source against a brute-force search, m up to 8, q up to 14 (5,236 cases) | `python3 thm5_theorem5_check.py` | `results/thm5_theorem5_check.txt` |
| `safety_closed_forms_check.py` | Optimistic and robust safe-switch conditions and the delay formulas d_opt, d_rob, by enumerating all futures, k' up to 6, histories of length k'-1 to k'+2 (4,800 cases) | `python3 safety_closed_forms_check.py` | `results/safety_closed_forms_check.txt` |
| `safety_independent_recheck.py` | A second, differently written check: Lemma 1 window counts (191,160 windows), Theorem 1 on 4,000 random sets of futures, Theorem 2 on histories that satisfy a real old contract (18,836 cases) | `python3 safety_independent_recheck.py` | `results/safety_independent_recheck.txt` |
| `forever_simulation_check.py` | Unit-tick fixed-priority simulator on random task sets: bounded backlog (Lemma 3), repeating state and periodic outcomes (Theorem 4), finite window check against a long-run check on 5,337 random contracts (Corollary 4), and the fresh-start reduction (Lemma 2) with an injected transient overload (471 runs). Takes a few minutes | `python3 forever_simulation_check.py` | `results/forever_simulation_check.txt` |
| `idle_bound_check.py` | Lemma 4: with U < 1, an idle instant occurs within (w + sum of WCETs)/(1 - U) ticks after an overload ends. Takes a few minutes | `python3 idle_bound_check.py` | `results/idle_bound_check.txt` |

## Model used by the simulator

- One core, fixed priority, preemptive, time in whole ticks, task index 0 has the highest priority.
- Each task has (C, D, T) with C <= D <= T and a release offset. Every job runs for exactly C ticks.
- Job-continue: a late job still runs to completion. A job is a miss if it finishes after its absolute deadline.
- Random task sets use 2 to 4 tasks with periods from {2, 3, 4, 5, 6, 8, 10, 12, 24} and utilisation at most 1.
- Random seeds are fixed in the scripts, so the saved outputs can be reproduced.

## What these checks do not show

- They are tests on bounded cases. The proofs are in the definitions sheet.
- The simulator assumes every job uses its full WCET. Whether smaller execution times can add misses
  under job-continue was not checked.
- Bernat's thesis and the 2001 journal version were not available, so nothing here was compared with them.
