"""Execution-time models (plan task C3). Every model is a callable
    model(task_index, job_index, release) -> ticks (>= 1)
and plugs into `engine.simulate(..., exec_time=model)`. Models depend only on
(seed, task, job), never on call order, so replays are identical.
"""
from __future__ import annotations
import math
import random
from typing import Sequence

from .tasks import Task


class ExactWCET:
    """Every job takes exactly C (main results, decision D3)."""
    def __init__(self, tasks: Sequence[Task]):
        self.tasks = tasks

    def __call__(self, task: int, job: int, release: int) -> int:
        return self.tasks[task].C


class RandomBelowWCET:
    """Uniform integer in [ceil(low_frac*C), C]; with probability p_overrun take
    C + ceil(overrun_frac*C) instead. p_overrun = 0 keeps every time <= WCET (E4a);
    p_overrun > 0 breaks the WCET definition and is only a stress test (E4b)."""
    def __init__(self, tasks: Sequence[Task], seed: int, low_frac: float = 0.5,
                 p_overrun: float = 0.0, overrun_frac: float = 0.5):
        if not (0 < low_frac <= 1) or not (0 <= p_overrun <= 1) or overrun_frac < 0:
            raise ValueError("bad parameters")
        self.tasks, self.seed = tasks, seed
        self.low_frac, self.p_overrun, self.overrun_frac = low_frac, p_overrun, overrun_frac

    def __call__(self, task: int, job: int, release: int) -> int:
        C = self.tasks[task].C
        rnd = random.Random(f"{self.seed}/{task}/{job}")
        if self.p_overrun > 0 and rnd.random() < self.p_overrun:
            return C + math.ceil(self.overrun_frac * C)
        lo = max(1, math.ceil(self.low_frac * C))
        return rnd.randint(lo, C)


def inject_overload(base, task: int, t_lo: int, t_hi: int, extra: int):
    """Her overload semantics: jobs of `task` released in [t_lo, t_hi) take base time + extra.
    Can be stacked: inject_overload(inject_overload(m, ...), ...)."""
    if extra < 0 or t_lo > t_hi:
        raise ValueError("bad overload")

    def model(i: int, job: int, release: int) -> int:
        e = base(i, job, release)
        return e + extra if (i == task and t_lo <= release < t_hi) else e
    return model
