# Re-run of Fakhiha's checks (task A3)

Run on 2026-12-07 in a fresh container (Python 3, `python3 -I <script>.py`, executed from
`reference/person1_checks/`, scripts untouched). Each stdout was saved here and compared with
`reference/person1_checks/results/`: **all five outputs are identical**.

| Script | Wall time here |
|---|---|
| safety_closed_forms_check.py | 59 s |
| safety_independent_recheck.py | 32 s |
| thm5_theorem5_check.py | < 1 s |
| forever_simulation_check.py | 5 s |
| idle_bound_check.py | 2 s |

(The scripts' README says "a few minutes" for the last two; they took seconds here.)
