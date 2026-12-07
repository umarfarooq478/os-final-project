# Sections 7 and 8 input: results and limits (Person 2)

Robust and optimistic results are shown as two separate results, as agreed in decision D1. Source files are named in brackets. All simulation results are for random task sets of Person 1's distribution, target task 1, 8 contract pairs, 1,658 kept scenarios (713 with a safe commit) [`results/h1_summary.md`].

## 7.1 Running example [`results/m1_running_example.txt`]
History MXX, (2,4)→(1,4). Misses already in the old part for the crossing windows: 2, 2, 1 against the limit 1 (room −1, −1, 0): not safe now. After two extra met jobs (history MXXMM): 1, 0, 0 (room 0, +1, +1): safe under the optimistic assumption. d_opt = 2, d_rob = 3, wait_k = 4, reset hides 2 violating windows, oracle 2.

## 7.2 Result A: robust (guaranteed if the new jobs obey (a′,k′) among themselves)
- `formula_rob`: 0 crossing violations on the 713 safe-commit scenarios; committed in 618 of them; mean delay 1.87 jobs [`results/tables.md`, Table 1]. Over all 1,658 scenarios 5.4% of its commits had a crossing violation, all where the future breaks the new contract [Table 2].
- Closed form verified against brute force: 4,800 exhaustive cases and 32,558 (history, old, new) triples, 0 mismatches [`results/B2_test_output.txt`].
- "Jobs since last miss" (a single counter) decides the robust rule for every a′ (correcting Guide 2, which said a′ = 1 only) [`docs/history_representations.md`].

## 7.3 Result B: optimistic (a necessary lower bound; safe only if the first k′−1 new jobs meet)
- The oracle never commits before d_opt (0 of 713) and equals d_opt in 704 (98.7%); it is below d_rob in 637 (89.3%, mean gap 1.76 jobs, max 5); above d_rob in 2 [`results/h1_summary.md`, `results/tables.md` Table 3]. **Exact WCET only, and the oracle uses the exact future.**
- Unguarded `formula_opt`: mean delay 0.09 jobs, 1.0% crossing violations on the 713, but **34.9% over all 1,658**, and its optimistic assumption failed in 67.9% of its commits there [`results/mech_summary.md`]. Under plain fixed priority the first k′−1 new jobs all meet after a commit at d_opt in only 48.2% of the 713 [`results/h1_summary.md`]: the optimistic bound is not reachable without help.

## 7.4 Result C: preparation mechanism (exact WCET) [`results/tables.md` Tables 1, 2, 4; `results/mech_summary.md`]
- On the 713: mechanism mean delay 1.20 jobs, 0 crossing violations, committed in 655 (robust formula: 618, mean delay 1.87; these means are over different sets of committed scenarios; **paired over the 576 scenarios where both committed: mechanism 0.90 vs robust formula 1.88 jobs**, computed from `results/mech.csv`); `reset_history` 0.00 / 5.8%; `wait_k` 4.92 / 0%; oracle 0.19 / 0%.
- By mode (all 1,658): optimistic-guaranteed 525 commits, mean delay 0.54, first k′−1 new jobs met in 525 of 525; robust 886 commits, mean delay 3.11, 128 crossing violations, none in the steady-state-OK subset.
- Delay against the robust formula (both committed): shorter in 468, equal in 257, longer in 100.

## 7.5 Result D: execution times below WCET [`results/exec_var_summary.md`, `docs/sustainability_note.md`]
- Plain fixed priority: 0 jobs worse and 0 finishing later in 1,658 scenarios (two variants). A proof for plain fixed priority is in the note (mine, not yet reviewed by Person 1; the Baruah-Burns paper was not read).
- Mechanism: 108 of 1,658 scenarios have a job missed at reduced times but met at exact times (414 jobs); commit delay shorter in 421, longer in 0; crossing violations 128 (exact) vs 54 (reduced). The exact-WCET guarantees therefore do not carry over automatically.

## 8. Limits and inconclusive or contradictory results (keep in the paper)
1. All H1 and mechanism results are exact WCET; H1 is "supported in exact-WCET mode only". The oracle sees the future; an online system does not.
2. **Not done:** overrun stress test above WCET (E4b); implementation of Person 1's Theorem 5 and tests of Lemmas 2–4 and Theorems 4–5; comparison with DBP or job-class schedulers; confidence intervals.
3. The mechanism did not commit in 247 of 1,658 scenarios (no idle instant at a target release, or a future that cannot sustain the contract; not yet split) [`results/mech_summary.md`].
4. The guard protects each task's contract, not individual jobs: other tasks lost jobs in 47 scenarios (101 jobs).
5. The admission test replays the whole run (about 17 replays per scenario); an online version needs a cheaper test.
6. Unconfirmed by Persons 1 and 3: the urgency definition (blocked when < 0) and the exact-look-ahead admission test; whether the mechanism can prove (not only aim for) "the first k′−1 new jobs meet".
7. Corrected during the work (kept for honesty): the scenario builder first chose the switch point before the transient and the oracle could commit near the end of a finite stream; both fixed; the numbers above are after the fixes [`GUIDE.md`].
8. Not yet analysed: whether the 414 anomalous jobs in E4a are target jobs or other tasks' jobs, and whether any breaks a contract.

## 9. Slide input (3 slides)
1. *Problem and example:* MXX, (2,4)→(1,4): switching now hides 2 violations; d_opt = 2 (lower bound), d_rob = 3 (guaranteed). Figure `results/plots/fig5_running_example_strip.png`.
2. *Policies compared:* delay against safety, `results/plots/fig4_tradeoff.png` and Table 1: on the 576 scenarios where both committed, the mechanism is safe like the robust formula and about 1 job faster (0.90 vs 1.88), but slower than the unsafe optimistic formula.
3. *Below WCET and limits:* plain fixed priority never gets worse (proof + 1,658 scenarios); the mechanism does in 108 scenarios, `results/plots/fig6_exec_var_mechanism.png`; everything so far is exact-WCET and the oracle sees the future.
