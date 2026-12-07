# A20 — Umar Farooq (Person 2) work plan

**Project A20:** when a weakly-hard task is switched to a *stricter* contract, when is the switch safe given the misses that already happened, and can a history-aware scheduler shorten the wait?
**Your part (Person 2):** history representation, preparation mechanism, simulator, experiments.
**Source documents:** `docs/` (guides in `docs/guides`, Fakhiha's work in `docs/person1`, Yumna's in `docs/person3`).

---

## How to use this file

1. Pick the next task whose **Depends on** items are all ticked `[x]` in the summary table.
2. Do the task's **Discuss first** items *before* coding (they are marked 🗣️). Write the answer in the **Decisions log** (section 3).
3. Produce exactly the **Output** files.
4. Run the **Acceptance check**. If it is not exactly as stated, the task is not done.
5. Tick the box in the summary table, then move on. The next task reads only the outputs listed here.

**Conventions (fixed for all tasks):**
- Python 3, standard library only for the core and simulator, `unittest` for tests (Fakhiha's scripts are stdlib-only too). Plotting (task E5) is the one exception, see decision D8.
- Outcomes are the characters `"M"` (met) and `"X"` (missed). A history is a string such as `"MXX"`, oldest first.
- Math in the PDFs is 1-based. Code is 0-based. `m_r(h)` = number of `X` in the **last r** characters of `h`, with `m_0 = 0`.
- Every random choice takes an explicit seed. The same seed must give identical output.
- Time is in integer ticks.
- Layout (created in task A2):
  ```
  a20/            core library + simulator (package)
  tests/          one test file per task, named test_<TaskID>_*.py
  results/        saved experiment outputs (csv/txt) + the config that made them
  docs/           PDFs (already there) + notes you write (docs/*.md)
  decisions.md    copy of the decisions log, kept up to date
  ```
- Run one task's check with `python -m unittest tests.test_<TaskID>_<name> -v`. Run everything with `python -m unittest discover -s tests -v`.

---

## 1. Summary table

Critical path: **A1 → A2 → B1/B2 → C1 → C2 → C3 → C4 → C5 → C6 → D1 → D2 → E1 → E2/E3 → E5 → F2.**
Minimum useful by the **Dec 9 presentation**: A1, A2, B1, B2, B3 (and C6 if possible). C6 is the demo of the running example.

| ID | Task | Depends on | Est. | Done |
|----|------|-----------|------|------|
| A1 | Agreement round (messages to Fakhiha & Yumna) | — | 1 h | [ ] |
| A2 | Repo skeleton + conventions | — | 1 h | [ ] |
| B1 | `Contract` + `stricter_than()` | A2 | 2 h | [ ] |
| B2 | History bitmask + safety checks + `d_opt` / `d_rob` | A2, (A1: D1) | 3 h | [ ] |
| B3 | History-representation comparison table | B2 | 3 h | [ ] |
| C1 | Task model + random task-set generator | A2, (A1: D3) | 2 h | [ ] |
| C2 | Fixed-priority preemptive engine (job-continue) | C1 | 4 h | [ ] |
| C3 | Execution-time models + transient-overload injector | C2, (A1: D3) | 2 h | [ ] |
| C4 | Window checker + scenario builder (with overrides) | B2, C3 | 3 h | [ ] |
| C5 | Baseline switch policies + oracle | B1, B2, C4, (A1: D2, D4) | 4 h | [ ] |
| C6 | **Milestone M1:** reproduce the running example | C5 | 2 h | [ ] |
| D1 | Preparation-mechanism design note | C6, B3, (A1: D1, D5, D6) | 3 h | [ ] |
| D2 | Implement the preparation mechanism | D1, C2 | 5 h | [ ] |
| D3 | Admission-guard test | D2 | 2 h | [ ] |
| D4 | *(stretch)* DBP and job-class schedulers | C2, B2 | 4 h | [ ] |
| E1 | Experiment harness | D2, C5 | 3 h | [ ] |
| E2 | Experiment H1 (are the bounds far apart?) | E1 | 2 h | [ ] |
| E3 | Experiment: mechanism vs baselines | E1, D3 | 3 h | [ ] |
| E4 | Experiment: execution times below WCET / overruns | E1, (A1: D3) | 3 h | [ ] |
| E5 | Plots and result tables | E2, E3, E4 | 2 h | [ ] |
| F1 | Hand simulator outputs to Fakhiha for her proof check | C6, E2 | 1 h | [ ] |
| F2 | Write-up input for Yumna (Sections 6–8 data, Section 9 note) | E5, F1 | 3 h | [ ] |

---

## 2. Frozen reference facts (so you do not need to reopen the PDFs)

**Contract** `(a, k)`, `0 ≤ a < k`: every window of `k` consecutive outcomes has at most `a` misses. (Bernat's "meets any n in m" with `n = k − a`, `m = k`.)

**Stricter:** `c′` is stricter than `c` if every sequence satisfying `c′` also satisfies `c`. Exact rule (Bernat Thm 5, as quoted by Fakhiha): `(n of m)` is harder than `(p of q)` iff
`p ≤ max( ⌊q/m⌋·n , q + ⌈q/m⌉·(n − m) )`. In our terms, the harder contract is the *new* one: `n = k′ − a′`, `m = k′`, and `p = k − a`, `q = k` for the old one.

**Switch:** `s` = first job judged by the new contract `(a′, k′)`. History `h` must satisfy the old contract and have at least `k′ − 1` outcomes. Strict semantics: every window ending at index ≥ `s` must satisfy `(a′, k′)`.
- *Crossing windows* end at `s … s+k′−2` (mix of old and new jobs).
- *Post-transition windows* end at ≥ `s+k′−1` (new jobs only).

**Lemma 1 / Theorem 1:** the crossing window ending at job `s+t` (`t = 0 … k′−2`) has `m_{k′−1−t}(h) + x_t` misses, where `x_t` = misses among the first `t+1` new jobs. The switch is safe under a set of allowed futures `A` iff for every `t = 0 … k′−2`: `m_{k′−1−t}(h) + μ(t) ≤ a′`, where `μ(t) = max over futures in A of x_t`.

**Optimistic** (first `k′−1` new jobs all meet): safe iff `m_{k′−1}(h) ≤ a′`. Necessary under any assumption.
**Robust** (new jobs only obey `(a′, k′)` among themselves): safe iff the last `k′ − max(a′, 1)` outcomes of `h` are all `M`.

**Delays** (`d` = extra met jobs run under the old contract before switching; `ρ` = number of trailing `M` in `h`):
`d_opt = min{ d ≥ 0 : m_{k′−1−d}(h) ≤ a′ }`, `d_rob = max(0, k′ − max(a′, 1) − ρ)`, and `d_opt ≤ d_rob`.

**Test vectors (computed by hand from the formulas above):**

| history | `(a′, k′)` | `d_opt` | `d_rob` | note |
|---|---|---|---|---|
| `MXX` | (1, 4) | 2 | 3 | the running example |
| `MMX` | (2, 4) | 0 | 2 | robust is conservative: switching (2,4)→(2,4) still needs 2 |
| `MMM` | (1, 4) | 0 | 0 | already safe |
| `MXM` | (0, 4) | 2 | 2 | for `a′ = 0` the two coincide |

**Stricter test vectors:** `(1,4)` is stricter than `(2,4)` and than `(2,8)`; `(2,4)` is *not* stricter than `(1,4)`; `(2,8)` is *not* stricter than `(1,4)`; `(1,3)` and `(2,7)` are incomparable (neither direction); every contract is stricter than itself.

**Assumptions the theory uses (A1–A5):** single core, fixed-priority preemptive, independent periodic tasks with known offsets, constrained deadlines (`D ≤ T`), integer WCETs that every job uses in full, `U ≤ 1`; job-continue (a late job still finishes, a miss is just outcome `X`); only the contract changes at the switch (earlier misses came from a transient event that has ended); history satisfies the old contract and has ≥ `k′−1` outcomes; the switch happens at an instant when no job is pending (the wait for such an instant is reported separately from `d`).
**Not proven by Fakhiha:** that execution times below WCET cannot add misses under job-continue. Your simulator is the first place this gets exercised.

---

## 3. Decisions log (fill in as agreed)

Ask these in **A1**. Until a decision is written here, use the **Default** and mark the dependent task's output "uses default Dn".

| # | Question | Ask whom | Default if no answer | Answer / date |
|---|----------|----------|----------------------|---------------|
| D1 | Future-service assumption: **optimistic**, **robust**, or a middle option? | Yumna (owns the research question), Fakhiha | Report both `d_opt` and `d_rob`; the mechanism targets the optimistic condition and *checks* whether the first `k′−1` new jobs actually meet | |
| D2 | Does the simulator enforce A5 (commit only at an idle instant, `s` = next release of the task)? How is the wait for an idle instant reported? | Fakhiha | Yes, enforce; report `wait_for_idle` separately from `d` | |
| D3 | Execution-time model: exact WCET for validation runs and random-below-WCET plus occasional overruns for robustness runs. What overrun size and probability? | Fakhiha (her proofs assume exact WCET) | Exact WCET for B/C/D validation; E4 uses uniform in `[ceil(0.5·C), C]` and with probability 0.05 an overrun to `C + ceil(0.5·C)`. State these in the write-up | |
| D4 | Contract pairs: only strictly tighter requests. What to do with looser or incomparable ones? | Fakhiha, Yumna | Skip them and count how many were skipped (Fakhiha's sheet: "out of scope for now") | |
| D5 | Mechanism: how is a task's *urgency* under the new contract defined? | Fakhiha (must agree with her lemma), Yumna | `urgency = a′ − m_{k′−1}(h)`; smaller = more urgent; `≤ 0` means the switch is blocked even if every new job meets | |
| D6 | Admission test for boosting a task: exact-WCET look-ahead over a horizon, or a sufficient response-time test? | Fakhiha | Exact-WCET look-ahead over two hyperperiods; record its cost | |
| D7 | Single core only (matches A1)? | Yumna | Yes. Multi-core is out of scope | |
| D8 | Is `matplotlib` allowed for plots, or must results be tables only? | Group | Allowed for E5 only; core stays stdlib | |
| D9 | What sequence length did Fakhiha's brute force use for the "stricter" check (Thm 5), and may you copy her scripts? | Fakhiha | Use `L = m + q` and mark it as finite evidence, not a proof | |

---

## 4. Tasks

### A1 — Agreement round
- **Depends on:** nothing.
- **Inputs:** section 3 of this file; Yumna's open list (she is waiting on D1 and on your simulator results); Fakhiha's limits list.
- **Do:** send one message to Fakhiha and Yumna listing D1–D9 with the defaults. Ask Fakhiha for her `a20_person1_checks` folder (5 scripts, `results/`, `README.md`); it is **not** in the PDFs.
- **Output:** section 3 filled in, copied to `decisions.md`. If Fakhiha's scripts arrive, put them in `reference/person1_checks/` untouched.
- **Acceptance check:** every D1–D9 row has an answer *or* an explicit "default accepted" with a date. If someone has not replied, write "no reply, default used".
- **🗣️ Discuss first:** this task *is* the discussion. D1 and D3 matter most because B2, C3 and D1 depend on them.
- **If blocked:** continue with the defaults and mark outputs "uses default Dn". Do not wait.

### A2 — Repo skeleton
- **Depends on:** nothing.
- **Do:** create the layout in the Conventions section: `a20/__init__.py`, `tests/`, `results/`, `docs/` (already exists), `decisions.md`, a short `README.md` with the run commands.
- **Output:** the folders and files above, plus `tests/test_A2_smoke.py` with one trivial passing test.
- **Acceptance check:** `python -m unittest discover -s tests -v` passes, and `python -c "import a20"` works from the repo root.

### B1 — `Contract` and `stricter_than()`
- **Depends on:** A2.
- **Inputs:** section 2 ("Stricter", "Stricter test vectors").
- **Do:** in `a20/contract.py` implement
  - `Contract(a, k)` with validation `0 ≤ a < k`.
  - `satisfies(seq, contract)`: true if every window of `k` outcomes has ≤ `a` misses; raise or return `None` for sequences shorter than `k` (undefined, per Fakhiha §1).
  - `stricter_than(new, old)` using the Thm 5 formula from section 2.
  - A brute-force `stricter_than_bruteforce(new, old, L)` that enumerates all `{M,X}` sequences of length `L`.
- **Output:** `a20/contract.py`, `tests/test_B1_contract.py`.
- **Acceptance check:**
  1. All "Stricter test vectors" from section 2 give the stated answers (including reflexive = true and `(1,3)` / `(2,7)` incomparable in both directions).
  2. Formula and brute force agree on every pair with `m ≤ 6`, `q ≤ 10`, `L = m + q`. Expected mismatches: **0**. (Fakhiha used `m ≤ 8`, `q ≤ 14` with no mismatches. Your range is smaller only to keep Python fast.) Print the number of cases checked.
- **🗣️ Discuss first:** D9 (which `L` she used).

### B2 — History, safety checks, `d_opt` and `d_rob`
- **Depends on:** A2. Uses D1 only to decide which of the two checks is the "default" for later tasks.
- **Inputs:** section 2 formulas and test vectors.
- **Do:** in `a20/history.py` implement
  - `History` backed by an integer bitmask (bit 1 = miss) with `push(outcome)`, `misses_last(r)` (popcount over the needed suffix), `trailing_met()` (= `ρ`), `as_string()`, `from_string(s)`. Keep at most `max(k, k′) − 1` bits (or all bits if you prefer; state your choice).
  - `safe_optimistic(h, a2, k2)`, `safe_robust(h, a2, k2)`, `safe_under_mu(h, a2, k2, mu)` (Theorem 1, `mu` = list of length `k2 − 1`).
  - `d_opt(h, a2, k2)`, `d_rob(h, a2, k2)` using the closed forms.
  - `d_bruteforce(h, a2, k2, assumption)` that finds the smallest `d` by *enumerating futures* (no closed form): for `"optimistic"` the first `k2−1` new jobs are `M`; for `"robust"` enumerate all futures of length `2·k2` in which every window of `k2` new jobs has ≤ `a2` misses, then check every window ending at ≥ `s`.
  - `assert len(h) >= k2 - 1` (Fakhiha's assumption A4).
- **Output:** `a20/history.py`, `tests/test_B2_history.py`.
- **Acceptance check:**
  1. The four rows of the section 2 test-vector table give exactly the stated `d_opt` and `d_rob`.
  2. Closed forms equal `d_bruteforce` for every `k′ ≤ 6`, every `a′ < k′`, every history of length `k′−1 … k′+2` over `{M,X}`. Expected mismatches: **0**. Print the case count. (Fakhiha reports 4,800 cases; your count may differ because you may or may not filter by an old contract. Zero mismatches is what matters.) Run it twice: once on all histories, once only on histories that satisfy a chosen old contract such as `(a′+1, k′)`, and report both counts.
  3. `d_opt ≤ d_rob` for every case.
  4. `safe_robust` implies `safe_optimistic` for every case (the "sandwich").
- **If a check fails:** do **not** change the test. This is a real finding. Write it down in `docs/findings.md` and tell Fakhiha.

### B3 — History-representation comparison table
- **Depends on:** B2.
- **Inputs:** Guide 2 §3.1 (the 5-row table) and your B2 code.
- **Do:** for each representation write a one-line answer to "can it decide transition safety?" and back it with a runnable example in the tests:
  1. Bitmask of last `max(k, k′) − 1` outcomes.
  2. Miss counter plus ring buffer.
  3. DBP distance only (computed for one specific contract).
  4. Job-class index (Choi: consecutive meets, capped).
  5. "Jobs since the last miss" (one counter).
- **Output:** `docs/history_representations.md` (the table with memory per task, update cost per job, yes/no, and the example), `tests/test_B3_representations.py`.
- **Acceptance check:** each row has a "yes" backed by passing equivalence tests against `misses_last`, or a "no" backed by a **pair of histories** that the representation cannot tell apart yet have different safety answers. Starting hints (verify, do not trust):
  - Job-class index: `XXM` and `MXM` both end with one met job, but `m_3 = 2` vs `1`, so under `(1, 4)` the optimistic check differs. Expect "no".
  - "Jobs since the last miss": by the closed form `d_rob` uses only `ρ`, so it should work for the **robust** rule for *every* `a′ ≥ 1`, not only `a′ = 1` as Guide 2 hints. It should fail for the **optimistic** rule, which needs miss *counts*. Confirm with a test and state the correction explicitly.
  - DBP distance: valid only for the contract it was computed for; show a history where the distance under `(2,4)` is not enough to answer the question for `(1,4)`.
- **🗣️ Discuss first:** none. Tell Yumna if the "jobs since last miss" row differs from Guide 2, since it affects D5.

### C1 — Task model and random task-set generator
- **Depends on:** A2. D3 only for the execution-time field.
- **Do:** in `a20/tasks.py` implement `Task(C, T, D, offset, priority)` and `generate_taskset(n, u_target, seed, period_range=(2, 24), constrained=True)`:
  - UUniFast for utilisations, integer periods drawn from `period_range`, `C = max(1, round(u·T))`, `D = T` (or random in `[C, T]` when `constrained` is set), offsets in `[0, T−1]`, rate-monotonic priorities (shorter period = higher priority; break ties by index).
  - Return the *actual* `U` (rounding changes it) and reject sets with `U > 1`.
  - `hyperperiod(tasks)`.
- **Output:** `a20/tasks.py`, `tests/test_C1_tasks.py`.
- **Acceptance check:** same seed gives an identical set; 1,000 generated sets all have `D ≤ T`, `C ≥ 1`, `0 ≤ offset < T`, `U ≤ 1`; mean actual `U` is within 0.05 of `u_target` over those sets. (The period range 2–24 mirrors Fakhiha's tests so hyperperiods stay small.)

### C2 — Fixed-priority preemptive engine (job-continue)
- **Depends on:** C1.
- **Do:** in `a20/engine.py` implement a tick-by-tick simulator for one core:
  - Each tick the highest-priority ready job runs. Jobs of one task run in release order.
  - Job-continue: a job that passes its deadline keeps running to completion; its outcome is `X` if `finish > release + D`, else `M`.
  - Record per job: task, release, finish, outcome, response time.
  - `idle_instants(run)`: ticks at the boundary where **no job is pending** (all released jobs finished).
  - Per-task outcome strings in release order.
  - Priority lookup must be a function `priority(job, state)`, not a fixed field, so D2 can plug in dynamic priorities.
- **Output:** `a20/engine.py`, `tests/test_C2_engine.py`.
- **Acceptance check (exact):**
  1. Tasks `τ1 = (C 1, T 4)`, `τ2 = (2, 6)`, `τ3 = (3, 12)`, `D = T`, all offsets 0, priorities `τ1 > τ2 > τ3`: over 24 ticks every job of every task is `M`, and the maximum response time of `τ3` is **10** (this is the worked RTA example from Guide 1).
  2. A task with `C = 3, T = 4, D = 2`: every outcome is `X`, yet every job still has a finish time (`finish = release + 3` when alone). This proves job-continue.
  3. A single task `C = 1, T = 4`: the processor is idle with nothing pending at ticks 1, 2, 3 of every period.
  4. Two runs with the same inputs give identical outputs.

### C3 — Execution-time models and transient-overload injector
- **Depends on:** C2. Uses D3.
- **Do:** in `a20/execmodels.py`:
  - `ExactWCET`: every job takes `C`.
  - `RandomBelowWCET(seed, low_frac, p_overrun, overrun_frac)`: uniform integer in `[ceil(low_frac·C), C]`, and with probability `p_overrun` take `C + ceil(overrun_frac·C)` instead.
  - `inject_overload(taskset, start, length, factor)`: during `[start, start+length)` the jobs released take `factor × C`. This produces the **transient event** that Fakhiha's assumption A3 says causes the history's misses.
  - Make the engine accept an execution-time model.
- **Output:** `a20/execmodels.py`, engine hook, `tests/test_C3_execmodels.py`.
- **Acceptance check:** `ExactWCET` reproduces the C2 outputs exactly; `RandomBelowWCET` with a fixed seed is reproducible and never returns `< 1`; with `p_overrun = 0` no job exceeds `C`; an injected overload on the C2 acceptance task set produces at least one `X` in the window and none after the system has drained (state how many ticks it took).

### C4 — Window checker and scenario builder
- **Depends on:** B2, C3.
- **Do:** in `a20/scenarios.py`:
  - `violations(outcomes, contract, start_index=0)`: list of window end indices that break the contract.
  - `build_scenario(taskset, task_index, old, new, seed, ...)`: run the engine with an injected overload, take the target task's outcome string as the history, and **keep the scenario only if** the history satisfies the old contract, has ≥ `k′ − 1` outcomes, and has at least one `X` in its last `k′ − 1` (otherwise the switch is trivially safe). Count how many candidates were rejected, by reason.
  - **Overrides** for hand-made examples: `history_override="MXX"` (use this M/X string as the history instead of a simulated one) and `future_override` (force the next outcomes). These are needed to reproduce the running example in C6.
- **Output:** `a20/scenarios.py`, `tests/test_C4_scenarios.py`.
- **Acceptance check:** `violations("MXXMM", Contract(1,4))` returns the exact window end indices you derive by hand (write the hand derivation in the test); a built scenario's history always satisfies the old contract (checked by `satisfies`); the override scenario for `"MXX"` yields history exactly `"MXX"`; rejection counts are printed for 200 seeds.

### C5 — Baseline switch policies and the oracle
- **Depends on:** B1, B2, C4. Uses D2 and D4.
- **Do:** in `a20/policies.py` each policy takes a scenario and returns `commit_job_index` (the `s`), `delay_d` (extra met jobs run before commit) and `wait_for_idle` (ticks, reported separately if D2 says so):
  - `reset_history`: commit immediately and judge windows as if history were empty (the **unsafe** baseline). Report **hidden violations**: windows ending ≥ `s` that break `(a′, k′)` when the *true* history is used.
  - `wait_k`: commit after `k′` further jobs (naive).
  - `formula_opt` and `formula_rob`: commit after `d_opt` / `d_rob` extra jobs.
  - `oracle`: with exact WCETs the future outcome stream is one known sequence. For each candidate idle-instant commit point in increasing order, check **all** windows ending ≥ `s` (true history + real future, long horizon) and return the first that satisfies the new contract. This is the exact earliest safe switch (Fakhiha's "Remark (exact earliest switch)").
  - Skip and count requests where `stricter_than(new, old)` is false (D4).
- **Output:** `a20/policies.py`, `tests/test_C5_policies.py`.
- **Acceptance check:** on the `MXX`, `(2,4) → (1,4)` override scenario with the next jobs forced to `M`: `formula_opt` delay = 2, `formula_rob` delay = 3, `wait_k` delay = 4, `reset_history` delay = 0 **with ≥ 1 hidden violation**, oracle delay between 2 and 3 inclusive. On 200 random scenarios: `oracle ≥ d_opt` always (since `d_opt` is necessary under any assumption), every `formula_rob` commit that has a violation in a **crossing** window is one where the new jobs' own first `k′`-window already has more than `a′` misses (robust safety assumes the new jobs obey `(a′, k′)` among themselves, so assert exactly this and list any other case as a finding), and the number of skipped (non-tightening) requests is printed.

### C6 — Milestone M1: running example reproduced
- **Depends on:** C5.
- **Do:** write `results/m1_running_example.txt` and a tiny script `python -m a20.m1` that prints, for history `MXX` and `(2,4) → (1,4)`, the per-`t` table from Fakhiha's explainer (`m_{k′−1−t}(h)`, limit `a′`, room left) for `d = 0` and `d = 2`, then the delays of every policy.
- **Output:** `results/m1_running_example.txt`.
- **Acceptance check (exact numbers):**
  - Table for `d = 0`: rows `t = 0,1,2` show `2, 2, 1` misses already in the old part, limit 1, room `−1, −1, 0`.
  - Table for `d = 2` (`h = MXXMM`): rows show `1, 0, 0`, room `0, 1, 1`.
  - Delays: `d_opt = 2`, `d_rob = 3`, `wait_k = 4`, reset = 0 with a hidden violation.
- **Use:** this is your Dec 9 deliverable and the input to F1. Send the file to Yumna and Fakhiha.

### D1 — Preparation-mechanism design note
- **Depends on:** C6, B3. Uses D1, D5, D6.
- **Inputs:** Guide 2 §3.2 (5-step sketch), B3 table, decisions D1, D5, D6.
- **Do:** write `docs/mechanism.md` (about one page) with:
  1. **Trigger:** a request to switch to `(a′, k′)` arrives for task `i`.
  2. **Safe test:** use the B2 check chosen under D1. Safe means commit now.
  3. **Preparing:** otherwise put task `i`'s next jobs in a *preparing* priority class ranked by `urgency` (D5).
  4. **Guard:** never boost task `i` if that would break another task's **current** contract (admission check from D6).
  5. **Record:** request time and commit time. The difference is the delay to minimise.
  Also state: which assumptions (A1–A5) it needs, what it **guarantees** (and under which assumption it guarantees it), and what it does *not* guarantee. A preparation mechanism cannot promise `d < d_opt` (that is impossible), only to reach commit sooner than `d_rob` when the guard passes.
- **Output:** `docs/mechanism.md`.
- **Acceptance check:** the note contains pseudocode for steps 1–5, a worked run on `MXX` showing which jobs get boosted, a stated guarantee in one sentence with its assumptions, and the decisions D1, D5, D6 answers it relies on. Fakhiha and Yumna have each confirmed the guarantee sentence is consistent with the theory (write their reply and date at the bottom).
- **🗣️ Discuss first:** D1, D5, D6. Ask Fakhiha: is "the first `k′−1` new jobs meet" something the mechanism can *prove*, or only *aim for*? The answer decides what you may claim.

### D2 — Implement the preparation mechanism
- **Depends on:** D1, C2.
- **Do:** in `a20/mechanism.py`:
  - Dynamic priority hook for the engine: preparing jobs get a priority from `urgency`; all others keep rate-monotonic priority.
  - Admission guard per D6.
  - Logging of `t_request`, `t_commit`, idle wait, jobs boosted, and any job of **another** task that missed because of boosting.
  - Per-job overhead measure: count of operations per scheduling decision (report as a number, not nanoseconds).
- **Output:** `a20/mechanism.py`, `tests/test_D2_mechanism.py`.
- **Acceptance check:** on 200 random scenarios, (1) mechanism delay `≥ d_opt` always; (2) when the mechanism commits, no window ending ≥ `s` of the target task violates `(a′, k′)` among the crossing windows **or** the run reports it as a finding (never silently pass); (3) a log line is produced for every boost; (4) on the C6 example with a suitable task set the mechanism commits with delay in `[d_opt, d_rob]`. Print the share of scenarios where mechanism delay `< d_rob`.

### D3 — Admission-guard test
- **Depends on:** D2.
- **Do:** hand-build a 2–3 task scenario where boosting task `i` would make another task `j` break its **current** contract.
- **Output:** `tests/test_D3_guard.py`.
- **Acceptance check:** with the guard on, task `j` keeps its contract and the mechanism either refuses to boost or boosts less, so the commit is delayed; with the guard off the test shows `j` breaking its contract (this proves the guard matters). Both outcomes asserted.

### D4 — *(stretch)* DBP and job-class schedulers
- **Depends on:** C2, B2. Only if time allows.
- **Do:** implement DBP (priority from distance to failure) and a Choi-style job-class scheduler as comparison schedulers. Write DBP's priority function in pseudocode first (Guide 2 question). Compute DBP distances for the `MXX` history under `(2,4)` and under `(1,4)`.
- **Output:** `a20/schedulers_extra.py`, `tests/test_D4_extra.py`, short note in `docs/findings.md`.
- **Acceptance check:** `MXX` under `(1,4)` has distance 0 (already failing, as Guide 2 says); two tasks both at distance 1 are resolved by a documented tie-break rule.
- **Caveat:** Moyano's exact priority rule is not in the guides, only the idea. Read the paper before implementing the job-class scheduler, and mark anything you had to guess.

### E1 — Experiment harness
- **Depends on:** D2, C5.
- **Do:** in `a20/experiments.py`, a runner that reads a JSON config (`seeds`, number of tasks, `U` range, period range, contract pairs, overload parameters, execution model) and runs all policies on the **same** scenarios, writing `results/<name>.csv` plus a copy of the config as `results/<name>.config.json`.
- **Output:** `a20/experiments.py`, `tests/test_E1_harness.py`, `configs/smoke.json`.
- **Acceptance check:** running the smoke config twice gives **byte-identical** CSV files; the config is saved next to every CSV; each row has the columns `scenario_id, policy, delay_d, wait_for_idle, hidden_violations, skipped_reason`.

### E2 — Experiment H1
- **Depends on:** E1.
- **Hypothesis H1 (from the research template):** `d_rob` is longer than the exact (oracle) delay on a measurable share of task sets, so the gap between the bounds is worth closing.
- **Do:** run the exact-WCET experiment over at least 1,000 scenarios across several contract pairs. Report share with `d_rob > oracle`, mean and maximum gap, and the same for `d_opt` vs oracle.
- **Output:** `results/h1.csv`, `results/h1.config.json`, `results/h1_summary.md`.
- **Acceptance check:** the summary states the share as a number with the scenario count, says plainly whether H1 is **supported, not supported or inconclusive**, and lists any scenario where the oracle was outside `[d_opt, d_rob]` (that would be a bug or a finding; investigate before reporting).

### E3 — Mechanism vs baselines
- **Depends on:** E1, D3.
- **Do:** compare `reset_history`, `wait_k`, `formula_rob`, `oracle` and the mechanism on: hidden violations, request-to-commit delay, unnecessary delay vs oracle, extra misses caused in other tasks, per-job overhead.
- **Output:** `results/mech.csv`, `results/mech.config.json`, `results/mech_summary.md`.
- **Acceptance check:** the summary has one table with all five metrics for all policies and includes the cases where the mechanism does **not** help (for example when the guard refuses). It must not claim a guarantee beyond the one written in `docs/mechanism.md`.

### E4 — Execution times below WCET and overruns
- **Depends on:** E1. Uses D3.
- **Do:** repeat E3 with `RandomBelowWCET` and with overruns. This probes the open issue Fakhiha did not prove (smaller execution times may add misses under job-continue) and Goossens's "what breaks if execution times vary below WCET".
- **Output:** `results/exec_var.csv`, `results/exec_var.config.json`, `results/exec_var_summary.md`.
- **Acceptance check:** the summary reports (1) how often the exact-WCET predictions (oracle, `d_rob` safety) still hold, (2) any scenario where a smaller execution time **adds** a miss compared with the same scenario at exact WCET (save the scenario so it can be replayed), (3) which Fakhiha assumption each failure breaks. "None found" is acceptable only with the scenario count stated.

### E5 — Plots and tables
- **Depends on:** E2, E3, E4. Uses D8.
- **Do:** from the saved CSVs only (never from memory), draw: delay distributions per policy, hidden-violation counts for the reset baseline, `d_rob` minus oracle gap histogram, mechanism vs baselines. Include the `d_opt = 2 / d_rob = 3` strip from the explainer as a sanity figure.
- **Output:** `results/plots/*.png` (or `.svg`), `results/tables.md`, `a20/plots.py`.
- **Acceptance check:** every figure has its source CSV named in a caption file; re-running `a20/plots.py` regenerates identical tables.

### F1 — Hand simulator outputs to Fakhiha
- **Depends on:** C6, E2.
- **Do:** send Fakhiha `results/m1_running_example.txt`, the B2 brute-force case counts, and E2's oracle-vs-bounds result so she can do her week-4 "check proofs against simulator results" step.
- **Output:** `docs/handoff_to_person1.md` listing each of her claims you tested (Lemma 1, Corollaries 1–3, Theorem 2, sandwich) and the result of each, plus anything you could not test (for example Theorem 4/5, the "forever" argument, unless you implemented it).
- **Acceptance check:** every row says *tested / not tested*, with the test file or result file name. Her reply is recorded at the bottom.

### F2 — Write-up input for Yumna
- **Depends on:** E5, F1.
- **Do:** Yumna assembles Sections 6–8 after your results, and she still needs your AI-use note. Provide:
  1. **Section 6 (methodology):** workloads, parameters, baselines and why, repetition counts, software environment, exact config files.
  2. **Data for Sections 7 and 8:** the tables, figures, and an honest list of inconclusive or contradictory results.
  3. **Section 9 contribution line** for you (Umar Farooq, Person 2) and the **AI-assistance note**: what the AI did, what was checked, what was not (follow the format Fakhiha used on page 8–9 of her Research template).
  4. **Slide input** for the group presentation.
- **Output:** `docs/person2_section6.md`, `docs/person2_results_for_sections_7_8.md`, `docs/person2_section9_note.md`.
- **Acceptance check:** every number in the three files is traceable to a file in `results/`; every figure referenced exists; the AI-use note lists at least one thing that was **not** checked.

---

## 5. Known issues in the other documents (tell Yumna when relevant)

- Fakhiha's Research template says "Four points" but lists three; Section 5 heading appears twice; `[Axx]`, title and names are still placeholders.
- Guide 2 says "jobs since last miss" works for the robust rule only when `a = 1`. By Fakhiha's closed form it seems to work for every `a′ ≥ 1`. Verify in B3.
- Fakhiha's "forever" test (Theorem 5) and the fresh-start lemma are not part of your tasks. F1 asks whether you want to implement them; do so only after E3 if time remains.

## 6. Done log

| Date | Task | Note |
|------|------|------|
| | | |
