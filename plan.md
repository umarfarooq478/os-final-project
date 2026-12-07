# A20 — Umar Farooq (Person 2) work plan (final, 2026-12-07)

**Plan status:** final. Decisions made: **D1 = test both the robust and the optimistic assumption** (section 3b) and **D3 = exact WCET in the main results plus a separate below-WCET experiment** (task E4). Still open, with defaults you can use: D2, D4–D9 (section 3). Task A4 (verify the below-WCET claim) is not done yet.
**IDs:** `D1`–`D9` are always *decisions* (section 3). Tasks are `A`, `B`, `C`, `PM` (preparation mechanism), `E`, `F`.

**Project A20:** when a weakly-hard task is switched to a *stricter* contract, when is the switch safe given the misses that already happened, and can a history-aware scheduler shorten the wait?
**Your part (Person 2):** history representation, preparation mechanism, simulator, experiments.
**Source documents:** `docs/` (guides in `docs/guides`, Fakhiha's work in `docs/person1`, Yumna's in `docs/person3`), and Fakhiha's scripts in `reference/person1_checks/`.
**Which source wins:** the three reading guides were only starting points. Where they differ from the later work (Fakhiha's Research template, Definitions Sheet, Explained Simply, her scripts; Yumna's Research template and "What I Did"), **the later work wins**. This plan has been updated that way.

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
  reference/person1_checks/   Fakhiha's 5 scripts + saved outputs, UNTOUCHED (never edit)
  tests/reference_person1.py  verbatim copies of her simulate()/rand_taskset() for cross-checks (task C2)
  ```
- Run one task's check with `python -m unittest tests.test_<TaskID>_<name> -v`. Run everything with `python -m unittest discover -s tests -v`.

---

## 1. Summary table

Critical path: **A1 → A2 → A3 → B1/B2 → C1 → C2 → C3 → C4 → C5 → C6 → PM1 → PM2 → E1 → E2/E3 → E5 → F2.**
Minimum useful by the **Dec 9 presentation**: A1, A2, A3, B1, B2, B3 (and C6 if possible). C6 is the demo of the running example.

| ID | Task | Depends on | Est. | Done |
|----|------|-----------|------|------|
| A1 | Agreement round (messages to Fakhiha & Yumna) | — | 1 h | [ ] |
| A2 | Repo skeleton + conventions | — | 1 h | [x] done 2026-12-07 |
| A3 | Reproduce Fakhiha's checks | A2 | 0.5 h | [x] done by Claude 2026-12-07 |
| A4 | Verify the claim "smaller execution times add no misses" (literature + proof, with Fakhiha) | A2 | 2 h | [x] own proof written, not reviewed by Fakhiha, paper not read |
| B1 | `Contract` + `stricter_than()` | A2, A3 | 2 h | [x] done 2026-12-07 |
| B2 | History bitmask + safety checks + `d_opt` / `d_rob` | A2 | 3 h | [x] done 2026-12-07 |
| B3 | History-representation comparison table | B2 | 3 h | [x] done 2026-12-07 |
| C1 | Task model + random task-set generator | A2 | 2 h | [x] done 2026-12-07 |
| C2 | Fixed-priority preemptive engine (job-continue) | C1, A3 | 4 h | [x] done 2026-12-07 |
| C3 | Execution-time models + transient-overload injector | C2 | 2 h | [x] done 2026-12-07 |
| C4 | Window checker + scenario builder (with overrides) | B2, C3 | 3 h | [x] done 2026-12-07 |
| C5 | Baseline switch policies + oracle | B1, B2, C4, (A1: D2, D4) | 4 h | [x] done 2026-12-07 |
| C6 | **Milestone M1:** reproduce the running example | C5 | 2 h | [x] done 2026-12-07 |
| PM1 | Preparation-mechanism design note | C6, B3, (A1: D5, D6) | 3 h | [ ] |
| PM2 | Implement the preparation mechanism | PM1, C2 | 5 h | [x] done 2026-12-07 (defaults D5/D6) |
| PM3 | Admission-guard test | PM2 | 2 h | [x] done 2026-12-07 |
| PM4 | *(stretch)* DBP and job-class schedulers | C2, B2 | 4 h | [ ] |
| E1 | Experiment harness | PM2, C5 | 3 h | [x] done 2026-12-07 |
| E2 | Experiment H1 (are the bounds far apart?) | E1 | 2 h | [x] done 2026-12-07 (exact WCET) |
| E3 | Experiment: mechanism vs baselines | E1, PM3 | 4 h | [x] done 2026-12-07 (exact WCET) |
| E4 | Experiment: execution times below WCET (E4a) + overrun stress test (E4b, optional) | E1 | 3 h | [x] E4a done 2026-12-07, E4b not done |
| E5 | Plots and result tables | E2, E3, E4 | 2 h | [x] done 2026-12-07 |
| F1 | Hand your results to Fakhiha (what you re-confirmed vs what is new) | C6, E2, A3 | 1 h | [x] written 2026-12-07; her reply pending |
| F2 | Write-up input for Yumna (Sections 6–8 data, Section 9 note) | E5, F1, A4 | 3 h | [x] written 2026-12-07 (no AI note, by request) |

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
**Not proven by Fakhiha:** that execution times below WCET cannot add misses under job-continue. Your simulator is the first place this gets exercised. Fakhiha now expects it to be true (decision D3); E4a turns that expectation into evidence.

### What Fakhiha's scripts already give you (`reference/person1_checks/`, re-run in A3: all outputs identical)

| Script | Checks | How you use it |
|---|---|---|
| `thm5_theorem5_check.py` | Thm 5 formula vs brute force, `m ≤ 8`, `q ≤ 14`, 5,236 cases. Method: the minimum number of met jobs in any `q`-window of sequences obeying `(n of m)`, found with a 1-padded word; **not** an enumeration up to a fixed length | Cross-check for B1 (answers decision D9) |
| `safety_closed_forms_check.py` | Optimistic/robust conditions, `d_opt`, `d_rob`, sandwich, by enumerating futures. Ranges: `k′ = 2…6`, all `a′ < k′`, **all** histories of length `k′−1…k′+2` = exactly 4,800 cases (not filtered by an old contract) | Reference for B2 |
| `safety_independent_recheck.py` | Lemma 1 window counts (191,160), Theorem 1 on 4,000 random future sets, `d_rob` on histories that satisfy a real old contract (18,836; `k′ = 2…5`, `k_old = 2…6`) | Reference for B2 |
| `forever_simulation_check.py` | Her simulator `simulate()`; Lemma 3, Theorem 4, Corollary 4 (5,337 contracts), Lemma 2 (471 runs) | Reference engine for C2; overload semantics for C3 |
| `idle_bound_check.py` | Lemma 4 idle-time bound (1,065 runs, worst actual/bound ratio 0.944) | Reference for idle-instant logic in C2/C5 |

**Her simulator's model (use it as the compatibility baseline):** `simulate(tasks, offs, horizon, overload=None)`. Tasks are `(C, D, T)` tuples with `C ≤ D ≤ T`; **priority = list index, task 0 highest** (not necessarily rate-monotonic); unit ticks; every job runs exactly `C`; job-continue; a job is `X` if it finishes after its absolute deadline. `overload = (task, t_lo, t_hi, extra)`: jobs of that **one task** released in `[t_lo, t_hi)` run `C + extra`. Returned outcome lists contain only jobs that have **finished**. Her random sets have 2–4 tasks, periods from `{2,3,4,5,6,8,10,12,24}`, `C` random in `[1, T]`, `D` random in `[C, T]`, random offsets, `U ≤ 1`.

**Notes about her files:**
- The scripts run their checks at the top level, so they cannot be imported. Cross-checks copy the needed function bodies verbatim into `tests/reference_person1.py` with attribution. Do not edit the originals.
- **Idle instants:** her scripts count a tick as idle only when nothing is pending **and nothing is released at that tick** (`W[t] == 0` is measured after releases). The theory (Lemma 2, residual offsets `0 ≤ o_j < T_j`) also allows an instant just *before* a release. Your engine uses the theory definition: carry-over work from earlier ticks is 0 *before* the releases at tick `t`. Her notion is a subset of yours. Tell Fakhiha if you want the two aligned.
- Her `safety_independent_recheck.py` header mentions a `lemma_check.py` that is not in the zip. It is probably `safety_closed_forms_check.py` renamed. Cosmetic.

---

## 3. Decisions log (fill in as agreed)

Ask these in **A1**. Until a decision is written here, use the **Default** and mark the dependent task's output "uses default Dn".

| # | Question | Ask whom | Default if no answer | Answer / date |
|---|----------|----------|----------------------|---------------|
| D1 | Future-service assumption: **optimistic**, **robust**, or a middle option? | Yumna (owns the research question), Fakhiha | — | **DECIDED 2026-12-07: test both.** Tell Yumna and Fakhiha (Yumna's open list still has this item) |
| D2 | Does the simulator enforce A5 (commit only at an idle instant, `s` = next release of the task)? How is the wait for an idle instant reported? | Fakhiha | Yes, enforce; report `wait_for_idle` separately from `d` | |
| D3 | Execution-time model | Fakhiha | — | **DECIDED 2026-12-07 (Fakhiha's position, relayed by Umar):** treat every job as using exactly its WCET in the main results, and run a separate experiment with execution times below WCET (E4a). She expects this adds no misses. Her written documents still list it as *not proven*, so E4a is the evidence and the paper wording follows the rule in E4. Overruns above WCET are a separate optional stress test (E4b) |
| D4 | Contract pairs: only strictly tighter requests. What to do with looser or incomparable ones? | Fakhiha, Yumna | Skip them and count how many were skipped (Fakhiha's sheet: "out of scope for now") | |
| D5 | Mechanism: how is a task's *urgency* under the new contract defined? | Fakhiha (must agree with her lemma), Yumna | `urgency = a′ − m_{k′−1}(h)`; smaller = more urgent; `< 0` means the switch is blocked even if every new job meets (corrected from `≤ 0`: urgency 0 is safe with no room left) | |
| D6 | Admission test for boosting a task: exact-WCET look-ahead over a horizon, or a sufficient response-time test? | Fakhiha | Exact-WCET look-ahead over two hyperperiods; record its cost | |
| D7 | Single core only (matches A1)? | Yumna | Yes. Multi-core is out of scope | |
| D8 | Is `matplotlib` allowed for plots, or must results be tables only? | Group | Allowed for E5 only; core stays stdlib | |
| D9 | *(answered by her scripts)* The Thm 5 check uses a 1-padded minimum-ones search, not a fixed length. May you copy function bodies from her scripts into tests with attribution? | Fakhiha | Yes, with attribution; originals untouched | Method answered 2026-12-07; ask only about the copying |

---

## 3b. D1 decided: test both robust and optimistic

**Is it a good approach? Yes.** The two are the two ends of one range: `d_opt ≤ d_rob`, and any assumption in between lands between the two delays (Corollary 3). **Robust** is the guaranteed baseline (needs no scheduler help). **Optimistic** is the necessary lower bound (no policy can commit earlier). The gap between them is exactly what a history-aware mechanism can close, so reporting both also gives your mechanism something to be measured against.

**Traps to avoid:**
1. **Optimistic is conditional.** `d_opt` is safe only if the first `k′−1` new jobs actually meet. Never report it as "the safe delay". Always report next to it whether that assumption held (`opt_assumption_held`) and the hidden-violation count.
2. **Keep the two results separate** in every table and figure (two columns, never one merged number).
3. **The mechanism is what links them.** Its commit rule uses both (task PM1).
4. **Execution times below WCET** are tested in E4a. The optimistic guarantee and the mechanism (whose priorities depend on history) are the parts that could be affected.

**Where "test both" shows up in the tasks:**

| Task | What it now requires |
|---|---|
| B2 | Both checks and both delays, brute-force verified (already planned) |
| C5 | `formula_opt` (unguarded, records `opt_assumption_held`) and `formula_rob` as separate policies |
| PM1 | Hybrid commit rule: commit at once if robust holds; else commit if optimistic holds **and** the guarantee test says the first `k′−1` new jobs will meet |
| PM2 | Records the `mode` used at each commit and checks the optimistic guarantee |
| E1 | CSV columns `mode` and `opt_assumption_held` |
| E2 | How often the optimistic assumption holds by itself under plain fixed priority |
| E3 | Results split by mode; unguarded `formula_opt` shown as a policy |
| E4 | How often the optimistic guarantee fails when execution times vary |
| F2 | Robust and optimistic presented as two separate results |

## 4. Tasks

### A1 — Agreement round
- **Depends on:** nothing.
- **Inputs:** section 3 of this file; Yumna's open list (she is waiting on D1 and on your simulator results); Fakhiha's limits list.
- **Do:** send one message to Fakhiha and Yumna: (1) D1 is decided, test both (they need to know: Yumna's open list still asks for it, and the research question should mention both); (2) D2 and D4–D9 with their defaults (D1 and D3 are decided). Fakhiha's `a20_person1_checks` folder is already in the repo (`reference/person1_checks/`), so no need to ask for it. Ask only for permission to copy function bodies from her scripts into tests (D9).
- **Output:** section 3 filled in, copied to `decisions.md`. Nothing else; her scripts are already in `reference/person1_checks/`.
- **Acceptance check:** every D1–D9 row has an answer *or* an explicit "default accepted" with a date. If someone has not replied, write "no reply, default used".
- **🗣️ Discuss first:** this task *is* the discussion. D1 and D3 are decided. D5 and D6 matter most now (task PM1 uses them), then D2 (idle-instant rule) for task C5.
- **If blocked:** continue with the defaults and mark outputs "uses default Dn". Do not wait.

### A2 — Repo skeleton
- **Depends on:** nothing.
- **Do:** create the layout in the Conventions section: `a20/__init__.py`, `tests/`, `results/`, `docs/` (already exists), `decisions.md`, a short `README.md` with the run commands.
- **Output:** the folders and files above, plus `tests/test_A2_smoke.py` with one trivial passing test.
- **Acceptance check:** `python -m unittest discover -s tests -v` passes, and `python -c "import a20"` works from the repo root.

### A3 — Reproduce Fakhiha's checks
- **Depends on:** A2 (layout only; her files are already in `reference/person1_checks/`).
- **Do:** from inside `reference/person1_checks/` run each of the 5 scripts with `python3 -I <script>.py`, save the output to `results/person1_repro/<script>.txt`, and diff it against `reference/person1_checks/results/`.
- **Output:** `results/person1_repro/*.txt` and `results/person1_repro/README.md`.
- **Acceptance check:** every diff is empty (counts identical).
- **Status: done by Claude on 2026-12-07** in a fresh container. All five outputs are identical. Run times were 59 s, 32 s, under 1 s, 5 s and 2 s (the scripts' README says "a few minutes" for the last two). Re-run on your own machine only if you want your own confirmation. If any diff is ever non-empty, tell Fakhiha before building on her numbers.

### A4 — Verify "smaller execution times add no misses"
- **Depends on:** A2 (notes folder only). It needs no simulator, so it can be done in parallel with B and C.
- **Why:** decision D3 rests on Fakhiha's expectation that execution times below WCET add no misses, but her own documents list it as *not proven*, and E4a only tests it on sampled scenarios. A test is not a verification. This task checks the claim itself so the paper can state it properly.
- **Status so far (citation only):** the reference I had in mind is S. Baruah and A. Burns, "Sustainable Scheduling Analysis," 27th IEEE Real-Time Systems Symposium (RTSS 2006), Rio de Janeiro, pp. 159–168. A web search on 2026-12-07 confirmed the title, venue and pages ([York publication page](https://www.cs.york.ac.uk/rts/publications/Baruah2006.html), [PDF](https://cs.york.ac.uk/rts/static/papers/R:Baruah:2006.pdf)). **The PDF has not been opened and the theorem has not been read.** Also, that paper is about whether schedulability *tests* for hard deadlines stay valid when a system behaves better than specified. The claim we need is about **each job's finish time** under job-continue, which is stronger than "the test still passes".
- **Do:**
  1. Read the paper's treatment of fixed-priority preemptive scheduling and shorter execution times. Write down its exact statement, its assumptions, and whether it says anything about individual finish times or only about schedulability tests.
  2. State the claim you need, precisely: *single core, fixed priority, preemptive, work-conserving, job-continue, fixed release times and offsets: if the execution time of any job is reduced, the finish time of no job increases.* Consequence: no job can go from met to missed, so no window gains a miss.
  3. Either point to a theorem in the paper that implies it (give theorem number and page), or write your own proof. A starting idea: finish time of a job is the fixed point of its level-i busy-period equation, which is monotone in every execution time.
  4. State the **scope**: this covers plain fixed priority only. It says nothing about the preparation mechanism, whose priorities depend on history; E4a tests that part.
  5. Send it to Fakhiha. Ask her to review, and to update the two "not proven" lines in her documents if she agrees.
- **Output:** `docs/sustainability_note.md` with: the precise claim, its assumptions, the proof or the theorem pointer, a citation block that says exactly what was read ("verified: yes/no, what I read"), the scope limits, and Fakhiha's reply with date.
- **Acceptance check:** the note contains all of the above. If the paper only covers schedulability tests and gives no per-job statement, the note says so explicitly and relies on your own proof. If you cannot complete a proof, the note says "not proven" and the paper must keep calling it an experimental observation (E4 wording rule).
- **🗣️ Discuss first:** ask Fakhiha whether she already has a proof or reference for this. If she does, this task becomes checking hers.

### B1 — `Contract` and `stricter_than()`
- **Depends on:** A2, A3.
- **Inputs:** section 2 ("Stricter", "Stricter test vectors"), `reference/person1_checks/thm5_theorem5_check.py`.
- **Do:** in `a20/contract.py` implement
  - `Contract(a, k)` with validation `0 ≤ a < k`.
  - `satisfies(seq, contract)`: true if every window of `k` outcomes has ≤ `a` misses; raise or return `None` for sequences shorter than `k` (undefined, per Fakhiha §1).
  - `stricter_than(new, old)` using the Thm 5 formula from section 2.
  - `stricter_than_bruteforce(new, old, L)`: enumerates all `{M,X}` sequences of length `L` (an **independent** check, written by you).
  - `min_met_in_window(n, m, q)`: the minimum number of met jobs in any `q`-window of a sequence obeying `(n of m)`, using the 1-padded-word idea from her script (copy with attribution, or re-derive). Then `p ≤ min_met_in_window(n, m, q)` is her brute-force form of the "harder" test.
- **Output:** `a20/contract.py`, `tests/test_B1_contract.py`.
- **Acceptance check:**
  1. All "Stricter test vectors" from section 2 give the stated answers (including reflexive = true and `(1,3)` / `(2,7)` incomparable in both directions).
  2. (a) Formula vs `min_met_in_window` over `m ≤ 8`, `q ≤ 14`: expected **5,236 cases and 0 mismatches** (her script does this in under a second). (b) Formula vs your own `stricter_than_bruteforce` over `m ≤ 6`, `q ≤ 10`, `L = m + q`: expected **0** mismatches (finite-length evidence, not a proof). Print the number of cases checked in both.
- **🗣️ Discuss first:** nothing new (D9 is answered; only the copy permission remains).

### B2 — History, safety checks, `d_opt` and `d_rob`
- **Depends on:** A2. Both checks are required (D1: test both).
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
  2. Closed forms equal `d_bruteforce` for every `k′ ≤ 6`, every `a′ < k′`, every history of length `k′−1 … k′+2` over `{M,X}`. Expected mismatches: **0**. Print the case count. (With these exact ranges the unfiltered count is **4,800**, the same as her `safety_closed_forms_check.py`; if yours differs, your enumeration differs from hers, so find out why. For the old-contract run, her `safety_independent_recheck.py` uses `k′ = 2…5`, `k_old = 2…6`, history lengths `k′−1…k′+2` and gets **18,836**; using the same ranges you should get the same count. Zero mismatches is what matters.) Run it twice: once on all histories, once only on histories that satisfy a chosen old contract such as `(a′+1, k′)`, and report both counts.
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
- **Depends on:** A2.
- **Do:** in `a20/tasks.py` implement `Task(C, T, D, offset, priority)` and `generate_taskset(n, u_target, seed, period_range=(2, 24), constrained=True)`:
  - UUniFast for utilisations, integer periods drawn from `period_range`, `C = max(1, round(u·T))`, `D = T` (or random in `[C, T]` when `constrained` is set), offsets in `[0, T−1]`, rate-monotonic priorities (shorter period = higher priority; break ties by index).
  - Return the *actual* `U` (rounding changes it) and reject sets with `U > 1`.
  - `hyperperiod(tasks)`.
  - `generate_person1_style(seed)`: reproduces **her** random-set distribution (2–4 tasks, periods from `{2,3,4,5,6,8,10,12,24}`, `C` in `[1,T]`, `D` in `[C,T]`, random offsets, `U ≤ 1`, priority = index, no sorting) so your results are comparable with hers and C2 can be cross-checked on identical inputs.
  - In `generate_taskset`, sort tasks by period so that **index order is rate-monotonic** (priority = index, the same convention as her simulator).
- **Output:** `a20/tasks.py`, `tests/test_C1_tasks.py`.
- **Acceptance check:** same seed gives an identical set; 1,000 generated sets all have `D ≤ T`, `C ≥ 1`, `0 ≤ offset < T`, `U ≤ 1`; mean actual `U` is within 0.05 of `u_target` over those sets. (The period range 2–24 mirrors Fakhiha's tests so hyperperiods stay small.) `generate_person1_style` also gives identical sets for identical seeds and always satisfies `C ≤ D ≤ T` and `U ≤ 1`.

### C2 — Fixed-priority preemptive engine (job-continue)
- **Depends on:** C1, A3.
- **Do:** in `a20/engine.py` implement a tick-by-tick simulator for one core:
  - Each tick the highest-priority ready job runs. Jobs of one task run in release order.
  - Job-continue: a job that passes its deadline keeps running to completion; its outcome is `X` if `finish > release + D`, else `M`.
  - Record per job: task, release, finish, outcome, response time.
  - `idle_instants(run)`: ticks `t` where the work carried over from earlier ticks is 0 **before** the releases of tick `t` (theory definition, see section 2). Also return `idle_ticks_strict` (nothing pending and nothing released at `t`), which is the notion her scripts use, so you can compare with her `idle` list.
  - Per-task outcome strings in release order.
  - Priority lookup must be a function `priority(job, state)`, not a fixed field, so PM2 can plug in dynamic priorities. The default is **task index order (task 0 highest)**, the same as her simulator.
- **Output:** `a20/engine.py`, `tests/test_C2_engine.py`.
- **Acceptance check (exact):**
  1. Tasks `τ1 = (C 1, T 4)`, `τ2 = (2, 6)`, `τ3 = (3, 12)`, `D = T`, all offsets 0, priorities `τ1 > τ2 > τ3`: over 24 ticks every job of every task is `M`, and the maximum response time of `τ3` is **10** (this is the worked RTA example from Guide 1).
  2. A task with `C = 3, T = 4, D = 2`: every outcome is `X`, yet every job still has a finish time (`finish = release + 3` when alone). This proves job-continue.
  3. A single task `C = 1, T = 4`: the processor is idle with nothing pending at ticks 1, 2, 3 of every period.
  4. Two runs with the same inputs give identical outputs.
  5. **Cross-check against her simulator:** on 300 sets from `generate_person1_style` (fixed seed), with and without an overload `(task, t_lo, t_hi, extra)`, over horizon `40 × hyperperiod`, your per-task outcome lists equal the output of her `simulate()` (copied verbatim into `tests/reference_person1.py`). Compare only jobs that have finished in both (her lists contain only finished jobs). Expected mismatches: **0**. If there is one, do not "fix" the test: find which side is wrong and tell Fakhiha.

### C3 — Execution-time models and transient-overload injector
- **Depends on:** C2. (D3 is decided: exact WCET for the main results, below-WCET in E4a.)
- **Do:** in `a20/execmodels.py`:
  - `ExactWCET`: every job takes `C`.
  - `RandomBelowWCET(seed, low_frac, p_overrun, overrun_frac)`: uniform integer in `[ceil(low_frac·C), C]`, and with probability `p_overrun` take `C + ceil(overrun_frac·C)` instead. E4a uses `p_overrun = 0` (every time ≤ WCET, so the definition of WCET still holds). E4b uses `p_overrun > 0` and is only a stress test, because an overrun exceeds the WCET by definition.
  - `inject_overload(task, t_lo, t_hi, extra)`: jobs of that task released in `[t_lo, t_hi)` run `C + extra` ticks. This is exactly her overload semantics (so C2's cross-check can use it) and produces the **transient event** that her assumption A3 says causes the history's misses. Several overloads may be combined if you need a larger burst.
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
  - `formula_opt` and `formula_rob`: commit after `d_opt` / `d_rob` extra jobs. `formula_opt` is **unguarded**: nothing makes the first `k′−1` new jobs meet, so it can produce hidden violations. Record `opt_assumption_held` (did the first `k′−1` new jobs after the commit all meet?) and count the violations. `formula_rob` needs no help.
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

### PM1 — Preparation-mechanism design note
- **Depends on:** C6, B3. Uses D5, D6. (D1 is decided: both assumptions.)
- **Inputs:** Guide 2 §3.2 (5-step sketch), B3 table, decisions D1, D5, D6.
- **Do:** write `docs/mechanism.md` (about one page) with:
  1. **Trigger:** a request to switch to `(a′, k′)` arrives for task `i`.
  2. **Commit rule (uses both assumptions):** at each job of task `i`: if the **robust** condition holds, commit (mode `robust`; guaranteed, needs no help). Else if the **optimistic** condition holds **and the guarantee test says the first `k′−1` new jobs will meet** (the boost plus the D6 admission look-ahead), commit (mode `optimistic-guaranteed`). Else keep preparing. The optimistic-guaranteed mode is the "in-between" point of Corollary 3. Log the `mode` of every commit.
  3. **Preparing:** otherwise put task `i`'s next jobs in a *preparing* priority class ranked by `urgency` (D5).
  4. **Guard:** never boost task `i` if that would break another task's **current** contract (admission check from D6).
  5. **Record:** request time and commit time. The difference is the delay to minimise.
  Also state: which assumptions (A1–A5) it needs, what it **guarantees** (and under which assumption it guarantees it), and what it does *not* guarantee. A preparation mechanism cannot promise `d < d_opt` (that is impossible), only to reach commit sooner than `d_rob` when the guard passes.
- **Output:** `docs/mechanism.md`.
- **Acceptance check:** the note contains pseudocode for steps 1–5, a worked run on `MXX` showing which jobs get boosted, a stated guarantee in one sentence with its assumptions, a guarantee stated **per mode** (`robust` and `optimistic-guaranteed`), and the answers to D5 and D6 it relies on. Fakhiha and Yumna have each confirmed the guarantee sentence is consistent with the theory (write their reply and date at the bottom).
- **🗣️ Discuss first:** D5, D6. Ask Fakhiha: is "the first `k′−1` new jobs meet" something the mechanism can *prove*, or only *aim for*? The answer decides what you may claim.

### PM2 — Implement the preparation mechanism
- **Depends on:** PM1, C2.
- **Do:** in `a20/mechanism.py`:
  - Dynamic priority hook for the engine: preparing jobs get a priority from `urgency`; all others keep rate-monotonic priority.
  - Admission guard per D6.
  - Logging of `t_request`, `t_commit`, idle wait, jobs boosted, and any job of **another** task that missed because of boosting.
  - Per-job overhead measure: count of operations per scheduling decision (report as a number, not nanoseconds).
- **Output:** `a20/mechanism.py`, `tests/test_PM2_mechanism.py`.
- **Acceptance check:** on 200 random scenarios, (1) mechanism delay `≥ d_opt` always; (2) when the mechanism commits, no window ending ≥ `s` of the target task violates `(a′, k′)` among the crossing windows **or** the run reports it as a finding (never silently pass); (3) a log line is produced for every boost; (4) on the C6 example with a suitable task set the mechanism commits with delay in `[d_opt, d_rob]`; (5) in `optimistic-guaranteed` mode with exact WCET, the first `k′−1` new jobs of the target task all meet in every scenario (any exception is a finding to report, not a test to loosen). Print the share of scenarios where mechanism delay `< d_rob`.

### PM3 — Admission-guard test
- **Depends on:** PM2.
- **Do:** hand-build a 2–3 task scenario where boosting task `i` would make another task `j` break its **current** contract.
- **Output:** `tests/test_PM3_guard.py`.
- **Acceptance check:** with the guard on, task `j` keeps its contract and the mechanism either refuses to boost or boosts less, so the commit is delayed; with the guard off the test shows `j` breaking its contract (this proves the guard matters). Both outcomes asserted.

### PM4 — *(stretch)* DBP and job-class schedulers
- **Depends on:** C2, B2. Only if time allows.
- **Do:** implement DBP (priority from distance to failure) and a Choi-style job-class scheduler as comparison schedulers. Write DBP's priority function in pseudocode first (Guide 2 question). Compute DBP distances for the `MXX` history under `(2,4)` and under `(1,4)`.
- **Output:** `a20/schedulers_extra.py`, `tests/test_PM4_extra.py`, short note in `docs/findings.md`.
- **Acceptance check:** `MXX` under `(1,4)` has distance 0 (already failing, as Guide 2 says); two tasks both at distance 1 are resolved by a documented tie-break rule.
- **Caveat:** Moyano's exact priority rule is not in the guides, only the idea. Read the paper before implementing the job-class scheduler, and mark anything you had to guess.

### E1 — Experiment harness
- **Depends on:** PM2, C5.
- **Do:** in `a20/experiments.py`, a runner that reads a JSON config (`seeds`, number of tasks, `U` range, period range, contract pairs, overload parameters, execution model) and runs all policies on the **same** scenarios, writing `results/<name>.csv` plus a copy of the config as `results/<name>.config.json`.
- **Output:** `a20/experiments.py`, `tests/test_E1_harness.py`, `configs/smoke.json`.
- **Acceptance check:** running the smoke config twice gives **byte-identical** CSV files; the config is saved next to every CSV; each row has the columns `scenario_id, policy, delay_d, wait_for_idle, hidden_violations, skipped_reason, mode, opt_assumption_held`.

### E2 — Experiment H1
- **Depends on:** E1.
- **Hypothesis H1 (from the research template):** `d_rob` is longer than the exact (oracle) delay on a measurable share of task sets, so the gap between the bounds is worth closing.
- **Do:** run the exact-WCET experiment over at least 1,000 scenarios across several contract pairs. Report share with `d_rob > oracle`, mean and maximum gap, and the same for `d_opt` vs oracle. **Important caveat from Fakhiha's Remark:** under A1–A5 the future is one known sequence, so the exact earliest switch can be computed offline; the two bounds matter when the future is *not* known exactly (execution times below WCET, unknown offsets) or when the scheduler reacts to history. So state clearly that in exact-WCET mode you compare the bounds with a value an online system would not have, and repeat the share with variable execution times (E4) before concluding anything about H1. Also report, for plain fixed priority (no mechanism), **how often the optimistic assumption holds by itself**: the share of scenarios where the first `k′−1` new jobs all meet after a commit at `d_opt`. This number tells you whether the optimistic bound is reachable without help.
- **Output:** `results/h1.csv`, `results/h1.config.json`, `results/h1_summary.md`.
- **Acceptance check:** the summary states the share as a number with the scenario count (and the optimistic-assumption share), says plainly whether H1 is **supported, not supported or inconclusive**, and lists any scenario where the oracle was outside `[d_opt, d_rob]` (that would be a bug or a finding; investigate before reporting).

### E3 — Mechanism vs baselines
- **Depends on:** E1, PM3.
- **Do:** compare `reset_history`, `wait_k`, `formula_opt` (unguarded), `formula_rob`, `oracle` and the mechanism (both modes, reporting `mode`) on: hidden violations, request-to-commit delay, unnecessary delay vs oracle, extra misses caused in other tasks, per-job overhead.
- **Output:** `results/mech.csv`, `results/mech.config.json`, `results/mech_summary.md`.
- **Acceptance check:** the summary has one table with all five metrics for all policies, a split of the mechanism's results by mode (`robust` vs `optimistic-guaranteed`), the share of `formula_opt` commits whose optimistic assumption failed, and includes the cases where the mechanism does **not** help (for example when the guard refuses). It must not claim a guarantee beyond the one written in `docs/mechanism.md`.

### E4 — Execution times below WCET (E4a) and overrun stress test (E4b)
- **Depends on:** E1. (D3 is decided.) The paper wording below also depends on A4.
- **Why:** Fakhiha's position (D3): the main results treat every job as using exactly its WCET, and a separate experiment looks at execution times below WCET. She expects this adds no misses. Her written documents (Definitions Sheet, Section 7 "Limits"; Research template, Section 5 "Not covered") still say it is **not proven**. This task turns the expectation into evidence. **Hypothesis H2:** for a fixed scenario, lowering execution times (never above WCET) never turns a met job into a missed one.
- **An argument (mine, not verified by the group; task A4 checks it and writes it up properly):** in plain single-core fixed-priority preemptive scheduling with job-continue and fixed release times, the schedule is work-conserving and lower-priority jobs never delay higher-priority ones. So every job's finish time stays the same or gets earlier when execution times get shorter, no job can go from met to missed, and the miss count cannot grow. I recall this is the known "sustainability" property of uniprocessor fixed-priority scheduling (Baruah and Burns, 2006), but I have not read that paper here, so cite it only after checking it. **This argument does not cover the preparation mechanism.** Its priorities depend on the outcome history, so a shorter execution could change priorities and then change other jobs (a scheduling anomaly is possible). That is why the mechanism must be tested here.
- **E4a (main):** `RandomBelowWCET` with `p_overrun = 0` and times uniform in `[ceil(0.5·C), C]` (the D3 default). For each scenario run the **same** scenario (same releases, same seeds elsewhere) at exact WCET and at reduced times, under (i) plain fixed priority and (ii) the mechanism, and compare job by job.
- **E4b (optional stress test):** overruns beyond WCET (`p_overrun = 0.05`, overrun to `C + ceil(0.5·C)`). An overrun breaks the definition of WCET, so this says nothing about the theory. Report it in its own section and never mix it into E4a.
- **Output:** `results/exec_var.csv` and `results/exec_var.config.json` (E4a), `results/exec_overrun.csv` and its config (E4b, if done), `results/exec_var_summary.md`.
- **Acceptance check:** the summary reports, for E4a: (1) the scenario count; (2) for plain fixed priority, the number of jobs whose outcome got **worse** (met to missed) at reduced times; expected **0**, and any non-zero value is a counterexample to the argument above (save the scenario so it can be replayed, and tell Fakhiha); (3) the same count for the mechanism, with every anomaly saved; (4) how often the oracle, `d_rob` safety and the mechanism's optimistic-mode guarantee still hold; (5) whether commit delays got longer, shorter or unchanged. "None found" is acceptable only with the scenario count stated. E4b results, if any, are in a separate section.
- **Wording rule for the paper:** write "in N tested scenarios no job got worse at reduced execution times under plain fixed priority" and cite the argument only once A4's note is done and Fakhiha has accepted it. Do **not** write "this does not affect our results" without that, because her own documents list it as unproven. If she now has a proof or a reference, ask her to add it to the Definitions Sheet and update those two "not proven" lines so the paper is consistent.
- **🗣️ Discuss first:** ask Fakhiha whether she has a proof or a reference for "smaller execution times do not add misses". If yes, E4a cites it. If no, E4a is evidence, not proof.

### E5 — Plots and tables
- **Depends on:** E2, E3, E4. Uses D8.
- **Do:** from the saved CSVs only (never from memory), draw: delay distributions per policy, hidden-violation counts for the reset baseline, `d_rob` minus oracle gap histogram, mechanism vs baselines. Include the `d_opt = 2 / d_rob = 3` strip from the explainer as a sanity figure.
- **Output:** `results/plots/*.png` (or `.svg`), `results/tables.md`, `a20/plots.py`.
- **Acceptance check:** every figure has its source CSV named in a caption file; re-running `a20/plots.py` regenerates identical tables.

### F1 — Hand simulator outputs to Fakhiha
- **Depends on:** C6, E2.
- **Do:** her scripts already test Lemma 1, Corollaries 1–3, Theorem 2, Lemma 2–4 and Corollary 4 on exact WCET with her own simulator. Send Fakhiha `results/m1_running_example.txt`, your B2 case counts, the C2 cross-check result, and E2/E4 results, and say which of her claims your **independent code re-confirms** and which results are **new** (variable execution time, the mechanism) so she can do her week-4 "check proofs against simulator results" step.
- **Output:** `docs/handoff_to_person1.md` listing each of her claims (Lemma 1, Corollaries 1–3, Theorem 2, sandwich, Lemma 2–4, Corollary 4) as *re-confirmed independently / new evidence / not tested*, with the file that shows it. Theorem 4/5 (the "forever" test) is *not tested* unless you implemented it.
- **Acceptance check:** every row says *tested / not tested*, with the test file or result file name. Her reply is recorded at the bottom.

### F2 — Write-up input for Yumna
- **Depends on:** E5, F1.
- **Do:** Yumna assembles Sections 6–8 after your results, and she still needs your AI-use note. Provide:
  1. **Section 6 (methodology):** workloads, parameters, baselines and why, repetition counts, software environment, exact config files.
  2. **Data for Sections 7 and 8:** the tables, figures, and an honest list of inconclusive or contradictory results. Present the **robust** results (guaranteed, no help needed) and the **optimistic** results (necessary lower bound, reachable only with the mechanism) as two separate results, never merged.
  3. **Section 9 contribution line** for you (Umar Farooq, Person 2) and the **AI-assistance note**: what the AI did, what was checked, what was not (follow the format Fakhiha used on page 8–9 of her Research template).
  4. **Slide input** for the group presentation.
- **Output:** `docs/person2_section6.md`, `docs/person2_results_for_sections_7_8.md`, `docs/person2_section9_note.md`.
- **Acceptance check:** every number in the three files is traceable to a file in `results/`; every figure referenced exists; the AI-use note lists at least one thing that was **not** checked.

---

## 5. Known issues in the other documents (tell Yumna when relevant)

- Fakhiha's Research template says "Four points" but lists three; Section 5 heading appears twice; `[Axx]`, title and names are still placeholders.
- Guide 2 says "jobs since last miss" works for the robust rule only when `a = 1`. By Fakhiha's closed form it seems to work for every `a′ ≥ 1`. Verify in B3.
- Fakhiha's scripts check the "forever" argument (Lemma 2–4, Corollary 4) but there is no standalone function that *certifies* a post-switch schedule (Theorem 5). It is not one of your tasks; implement it only after E3 if time remains.
- Her scripts' README says the last two take "a few minutes"; they took seconds in the re-run (A3). Her `safety_independent_recheck.py` header mentions a missing `lemma_check.py`. Both cosmetic.
- Her simulator treats priority as list index (not rate-monotonic) and counts an idle tick only when nothing is released at that tick; see section 2.
- Her documents still say that smaller execution times are *not proven* safe, while her current position is that they add no misses. Ask her to make the documents say the same thing (see E4).

## 6. Done log

| Date | Task | Note |
|------|------|------|
| 2026-12-07 | A3 | Claude re-ran all five of Fakhiha's scripts; outputs identical to her saved results (`results/person1_repro/`) |
| 2026-12-07 | D1 | Decided: test both robust and optimistic (reported by Umar; Yumna and Fakhiha still to be told) |
| 2026-12-07 | D3 | Decided (Fakhiha's position via Umar): exact WCET in main results; below-WCET experiment E4a; overrun stress test E4b optional. Paper wording rule in E4 |
| 2026-12-07 | A4 | Citation for Baruah & Burns, RTSS 2006, pp. 159–168 confirmed by web search (title, venue, pages). Paper not opened, theorem not read, claim not yet verified |
| 2026-12-07 | A2, B1, B2 | Done. Code lives in `umar_tasks/` (not repo-root `a20/`, `tests/`); details in `umar_tasks/GUIDE.md` |
| 2026-12-07 | B3 | Done. Guide 2 correction: jobs-since-last-miss works for robust rule for every a'. Tell Yumna (D5) |
| 2026-12-07 | C1 | Done. Low U targets with many tasks floored by C>=1 (documented) |
| 2026-12-07 | C2 | Done. 600 cross-check runs vs her simulate(): 0 mismatches |
| 2026-12-07 | C3 | Done. Overload example drains 18 ticks after window end |
| 2026-12-07 | C4 | Done. Yield low for highest-priority targets; E1 must state target index and kept count |
| 2026-12-07 | C5 | Done. Policies online; only 65 of 184 random scenarios admit any safe commit (steady state violates new contract in 70). Filter in E1 |
| 2026-12-07 | C6 | M1 done: umar_tasks/results/m1_running_example.txt, exact numbers match. To send to Yumna and Fakhiha |
| 2026-12-07 | PM1 | Drafted with defaults D5, D6; awaiting Fakhiha/Yumna confirmation. Corrected D5: blocked is urgency < 0 |
| 2026-12-07 | PM2 | Done on defaults. 200 scenarios: 84 commits (43 opt-guaranteed, 41 robust), 0 below d_opt, 27 below d_rob, 0 guard leaks; 116 never committed (reasons not yet split) |
| 2026-12-07 | PM3 | Done. Guard on: other task keeps contract, commit delayed; guard off: it breaks in 5 windows. Test exposed a PM2 bug (no boost when optimistic held but look-ahead failed), fixed; PM2 now 116 commits of 200 (41 opt-guaranteed, 75 robust), 28 below d_rob, 0 below d_opt |
| 2026-12-07 | E1 | Done. Smoke run byte-identical; yield low (5 of 40 seeds), use thousands of seeds in E2/E3 |
| 2026-12-07 | E2 | Done: 1,658 scenarios kept, 713 with oracle; oracle < d_rob in 89.3%, = d_opt in 98.7%, never < d_opt. Fixed scenario builder (switch after transient, at idle instant) and oracle margin; C4/C5/PM2 numbers changed (see umar_tasks/GUIDE.md) |
| 2026-12-07 | E3 | Done. Oracle-subset (713): mechanism mean delay 1.20 vs formula_rob 1.87, 0 crossing violations both; optimistic-guaranteed mode 525/525 held; no commit in 247 of 1,658; 17 replays per scenario |
| 2026-12-07 | A4, E4a | A4: own proof (sustainability note), paper NOT read (proxy refused), Fakhiha review pending. E4a: plain FP 0 worse / 0 later in 1,658 scenarios; mechanism: 108 scenarios (414 jobs) with a job missed at reduced times but met at exact times, so E3 results do not automatically carry over. E4b (overruns) not done |
| 2026-12-07 | E5 | Done: umar_tasks/results/tables.md, results/plots/fig1-6, CAPTIONS.md; regenerated identically |
| 2026-12-07 | F1 | docs/handoff_to_person1.md written; reply from Fakhiha pending |
| 2026-12-07 | F2 | person2_section6.md, person2_results_for_sections_7_8.md, person2_section9_note.md written; AI note left out by request though guidelines section 09 ask for it; Part C.5 of Research.pdf has one |
| | | |
