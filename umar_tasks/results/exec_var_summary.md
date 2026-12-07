# Execution times below WCET (task E4a)

Config: `{"contract_pairs": [[[2, 6], [1, 4]], [[2, 4], [1, 4]], [[3, 8], [1, 5]], [[2, 5], [1, 3]], [[3, 6], [2, 5]], [[2, 5], [1, 4]], [[4, 8], [2, 6]], [[3, 7], [1, 6]]], "exec_model": "exact", "generator": "person1", "horizon_min": 400, "include_mechanism": false, "low_frac": 0.5, "name": "exec_var", "seed_count": 40000, "seed_start": 1, "target_index": 1}`

Times: every job released at or after the request takes a uniform integer in [ceil(0.5*C), C]; **never above WCET** (p_overrun = 0). History and the transient that created it are identical in the paired exact-WCET run. Scenarios: **1658** (same generator, builder and filters as H1/E3).

## 1. Plain fixed priority, job by job

- Reduction after the request: jobs whose outcome got **worse** (met to missed): **0**; got better: 11966; jobs finishing **later** than at exact WCET: **0**.
- Reduction of every job except the overload jobs (theorem check, also before the request): worse **0**, better 33220, finishing later **0**.
- Reading: in N = 1658 tested scenarios no job got worse and no job finished later at reduced times under plain fixed priority. This agrees with the sustainability argument in `docs/sustainability_note.md` (task A4), which is a proof for plain fixed priority; it is not evidence about the mechanism.

## 2. Policies computed on the reduced future (same history)

- `oracle`: commit found in both runs: 713; delay shorter at reduced times 2, longer 0, equal 711; scenarios with a crossing violation: exact 0, reduced 0.
- `formula_rob`: commit found in both runs: 884; delay shorter at reduced times 25, longer 0, equal 859; scenarios with a crossing violation: exact 48, reduced 32.
- `formula_opt`: commit found in both runs: 1494; delay shorter at reduced times 6, longer 0, equal 1488; scenarios with a crossing violation: exact 522, reduced 330.
- Optimistic assumption (first k'-1 new jobs meet) held: exact 479/1494, reduced 835/1494.

## 3. Preparation mechanism

- Committed in both runs: 1411; delay shorter at reduced times 421, longer 0, equal 990. Committed only at reduced times: 223; only at exact: 0.
- Scenarios with a crossing violation after commit: exact 128, reduced 54.
- Optimistic-guaranteed mode: first k'-1 new jobs met in exact 525/525, reduced **968/968**.
- **Job-level anomalies (mechanism run vs mechanism run): 108 of 1658 scenarios have at least one job that is missed at reduced times but met at exact times** (total jobs 414); 1332 scenarios have jobs that improved. Because the mechanism's priorities depend on the history, shorter execution times change when it boosts or commits, and a different boost pattern can hurt another job. These cases are saved in `results/exec_var_anomalies.json` (seed, contract pair, delays) and can be replayed with the same config. This is exactly the effect the argument for plain fixed priority does not cover.

## 4. What may be claimed

- Plain fixed priority: no job got worse at reduced times in all 1658 scenarios, and the A4 note proves it under its assumptions (single core, fixed priority, preemptive, work-conserving, fixed releases and offsets, job-continue, integer times, reduced times never above the exact ones).
- Mechanism: the exact-WCET results (E3) do **not** carry over automatically; see the anomaly count in section 3.
- This does not test overruns above WCET (E4b, not done).

