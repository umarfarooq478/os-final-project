# Decisions log (copy of section 3 of ../plan.md; keep this file up to date)

Decision IDs D1-D9 are always *decisions*. Task IDs are A, B, C, PM, E, F.

| # | Question | Status | Answer / default in use |
|---|----------|--------|--------------------------|
| D1 | Future-service assumption | **DECIDED 2026-12-07** | Test **both** robust and optimistic. Yumna and Fakhiha to be told (A1 message sent by Umar) |
| D2 | Simulator enforces A5 (commit only at an idle instant)? | open, default in use | Yes; report `wait_for_idle` separately from `d` |
| D3 | Execution-time model | **DECIDED 2026-12-07** | Exact WCET in main results; below-WCET experiment E4a; overrun stress test E4b optional |
| D4 | Looser / incomparable contract requests | open, default in use | Skip and count them |
| D5 | Mechanism urgency definition | open, default in use | `urgency = a' - m_{k'-1}(h)`; smaller = more urgent; `<= 0` = blocked |
| D6 | Admission test for boosting | confirmed by Fakhiha for exact WCET (2026-12-07) | Exact-WCET look-ahead over two hyperperiods |
| D7 | Single core only | open, default in use | Yes |
| D8 | matplotlib allowed (E5 only) | open, default in use | Yes, for E5 only |
| D9 | Copy function bodies from Fakhiha's scripts into tests with attribution | open, default in use | Yes, with attribution; originals untouched |

## A1 status
Umar messaged Fakhiha and Yumna on 2026-12-07 (content: D1 and D3 decided, D2 and D4-D9 with
defaults). **Replies pending.** Until replies arrive, the defaults above are used and every
affected output says "uses default Dn".
