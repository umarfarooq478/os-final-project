"""Preparation mechanism (plan task PM2; design in docs/mechanism.md, defaults D5, D6).

The mechanism is a stateful priority function for `engine.simulate`. For one target task it
handles one switch request (old -> new contract) issued at job index `request_job`:

  at each job c >= request_job of the target (decided once, at its release):
    * commit only if every earlier target job has finished and the instant is an idle instant (A5);
    * commit mode "robust"              if the robust condition holds on the true history;
    * commit mode "optimistic-guaranteed" if the optimistic condition holds AND a look-ahead replay
      (exact WCET / known execution times, no further boosts) shows the next k'-1 target jobs meet;
    * if the robust condition holds but the instant is not idle: wait (no boost needed);
    * otherwise keep PREPARING (this includes "optimistic holds but not idle / look-ahead fails"): boost job c (priority above all normal jobs) if the admission
      guard passes (the look-ahead replay with the boost makes no other task break its contract
      more often than the replay without it).
After commit no more boosts.

Look-ahead = deterministic replay of the whole run from tick 0 with the decisions taken so far
(exact only if execution times are known / equal to the model given).
"""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Callable, Optional

from .contract import Contract
from .engine import simulate, State, Job
from .history import History, safe_optimistic, safe_robust, d_opt, d_rob
from .scenarios import violations
from .tasks import Task, hyperperiod


@dataclass
class MechResult:
    committed: bool
    commit_job: Optional[int]
    delay: Optional[int]              # commit_job - request_job (jobs; includes any wait for an idle instant)
    mode: Optional[str]
    t_request: int
    t_commit: Optional[int]
    ready_job: Optional[int]          # first job where a commit condition held (ignoring idleness)
    idle_wait_jobs: Optional[int]     # commit_job - ready_job
    boosted: list
    refused: list                     # boosts refused by the guard
    log: list
    others_hurt: list                 # (task, job) of OTHER tasks that missed with the mechanism but not without
    ops: int
    replays: int
    target_outcomes: str
    crossing_violations: Optional[int]
    all_violations_after_commit: Optional[int]
    first_k1_met: Optional[bool]
    d_opt: Optional[int] = None
    d_rob: Optional[int] = None
    others_violations: int = 0        # windows of OTHER tasks breaking their contracts, with mechanism
    others_violations_base: int = 0   # same without mechanism (counterfactual)
    outcomes_all: dict = field(default_factory=dict)   # task -> outcome string of finished jobs (with mechanism)
    finish_all: dict = field(default_factory=dict)     # task -> list of finish times in job order


class Mechanism:
    def __init__(self, tasks, target: int, old: Contract, new: Contract, exec_time,
                 request_job: int, others: Optional[dict] = None, guard: bool = True,
                 use_optimistic: bool = True):
        self.tasks, self.target, self.old, self.new = tasks, target, old, new
        self.exec_time, self.request_job = exec_time, request_job
        self.others = others or {}
        self.guard, self.use_optimistic = guard, use_optimistic
        self.boost: set = set()
        self.decided: set = set()
        self.committed = False
        self.commit_job = None
        self.mode = None
        self.t_commit = None
        self.ready_job = None
        self.refused: list = []
        self.log: list = []
        self.ops = 0
        self.replays = 0
        self._t = -1
        hp = hyperperiod(tasks)
        self._span = 2 * hp + new.k * max(t.T for t in tasks)

    # ---- engine hook ----
    def priority(self, job: Job, state: State):
        self.ops += 1
        if state.time != self._t:
            self._t = state.time
            self._decide(state)
        return -1 if (job.task == self.target and job.index in self.boost) else job.task

    # ---- look-ahead ----
    def _replay(self, boost, t_now: int):
        self.replays += 1
        b = set(boost)
        return simulate(self.tasks, t_now + self._span,
                        priority=lambda j, s: -1 if (j.task == self.target and j.index in b) else j.task,
                        exec_time=self.exec_time)

    def _others_violations(self, run) -> int:
        return sum(len(violations(run.outcomes(j), c)) for j, c in self.others.items())

    def _admission_ok(self, c: int, t_now: int) -> bool:
        if not self.guard or not self.others:
            return True
        with_boost = self._others_violations(self._replay(self.boost | {c}, t_now))
        without = self._others_violations(self._replay(self.boost, t_now))
        return with_boost <= without

    def _guarantee_test(self, c: int, t_now: int) -> bool:
        run = self._replay(self.boost, t_now)
        outs = run.outcomes(self.target)
        k1 = self.new.k - 1
        return len(outs) >= c + k1 and outs[c:c + k1] == "M" * k1

    # ---- decisions ----
    def _decide(self, state: State) -> None:
        pend = state.pending[self.target]
        for job in list(pend):
            c = job.index
            if c in self.decided:
                continue
            self.decided.add(c)
            if c < self.request_job or self.committed:
                continue
            t = job.release
            hist = "".join(state.outcomes[self.target])
            complete = len(hist) == c
            carry = sum(j.remaining for p in state.pending for j in p if j.release < t)
            idle = carry == 0
            a2, k2 = self.new.a, self.new.k
            rob = complete and len(hist) >= k2 - 1 and safe_robust(hist, a2, k2)
            opt = complete and len(hist) >= k2 - 1 and safe_optimistic(hist, a2, k2)
            if (rob or opt) and self.ready_job is None:
                self.ready_job = c
            if rob and idle:
                self._commit(c, t, "robust")
            elif self.use_optimistic and opt and idle and self._guarantee_test(c, t):
                self._commit(c, t, "optimistic-guaranteed")
            elif rob:
                self.log.append(("wait", c, t, "robust condition holds, waiting for an idle instant"))
            else:
                urg = (a2 - History(hist).misses_last(k2 - 1)) if complete and len(hist) >= k2 - 1 else None
                if self._admission_ok(c, t):
                    self.boost.add(c)
                    self.log.append(("boost", c, t, urg))
                else:
                    self.refused.append(c)
                    self.log.append(("boost refused by guard", c, t, urg))

    def _commit(self, c: int, t: int, mode: str) -> None:
        self.committed, self.commit_job, self.mode, self.t_commit = True, c, mode, t
        self.log.append(("commit", c, t, mode))


