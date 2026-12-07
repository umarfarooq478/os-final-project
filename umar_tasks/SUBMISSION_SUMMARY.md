# A20 - Umar Farooq (Person 2): history, preparation mechanism, simulator, experiments
Status 2026-12-07 (interim submission; to be updated). Full log: GUIDE.md. Run tests: `cd umar_tasks; python3 -m unittest discover -s tests`.

Done: A2, A3, B1-B3, C1-C6, PM1 (draft, defaults D5/D6 unconfirmed), PM2, PM3, E1, E2, E3 (exact WCET).
Not done: A1 (waiting for Fakhiha/Yumna), A4 (below-WCET claim, unverified), E4 (below-WCET experiment), E5 (plots), F1-F2, PM4 (stretch).

Key results (exact WCET, 1,658 scenarios, 713 with a safe commit):
- Running example MXX, (2,4)->(1,4): d_opt=2, d_rob=3, wait_k=4, reset=0 with 2 hidden violations (results/m1_running_example.txt).
- Closed forms verified against brute force: 4,800 exhaustive cases, 0 mismatches. Stricter-than formula: 5,236 cases, 0 mismatches.
- "Jobs since last miss" decides the robust rule for every a' (not only a'=1, correcting Guide 2) but not the optimistic rule.
- H1: oracle below d_rob in 89.3% of 713, equal to d_opt in 98.7%, never below d_opt (exact WCET only; inconclusive until E4).
- Mechanism: 0 crossing violations in the 713 (mean delay 1.20 jobs vs formula_rob 1.87); optimistic-guaranteed mode held in 525/525; no commit in 247/1,658; 17 look-ahead replays per scenario.
Caveats: below-WCET behaviour not yet tested or proven; D5/D6 defaults unconfirmed; mechanism look-ahead is costly.
