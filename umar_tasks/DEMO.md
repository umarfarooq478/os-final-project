# Demo guide (A20)

All commands are run from the `Simulation/` folder of the zip (or `umar_tasks/` in the repo). Python 3.10+, standard library only.

## One command
```
python demo.py
```
About 10 seconds. It prints five parts: (1) the running example MXX, (2) the JSON config that drives the experiments, (3) one live scenario (task set, overload, history, every policy's delay, the schedule drawn tick by tick with and without the mechanism), (4) a 3,000-seed quick experiment with the summary table, (5) where the results are.

Useful options:
- `python demo.py --pause`     wait for Enter between parts (good for talking)
- `python demo.py --animate`   draw the live schedule growing tick by tick (needs a normal terminal)
- `python demo.py --seed 769`  another scenario (try 12957 default, 769, 13069, 9255)
- `python demo.py --tests`     also run the 62 correctness tests (about 25 s)

## Where the JSON is
- Input configs: `configs/smoke.json` (40 seeds), `configs/demo.json` (3,000 seeds), `configs/h1.json`, `configs/mech.json` (40,000 seeds), `configs/exec_var.json` (below-WCET).
- Every result CSV has a copy of its config next to it: `Results/mech.config.json` next to `Results/mech.csv`. Show this to prove a result can be re-run.

## Other commands for the demo
- `python run_tests.py`                     all 62 tests
- `python run_experiments.py`               quick smoke run (seconds)
- `python run_experiments.py --full`        the main experiments (about 4 minutes; use only if time allows)
- `python -m a20.m1`                        the running example only
- `python -m a20.thm5_compare`   Theorem 5 check against brute force and Person 1's procedure
- `python -m a20.lemma_checks`              Lemmas 2 to 4
- `python -m a20.f5_analysis`               the 247 no-commit split and the 414 anomalous jobs (about 45 s)

## What to point at
1. Part 1: why switching at once is unsafe (room < 0 in the crossing windows).
2. Part 3 table: reset breaks windows; wait_k is safe but slow; robust is guaranteed; the mechanism boosts the target's next job and commits sooner.
3. Part 3 schedule: the target job runs earlier in the mechanism run (compare the two blocks).
4. Part 4: paired mean delay, mechanism about 0.85 against about 2.0 for the robust formula on this sample (full run: 0.90 against 1.88).
5. Results folder: `h1_summary.md`, `mech_summary.md`, `exec_var_summary.md`, `plots/`.