def run_mechanism(tasks, target: int, old: Contract, new: Contract, request_job: int,
                  exec_time=None, others: Optional[dict] = None, guard: bool = True,
                  use_optimistic: bool = True, horizon: Optional[int] = None) -> MechResult:
    from .execmodels import ExactWCET
    exec_time = exec_time or ExactWCET(tasks)
    tk = tasks[target]
    t_req = tk.offset + tk.T * request_job
    m = Mechanism(tasks, target, old, new, exec_time, request_job, others, guard, use_optimistic)
    horizon = horizon or (t_req + m._span + 2 * new.k * tk.T)
    run = simulate(tasks, horizon, priority=m.priority, exec_time=exec_time)
    base = simulate(tasks, horizon, exec_time=exec_time)       # counterfactual: no mechanism
    hurt = []
    for j in run.jobs:
        if j.task == target or j.finish is None:
            continue
        b = next((x for x in base.jobs if x.task == j.task and x.index == j.index), None)
        if b is not None and b.finish is not None and b.outcome == "M" and j.outcome == "X":
            hurt.append((j.task, j.index))
    outs = run.outcomes(target)
    cv = av = fk = None
    hdr = (None, None)
    if m.committed:
        c = m.commit_job
        k2, a2 = new.k, new.a
        bad = [j for j in range(max(c, k2 - 1), len(outs)) if outs[j - k2 + 1:j + 1].count("X") > a2]
        av = len(bad)
        cv = len([j for j in bad if j <= c + k2 - 2])
        if len(outs) >= c + k2 - 1:
            fk = "X" not in outs[c:c + k2 - 1]
    hist_s = outs[:request_job]
    dopt = drob = None
    if len(hist_s) >= new.k - 1:
        dopt, drob = d_opt(hist_s, new.a, new.k), d_rob(hist_s, new.a, new.k)
    return MechResult(m.committed, m.commit_job, (m.commit_job - request_job) if m.committed else None,
                      m.mode, t_req, m.t_commit, m.ready_job,
                      (m.commit_job - m.ready_job) if (m.committed and m.ready_job is not None) else None,
                      sorted(m.boost), m.refused, m.log, hurt, m.ops, m.replays, outs, cv, av, fk, dopt, drob,
                      sum(len(violations(run.outcomes(j), c)) for j, c in m.others.items()),
                      sum(len(violations(base.outcomes(j), c)) for j, c in m.others.items()),
                      {i: run.outcomes(i) for i in range(len(tasks))},
                      {i: [j.finish for j in sorted((x for x in run.jobs if x.task == i), key=lambda x: x.index)] for i in range(len(tasks))})
