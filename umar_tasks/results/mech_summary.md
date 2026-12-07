# Mechanism vs baselines (task E3), exact WCET

Config: `{"contract_pairs": [[[2, 6], [1, 4]], [[2, 4], [1, 4]], [[3, 8], [1, 5]], [[2, 5], [1, 3]], [[3, 6], [2, 5]], [[2, 5], [1, 4]], [[4, 8], [2, 6]], [[3, 7], [1, 6]]], "exec_model": "exact", "generator": "person1", "horizon_min": 400, "include_mechanism": true, "name": "mech", "seed_count": 40000, "seed_start": 1, "target_index": 1}`

Scenarios kept: **1658** (oracle found a safe commit in 713; the others have no safe commit on the plain-FP future).

Definitions. *Delay* = jobs between the request and the commit (mechanism: includes jobs spent waiting for an idle instant; the other policies report the idle wait separately, `wait_for_idle`, in ticks). *Crossing violation* = a window ending at commit..commit+k'-2 with more than a' misses (what the theory is about). *Any violation* = any window after the commit up to the end of the simulated stream (streams differ in length between the mechanism run and the plain run, so compare crossing violations first). The oracle is computed on the plain-FP future; the mechanism changes that future by boosting, so 'delay vs oracle' is only indicative.

## All kept scenarios (n = 1658)

| policy | committed | mean delay (jobs) | crossing violation | any violation | other-task jobs hurt (scenarios / jobs) | mean extra delay vs oracle |
|---|---|---|---|---|---|---|
| reset_history | 1658 | 0.00 | 676 (40.8%) | 720 (43.4%) | 0 / 0 | -0.19 |
| wait_k | 1658 | 4.98 | 547 (33.0%) | 592 (35.7%) | 0 / 0 | 4.74 |
| formula_opt | 1494 | 0.21 | 522 (34.9%) | 582 (39.0%) | 0 / 0 | -0.10 |
| formula_rob | 884 | 2.04 | 48 (5.4%) | 122 (13.8%) | 0 / 0 | 1.66 |
| oracle | 713 | 0.19 | 0 (0.0%) | 0 (0.0%) | 0 / 0 | 0.00 |
| mechanism | 1411 | 2.15 | 128 (9.1%) | 512 (36.3%) | 40 / 101 | 0.99 |

## Scenarios where the oracle found a safe commit (n = 713)

| policy | committed | mean delay (jobs) | crossing violation | any violation | other-task jobs hurt (scenarios / jobs) | mean extra delay vs oracle |
|---|---|---|---|---|---|---|
| reset_history | 713 | 0.00 | 41 (5.8%) | 43 (6.0%) | 0 / 0 | -0.19 |
| wait_k | 713 | 4.92 | 0 (0.0%) | 2 (0.3%) | 0 / 0 | 4.74 |
| formula_opt | 713 | 0.09 | 7 (1.0%) | 9 (1.3%) | 0 / 0 | -0.10 |
| formula_rob | 618 | 1.87 | 0 (0.0%) | 2 (0.3%) | 0 / 0 | 1.66 |
| oracle | 713 | 0.19 | 0 (0.0%) | 0 (0.0%) | 0 / 0 | 0.00 |
| mechanism | 655 | 1.20 | 0 (0.0%) | 3 (0.5%) | 10 / 11 | 0.99 |

## Oracle found and the plain-FP future satisfies the new contract (steady_ok) (n = 711)

| policy | committed | mean delay (jobs) | crossing violation | any violation | other-task jobs hurt (scenarios / jobs) | mean extra delay vs oracle |
|---|---|---|---|---|---|---|
| reset_history | 711 | 0.00 | 41 (5.8%) | 41 (5.8%) | 0 / 0 | -0.11 |
| wait_k | 711 | 4.93 | 0 (0.0%) | 0 (0.0%) | 0 / 0 | 4.82 |
| formula_opt | 711 | 0.09 | 7 (1.0%) | 7 (1.0%) | 0 / 0 | -0.02 |
| formula_rob | 616 | 1.87 | 0 (0.0%) | 0 (0.0%) | 0 / 0 | 1.75 |
| oracle | 711 | 0.11 | 0 (0.0%) | 0 (0.0%) | 0 / 0 | 0.00 |
| mechanism | 653 | 1.20 | 0 (0.0%) | 1 (0.2%) | 10 / 11 | 1.08 |

## Mechanism split by commit mode (all kept scenarios)

| mode | n | mean delay | crossing violation | first k'-1 new jobs met | mean boosts | other-task jobs hurt (jobs) |
|---|---|---|---|---|---|---|
| robust | 886 | 3.11 | 128 (14.4%) | 59/886 | 2.50 | 65 |
| optimistic-guaranteed | 525 | 0.54 | 0 (0.0%) | 525/525 | 0.38 | 36 |

Mechanism did **not commit** in 247 of 1658 scenarios (within the simulated horizon).

## `formula_opt` (unguarded)

Commits with a known outcome: 1494. The optimistic assumption (first k'-1 new jobs meet) **failed in 1015 = 67.9%**; crossing violations in 522 = 34.9%.

## Where the mechanism does not help

- Mechanism delay vs `formula_rob` (both committed): shorter 468, equal 257, **longer 100**.
- No commit at all: 247 scenarios.
- Guard refused at least one boost in 164 scenarios; 123 of them never committed.
- Other tasks lost at least one job to the boosting in 47 scenarios (the guard protects each task's *contract*, not individual jobs).
- Cost: mean 756 priority-function calls and 17.1 look-ahead replays per scenario (each replay re-simulates the whole run, so the D6 look-ahead is expensive; an online implementation would need a cheaper test).

## What may and may not be claimed

Only the guarantees written in `docs/mechanism.md`: robust mode needs the new jobs to obey (a',k') among themselves; optimistic-guaranteed mode holds under exact WCETs because the look-ahead replays the scheduler. Below-WCET behaviour is not covered here (E4a). The comparison with the oracle uses a future the oracle was given; the mechanism had to work without it.

