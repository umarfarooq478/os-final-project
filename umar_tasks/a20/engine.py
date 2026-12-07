"""Unit-tick single-core fixed-priority preemptive engine, job-continue (plan task C2).

A late job keeps running to completion; its outcome is 'X' if finish > release + D else 'M'.
Priority is a function `priority(job, state) -> sortable key` (smaller = more urgent) so that
dynamic priorities (mechanism PM2) can be plugged in. Default: task index (task 0 highest).
Jobs of one task always run in release order (only the oldest pending job of a task competes).
"""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Callable, Optional, Sequence

from .tasks import Task


@dataclass
class Job:
    task: int
    index: int
    release: int
    deadline: int          # absolute
    exec_time: int
    remaining: int
    finish: Optional[int] = None

    @property
    def outcome(self) -> Optional[str]:
        if self.finish is None:
            return None
        return "M" if self.finish <= self.deadline else "X"

    @property
    def response(self) -> Optional[int]:
        return None if self.finish is None else self.finish - self.release


@dataclass
class State:
    """What a priority function may look at."""
    time: int
    tasks: Sequence[Task]
    pending: list          # list per task of pending Job (release order)
    outcomes: list         # list per task of outcome strings so far (finished jobs, release order)


@dataclass
class Run:
    tasks: Sequence[Task]
    horizon: int
    jobs: list                      # every released job (finished or not), release order per task
    carry: list = field(default_factory=list)       # carry[t] = work left from ticks < t, before releases of t
    pending_at: list = field(default_factory=list)  # pending work at t after releases of t, before running
    ran: list = field(default_factory=list)         # task index running in tick t, or None

    def outcomes(self, task: int) -> str:
        """Outcome string of task's finished jobs in release order."""
        js = sorted((j for j in self.jobs if j.task == task and j.finish is not None), key=lambda j: j.index)
        return "".join(j.outcome for j in js)

    def idle_instants(self) -> list:
        """Theory definition: ticks t where carried-over work is 0 before releases of t."""
        return [t for t in range(self.horizon) if self.carry[t] == 0]

    def idle_ticks_strict(self) -> list:
        """Her notion: nothing pending and nothing released at t (the processor idles)."""
        return [t for t in range(self.horizon) if self.ran[t] is None]

    def max_response(self, task: int) -> int:
        return max(j.response for j in self.jobs if j.task == task and j.finish is not None)


def default_priority(job: Job, state: State):
    return job.task


def simulate(tasks: Sequence[Task], horizon: int,
             priority: Callable[[Job, State], object] = default_priority,
             exec_time: Optional[Callable[[int, int, int], int]] = None) -> Run:
    """exec_time(task, job_index, release) -> ticks of work (default: the task's C, exact WCET)."""
    n = len(tasks)
    pending = [[] for _ in range(n)]
    outcomes = [[] for _ in range(n)]
    nxt = [t.offset for t in tasks]
    cnt = [0] * n
    run = Run(tasks, horizon, [])
    work_left = 0
    for t in range(horizon):
        run.carry.append(work_left)
        for i, tk in enumerate(tasks):
            while nxt[i] == t:
                e = tk.C if exec_time is None else exec_time(i, cnt[i], t)
                if e < 1:
                    raise ValueError("execution time must be >= 1")
                job = Job(i, cnt[i], t, t + tk.D, e, e)
                pending[i].append(job)
                run.jobs.append(job)
                cnt[i] += 1
                nxt[i] += tk.T
        run.pending_at.append(sum(j.remaining for p in pending for j in p))
        heads = [p[0] for p in pending if p]
        if not heads:
            run.ran.append(None)
            work_left = 0
            continue
        st = State(t, tasks, pending, outcomes)
        job = min(heads, key=lambda j: (priority(j, st), j.task))
        job.remaining -= 1
        run.ran.append(job.task)
        work_left = run.pending_at[-1] - 1
        if job.remaining == 0:
            job.finish = t + 1
            pending[job.task].pop(0)
            outcomes[job.task].append(job.outcome)
    return run
