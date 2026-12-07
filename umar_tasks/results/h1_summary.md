# H1 summary (task E2)

Config: `{"contract_pairs": [[[2, 6], [1, 4]], [[2, 4], [1, 4]], [[3, 8], [1, 5]], [[2, 5], [1, 3]], [[3, 6], [2, 5]], [[2, 5], [1, 4]], [[4, 8], [2, 6]], [[3, 7], [1, 6]]], "exec_model": "exact", "generator": "person1", "horizon_min": 400, "include_mechanism": false, "name": "h1", "seed_count": 40000, "seed_start": 1, "target_index": 1}`

**Mode: exact WCET.** In this mode the future is one known sequence (A1-A5), so the oracle is a value an online system would not have. The bounds matter when the future is not known exactly (below-WCET times, E4) or when the scheduler reacts to history. Do not conclude anything about H1 from this file alone.

- Seeds run: 40000 (target task index 1, 8 contract pairs).
- Rejected by the scenario builder: {'no_idle_switch': 11006, 'old_violated': 12524, 'trivially_safe': 14689, 'too_short': 123}; not tightening included.
- **Scenarios kept: 1658.** Of these, the oracle found a safe commit in **713**; no safe commit in 945 ({'future_too_short': 341, 'future_violates_new': 604}): the plain fixed-priority future itself violates the new contract, or the simulated future was too short. Those are excluded from the comparison below.

## Bounds vs the oracle (scenarios with an oracle commit, n = 713)

- Oracle delay **below d_rob**: 637 of 713 = **89.3%**; mean gap d_rob - oracle (over scenarios with oracle <= d_rob) 1.76, max 5.
- Oracle delay **above d_opt**: 9 of 713 = 1.3%; mean gap oracle - d_opt 0.10, max 42.
- Oracle exactly at d_opt: 704; exactly at d_rob: 74.
- **Oracle below d_opt (would be a bug): 0.**
- **Oracle above d_rob: 2 of 713.** This is possible: d_rob assumes the new jobs obey (a',k') among themselves; when the real future does not, the exact earliest safe switch can be later than d_rob. First few: [('26691', '(2,5)->(1,3)', 0, 42, 1), ('34131', '(2,5)->(1,3)', 0, 15, 1)].
- Restricted to scenarios whose steady-state future satisfies the new contract (steady_ok): n = 711; oracle below d_rob in 637.

## Does the optimistic assumption hold by itself? (plain fixed priority, no mechanism)

- `formula_opt` committed (online, at the first job whose history meets the optimistic condition) in 713 scenarios; the first k'-1 new jobs all met in **344 = 48.2%**; hidden violations in 9 of them (1.3%).

## By contract pair

| pair | n with oracle | oracle < d_rob | oracle > d_opt | oracle > d_rob |
|---|---|---|---|---|
| (2,4)->(1,4) | 62 | 61 | 1 | 0 |
| (2,5)->(1,3) | 52 | 50 | 2 | 2 |
| (2,5)->(1,4) | 63 | 61 | 2 | 0 |
| (2,6)->(1,4) | 62 | 61 | 1 | 0 |
| (3,6)->(2,5) | 181 | 142 | 0 | 0 |
| (3,7)->(1,6) | 44 | 43 | 1 | 0 |
| (3,8)->(1,5) | 58 | 58 | 0 | 0 |
| (4,8)->(2,6) | 191 | 161 | 2 | 0 |

## Verdict on H1

**supported in exact-WCET mode only (inconclusive until E4).** The oracle is strictly below d_rob in 89.3% of 713 scenarios, so a gap exists, but the oracle needs the exact future. The claim 'a history-aware scheduler can shorten the wait' is tested by E3, not here.

