# Split of the scenarios where the mechanism did not commit (E3 config)

Scenarios re-run: 247 (expected 247).

| class | oracle | scenarios |
|---|---|---|
| condition held but no commit (no idle instant or look-ahead failed) | oracle found a commit | 58 |
| condition held but no commit (no idle instant or look-ahead failed) | oracle found no commit | 166 |
| condition never held in the simulated stream | oracle found no commit | 23 |

When the condition never held:

- plain-FP future itself breaks new contract (or too short): 23

All 247, by what the exact forever check (Theorem 5, task F3) says about the target's steady state from the request, and by whether the mechanism ever had to wait for an idle instant:

- steady state from the request (exact forever check) satisfies the new contract; mechanism waited for an idle instant at least once: 63
- steady state from the request (exact forever check) satisfies the new contract; never waited for an idle instant: 21
- steady state from the request breaks the new contract (forever check); mechanism waited for an idle instant at least once: 72
- steady state from the request breaks the new contract (forever check); never waited for an idle instant: 91
