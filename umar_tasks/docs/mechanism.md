# Preparation mechanism (design note, PM1)

**Status: DRAFT using the plan defaults D5 and D6. Not yet confirmed by Fakhiha or Yumna** (see the confirmation block at the bottom).

## Idea
A request to move task *i* to a stricter contract (a′,k′) is not executed at once (that is unsafe, see `reset_history`) and not simply delayed (that is slow, see `wait_k`). While the request is open, task *i* is *prepared*: its next jobs get priority so that they meet their deadlines, which drives its history to a state where the switch is safe. The mechanism commits at the first job where a safe condition holds.

## Defaults used
- **D5 (urgency):** `urgency_i = a′ − m_{k′−1}(h_i)`, smaller means more urgent. **Correction to the plan text:** the plan says "≤ 0 means blocked". But the optimistic condition is `m_{k′−1}(h) ≤ a′`, i.e. `urgency ≥ 0`. So the switch is blocked (even if every new job meets) exactly when **urgency < 0**; urgency = 0 means safe with no room left. I use `< 0`.
- **D6 (admission test):** exact look-ahead simulation with exact WCETs over two hyperperiods of the whole task set, running the scheduler itself (same rules, including its own preparation decisions). Its cost (ticks simulated per decision) is recorded.

## Pseudocode
```
on request(task i, new contract (a',k')):            # step 1
    state[i] = PREPARING; t_request = now

at each release of a job of task i while state[i] == PREPARING:      # steps 2-4
    h = true outcome history of task i (bitmask, B3 row 1)
    if safe_robust(h, a', k'):                        # last k'-max(a',1) outcomes all M
        commit(i, mode="robust")
    elif safe_optimistic(h, a', k') and guarantee_test(i):   # m_{k'-1}(h) <= a' AND the
        commit(i, mode="optimistic-guaranteed")              # first k'-1 new jobs provably meet
    else:
        if admission_ok(i):                           # D6: boost does not break any other
            job.class = PREPARING; job.rank = urgency_i      # task's CURRENT contract
        else:
            job.class = NORMAL                        # no boost; keep waiting
commit(i, mode):                                      # step 5
    state[i] = NEW; contract[i] = (a',k'); log(t_request, now, delay d, mode)

guarantee_test(i): run the D6 look-ahead from the current state with the new contract in force
    and check that the next k'-1 jobs of task i all meet.
admission_ok(i):   run the D6 look-ahead with task i boosted; check that every other task j
    keeps its CURRENT contract over the horizon.
```
Priority order: PREPARING class above NORMAL, ties inside PREPARING by smaller urgency, then by task index. Only the jobs of the task being prepared are boosted.

## Worked run on history MXX, (2,4) -> (1,4)
`urgency` is computed on the history before each job; "boost" = the job is run in the PREPARING class.

| job | history before it | m_3 | urgency | robust? | optimistic? | action |
|---|---|---|---|---|---|---|
| s   | MXX   | 2 | −1 | no | no  | boost (blocked, most urgent); outcome M |
| s+1 | MXXM  | 2 | −1 | no | no  | boost; outcome M |
| s+2 | MXXMM | 1 | 0  | no (needs MMM) | yes | if `guarantee_test` passes: **commit, d = 2, mode optimistic-guaranteed**; if it fails, the job is boosted (it is still preparing) |
| s+3 | MXXMMM | 0 | 1 | yes | yes | (reached only if the test failed at s+2): **commit, d = 3, mode robust** |

If `admission_ok` fails at s or s+1 the job is not boosted and may miss; the history then needs more met jobs and the commit comes later. The commit is never earlier than `d_opt` = 2 and, when the boosts succeed and the guard passes, not later than `d_rob` = 3.

## Assumptions needed
A1–A5 of the plan (single core, fixed priority, known offsets, exact integer WCETs used in full, U ≤ 1, job-continue, only the contract changes, history satisfies the old contract with ≥ k′−1 outcomes, switch at an idle instant), plus D6's look-ahead being exact, which needs exact WCETs.

## What it guarantees (one sentence per mode)
- **robust:** under A1–A5, if the new jobs of task *i* satisfy (a′,k′) among themselves, no window crossing the switch point breaks (a′,k′) (Corollary 2).
- **optimistic-guaranteed:** under A1–A5 with exact WCETs, if the look-ahead of D6 says the next k′−1 jobs of task *i* meet, no crossing window breaks (a′,k′) (Corollary 1 plus an exact look-ahead). The look-ahead runs the same scheduler, so it is exact only while the future releases and execution times are the ones assumed.

## What it does not guarantee
- It cannot commit before `d_opt` (necessary under any assumption).
- It does not guarantee that task *i* keeps meeting (a′,k′) forever. That is the indefinite-schedulability question (Fakhiha's Theorems 4–5), not decided by the mechanism.
- Other tasks are protected only for their **current** contracts and only over the look-ahead horizon.
- With execution times below WCET the guarantees rest on an unproven claim for this history-dependent scheduler (tasks A4 and E4a).

## Open question for Fakhiha
Is "the first k′−1 new jobs meet" something the mechanism can *prove* (my reading: yes under exact WCETs, because the look-ahead simulates the scheduler itself), or only *aim for*? The answer decides what the paper may claim.

## Confirmation (to fill in)
- Fakhiha (reply received 2026-12-07): (Q2) exact look-ahead as admission test is acceptable under A1-A5 and exact there; it stops being exact below WCET or if the scheduler reacts to history, then the look-ahead must simulate that same scheduler. (Q3) under A1-A5 with exact WCET the look-ahead can PROVE the first k'-1 new jobs meet; below WCET it can only aim for it, with the robust condition as fallback. (Q1 urgency and Q4 sustainability proof: sent to her, awaiting review.)
- Yumna: ___ (date ___)
- D6 (exact look-ahead): confirmed by Fakhiha for exact WCET (2026-12-07). D5 (urgency, with the `< 0` correction): awaiting her check against Lemma 1.
