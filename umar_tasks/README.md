# umar_tasks -- Person 2 (Umar Farooq) code, tests and notes for project A20

Everything here is standard-library Python (>= 3.10). Run from this folder:

    cd umar_tasks
    python3 -m unittest discover -s tests -v          # all tests
    python3 -m unittest tests.test_B2_history -v      # one task

Layout:

    a20/            library (contract, history, representations, later: engine, policies, mechanism)
    tests/          one test file per task: test_<TaskID>_*.py
    results/        saved outputs of test runs and experiments
    docs/           notes written for the report (e.g. history_representations.md)
    decisions.md    decisions log (copy of section 3 of ../plan.md)
    GUIDE.md        running log: what was done for each task, how to check it

Fakhiha's reference scripts live untouched in ../reference/person1_checks/.
The plan is ../plan.md; this folder implements it.
