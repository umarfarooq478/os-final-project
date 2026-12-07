# Do smaller execution times add misses? (task A4)

## Claim
**Setting.** Single core; fixed task priorities; preemptive; work-conserving (the core never idles while a job is pending); job-continue (a late job still runs to completion, a miss is only the outcome X); fixed release times (offsets and periods do not depend on execution); integer execution times of at least 1; jobs of one task run in release order.

**Claim.** Fix any execution-time vector `e` and any vector `e'` with `e'_J <= e_J` for every job `J`. Then `finish'_J <= finish_J` for every job `J` (finish times never get later). Consequently every job that meets its deadline under `e` also meets it under `e'`: no job goes from met to missed. Every window of any task then has at most as many misses under `e'` as under `e`, so any weakly-hard contract satisfied under `e` is also satisfied under `e'`.

## Proof (mine; not taken from a paper)
Take a job `J` of task `i` released at `r_J`. Let `H_J` be the set of jobs with priority higher than `J`: all jobs of higher-priority tasks, and the earlier jobs of task `i`; add `J` itself. `J` has the lowest priority in `H_J`. Jobs outside `H_J` (lower-priority tasks and later jobs of task `i`) never run while a job of `H_J` is pending, so they do not influence the schedule of `H_J`.

Let `U(t)` be the work of the jobs in `H_J` released at or before the start of tick `t` and not yet completed at the start of tick `t`, after the releases of tick `t`. Because the core is work-conserving among `H_J`, it serves one unit of `H_J` work in every tick in which `U(t) > 0`, so
`U(t+1) = max(0, U(t) - 1) + a(t+1)`, where `a(t+1)` is the work released at tick `t+1` by jobs of `H_J`.
This recursion is monotone: if `a'(t) <= a(t)` for all `t` and `U'(0) <= U(0)`, then by induction `U'(t) <= U(t)` for all `t`. Reducing an execution time can only reduce some `a(t)` (the release times are fixed), so `U' <= U` pointwise.
`J` is served only when no other job of `H_J` is pending, so `J` finishes at the first tick `t >= r_J` at which the work of all jobs of `H_J` released up to `t` is completed, that is at the first `t >= r_J` with `U(t+1) = 0` before new releases. Since `U' <= U`, the set of such ticks under `e'` contains the set under `e`; the first element cannot be later. Hence `finish'_J <= finish_J`. For met jobs, `finish_J <= r_J + D` implies `finish'_J <= r_J + D`. For the window statement: the set of missed jobs under `e'` is a subset of that under `e`, so every window contains no more misses. QED.

## Scope (what this does not cover)
- It is a statement about **plain fixed priority**. It says nothing about a scheduler whose priorities depend on the outcome history, such as the preparation mechanism: shorter times change the history and therefore the boosts and commit decisions, so a job can get worse. Experiment E4a measures this (`results/exec_var_summary.md`).
- It needs fixed release times. Jitter or sporadic arrivals that depend on completion are not covered.
- Under reduced times the *delays* `d_opt`, `d_rob` and the oracle's delay can change (they only depend on the outcomes, which only get better for plain fixed priority), but the safety statements (`m_r(h) <= a'`, last outcomes all met) stay true when misses disappear.

## Citation status (honest)
I recalled S. Baruah and A. Burns, "Sustainable Scheduling Analysis", 27th IEEE RTSS 2006, pp. 159-168 as the known source for the sustainability of uniprocessor fixed-priority scheduling. A web search on 2026-12-07 confirmed title, venue and pages. **I could not open the PDF (the network proxy refused the host), so I have not read the paper and do not state what theorem it contains.** That paper is about schedulability *tests*; the claim above is about each job's finish time. Do not cite the paper for this claim until someone has read it. The proof above stands on its own.

## Empirical check
`python3 -m a20.exec_var configs/exec_var.json` (E4a) runs plain fixed priority at exact and reduced times on the E3 scenarios and compares every job's outcome and finish time. See `results/exec_var_summary.md` for the counts.

## Review
Fakhiha Rameen: reviewed? ___ (date ___). If she agrees, she should update the two "not proven" lines in her documents (Definitions Sheet Section 7 "Limits"; Research template Section 5 "Not covered") for the plain fixed-priority case, and keep them for the mechanism.
