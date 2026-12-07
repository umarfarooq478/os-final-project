"""Task model and random task-set generators (plan task C1).

Convention (same as Fakhiha's simulator): priority = index in the task list, index 0 highest.
`generate_taskset` sorts by period so index order is rate-monotonic.
"""
from __future__ import annotations
import math
import random
from dataclasses import dataclass
from fractions import Fraction

PERSON1_PERIODS = (2, 3, 4, 5, 6, 8, 10, 12, 24)


@dataclass(frozen=True)
class Task:
    C: int
    T: int
    D: int
    offset: int = 0
    priority: int = 0  # lower number = higher priority

    def __post_init__(self):
        if not (1 <= self.C <= self.D <= self.T):
            raise ValueError(f"need 1 <= C <= D <= T, got C={self.C} D={self.D} T={self.T}")
        if not (0 <= self.offset < self.T):
            raise ValueError("need 0 <= offset < T")


def utilisation(tasks) -> float:
    return sum(t.C / t.T for t in tasks)


def utilisation_exact(tasks) -> Fraction:
    return sum((Fraction(t.C, t.T) for t in tasks), Fraction(0))


def hyperperiod(tasks) -> int:
    h = 1
    for t in tasks:
        h = h * t.T // math.gcd(h, t.T)
    return h


def _uunifast(n: int, u: float, rnd: random.Random) -> list[float]:
    out, rest = [], u
    for i in range(1, n):
        nxt = rest * rnd.random() ** (1.0 / (n - i))
        out.append(rest - nxt)
        rest = nxt
    out.append(rest)
    return out


def generate_taskset(n: int, u_target: float, seed: int, period_range=(2, 24),
                     constrained: bool = True, max_tries: int = 1000):
    """UUniFast utilisations, integer periods, C = max(1, round(u*T)); D = T, or random in
    [C, T] if `constrained`. Rejects sets whose actual U > 1. Returns (tasks, actual_U).
    Tasks sorted by period (ties by generation order); priority = index."""
    if n < 1:
        raise ValueError("n >= 1")
    rnd = random.Random(seed)
    lo, hi = period_range
    for _ in range(max_tries):
        us = _uunifast(n, u_target, rnd)
        raw = []
        for u in us:
            T = rnd.randint(lo, hi)
            raw.append([T, min(T, max(1, round(u * T))), 0, rnd.randint(0, T - 1)])
        # rounding with C >= 1 pushes U up for short periods; nudge C by +-1 toward the target
        while True:
            cur = sum(r[1] / r[0] for r in raw)
            best, best_gap = None, abs(cur - u_target)
            for r in raw:
                for dc in (-1, 1):
                    if 1 <= r[1] + dc <= r[0]:
                        gap = abs(cur + dc / r[0] - u_target)
                        if gap < best_gap - 1e-12:
                            best, best_gap = (r, dc), gap
            if best is None:
                break
            best[0][1] += best[1]
        for r in raw:
            r[2] = rnd.randint(r[1], r[0]) if constrained else r[0]
        raw = [tuple(r) for r in raw]
        order = sorted(range(n), key=lambda i: (raw[i][0], i))
        tasks = [Task(C=raw[i][1], T=raw[i][0], D=raw[i][2], offset=raw[i][3], priority=p)
                 for p, i in enumerate(order)]
        if utilisation_exact(tasks) <= 1:
            return tasks, float(utilisation(tasks))
    raise RuntimeError("no feasible set found; lower u_target")


def generate_person1_style(seed: int):
    """Fakhiha's distribution (idle_bound_check.py rand_taskset): 2-4 tasks, periods from
    PERSON1_PERIODS, C in [1,T], D in [C,T], random offsets, U <= 1, priority = index
    (no sorting). Returns (tasks, U)."""
    rnd = random.Random(seed)
    n = rnd.randint(2, 4)
    while True:
        Ts = [rnd.choice(PERSON1_PERIODS) for _ in range(n)]
        Cs = [rnd.randint(1, T) for T in Ts]
        if sum(Fraction(c, t) for c, t in zip(Cs, Ts)) <= 1:
            break
    Ds = [rnd.randint(c, t) for c, t in zip(Cs, Ts)]
    offs = [rnd.randint(0, t - 1) for t in Ts]
    tasks = [Task(C=c, T=t, D=d, offset=o, priority=i)
             for i, (c, t, d, o) in enumerate(zip(Cs, Ts, Ds, offs))]
    return tasks, float(utilisation(tasks))
