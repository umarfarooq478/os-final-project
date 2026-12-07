# History representations: can each decide transition safety?

Question: given only the stored state, can we answer "is the switch to (a',k') safe now?" for **any** new contract
(optimistic rule: m_{k'-1}(h) <= a'; robust rule: last k'-max(a',1) outcomes all met)?
Code: `a20/representations.py`. Tests: `tests/test_B3_representations.py` (output `results/B3_test_output.txt`).

| # | Representation | Memory per task | Update per job | Decides safety? | Evidence |
|---|---|---|---|---|---|
| 1 | Bitmask of last W outcomes, W >= max(k,k')-1 over all contracts the task may switch to | W bits | shift + OR (O(1)) | **Yes**, both rules | matches B2 closed forms on 47,616 (history, contract, rule) cases, 0 mismatches |
| 2 | Miss counter + ring buffer (same W) | W bits + counter | O(1) | **Yes**, same information as #1 (counter is derived from the buffer; the counter alone is not enough, see #5) | buffer equals bitmask and counter equals buffer misses on all histories of length 3..9 |
| 3 | DBP distance for one contract (a,k) | one small integer | O(k) or O(1) with the buffer | **No** for other contracts | `MMMMM` and `MXXMM` both have distance 2 under (2,4), but under (1,6) the optimistic check says safe vs unsafe. 28 such pairs among length-5 histories |
| 4 | Job-class index (Choi): consecutive met jobs, capped at C | log2(C+1) bits | O(1) | **Robust: yes if C >= k'-max(a',1). Optimistic: no** | `XXM` and `MXM` have the same class, but under (1,4) m_3 is 2 vs 1, so optimistic is unsafe vs safe |
| 5 | Jobs since last miss (one counter, uncapped) | one integer | O(1) | **Robust: yes for every a' (a'=0 included). Optimistic: no** | robust rule matches on 23,808 cases, 0 mismatches; for every (a',k') with 1<=a'<=k'-2 a pair with equal counter and different optimistic answer exists |

## Correction to Guide 2
Guide 2 hints that "jobs since last miss" works for the robust rule only when a' = 1. The closed form `d_rob = max(0, k'-max(a',1)-rho)` uses only rho (trailing met count), so it works for **every** a' (tested for k' = 2..7, all a'). It still cannot support the optimistic rule, which needs miss counts. Row 4 is the same information as row 5, capped. This affects decision D5 (tell Yumna).

## Caveats
- "DBP no" is shown for one contract pair; DBP for (2,4) happens to suffice for the switch (2,4)->(1,4) on length-3 histories. It is "no" in general, not for every pair.
- Row 1/2 widths: the robust rule needs k'-max(a',1) <= k'-1 outcomes, the optimistic rule k'-1. The "max(k,k')-1" in the plan also covers checking the old contract.
