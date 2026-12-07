"""Bernat's Theorem 5 style "forever" check (plan task F3), written independently of Person 1's script.

Question answered: starting from an EMPTY processor with the given offsets (the residual offsets at an
idle switch instant), does every task keep its weakly-hard contract (a, k) in the whole infinite run?
Assumptions: single core, fixed priority (task index), job-continue, exact WCET, U <= 1.

Method (exact, finite): the pending work of each task at ticks that are multiples of the hyperperiod H
determines the whole future, and it is bounded when U <= 1, so the sequence of these states repeats
(state at n0*H equals state at (n0+p)*H). From then on the outcomes of each task repeat with a period of
r = p*H/T jobs. Therefore every window of the infinite run is one of the windows that start in the first
k0 + r jobs (k0 = first job released at or after n0*H), and only those need to be tested.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Optional, Sequence

from .contract import Contract
from .engine import simulate
from .tasks import Task, hyperperiod, utilisation_exact


@dataclass
class ForeverResult:
    decided: bool
    ok: Optional[bool] = None           # every task keeps its contract forever
    per_task: list = field(default_factory=list)   # bool per task
    n0: Optional[int] = None            # hyperperiods before the state repeats
    p: Optional[int] = None             # period of the state sequence in hyperperiods
    first_violation: Optional[tuple] = None        # (task, window start job index)
    periodic_consistent: Optional[bool] = None     # outcomes really repeat with period r (sanity check of Thm 4)
    reason: str = ""


def _states(tasks: Sequence[Task], run, H: int, count: int):
    """Outstanding work per task at tick n*H (after releases of that tick), n = 0..count-1."""
    n = len(tasks)
    released = [0] * n
    done = [0] * n
    by_task = [[j for j in run.jobs if j.task == i] for i in range(n)]
    out = []
    for nn in range(count):
        t = nn * H
        st = []
        for i in range(n):
            rel = sum(j.exec_time for j in by_task[i] if j.release <= t)
            dn = sum(1 for x in run.ran[:t] if x == i)
            st.append(rel - dn)
        out.append(tuple(st))
    return out


def forever_check(tasks: Sequence[Task], contracts: Sequence[Contract], max_hyper: int = 64) -> ForeverResult:
    if utilisation_exact(tasks) > 1:
        return ForeverResult(False, reason="U > 1: backlog may be unbounded, test not applicable")
    H = hyperperiod(tasks)
    kmax = max(c.k for c in contracts)
    nh = 8
    while True:
        run = simulate(tasks, nh * H)
        st = _states(tasks, run, H, nh)
        seen, n0, p = {}, None, None
        for n, s in enumerate(st):
            if s in seen:
                n0, p = seen[s], n - seen[s]
                break
            seen[s] = n
        if n0 is not None:
            break
        if nh >= max_hyper:
            return ForeverResult(False, reason=f"state did not repeat within {max_hyper} hyperperiods")
        nh *= 2
    horizon = (n0 + p + kmax + 2) * H
    while True:
        run = simulate(tasks, horizon)
        per, bad, cons = [], None, True
        short = False
        for i, (tk, c) in enumerate(zip(tasks, contracts)):
            o = run.outcomes(i)
            k0 = max(0, -(-(n0 * H - tk.offset) // tk.T))
            r = p * H // tk.T
            if len(o) < k0 + r + c.k - 1 + 1:
                short = True
                break
            if any(o[x] != o[x + r] for x in range(k0, len(o) - r)):
                cons = False
            good = True
            for u in range(0, k0 + r):
                if o[u:u + c.k].count("X") > c.a:
                    good = False
                    if bad is None:
                        bad = (i, u)
                    break
            per.append(good)
        if not short:
            break
        horizon += kmax * H
    return ForeverResult(True, all(per), per, n0, p, bad, cons)


def brute_forever(tasks: Sequence[Task], contracts: Sequence[Contract], hyperperiods: int = 80) -> list:
    """Long-run check by brute force: every window of every task in `hyperperiods` hyperperiods."""
    H = hyperperiod(tasks)
    run = simulate(tasks, hyperperiods * H)
    res = []
    for i, c in enumerate(contracts):
        o = run.outcomes(i)
        res.append(all(o[u:u + c.k].count("X") <= c.a for u in range(0, len(o) - c.k + 1)))
    return res
