"""Window checker and scenario builder (plan task C4)."""
from __future__ import annotations
import random
from dataclasses import dataclass, field
from typing import Optional, Sequence

from .contract import Contract, satisfies
from .engine import simulate
from .execmodels import ExactWCET, inject_overload
from .history import History
from .tasks import Task, hyperperiod


def violations(outcomes: str, contract: Contract, start_index: int = 0) -> list[int]:
    """Indices j (0-based, j >= k-1 and j >= start_index) of windows ending at j that hold
    more than `a` misses."""
    k = contract.k
    return [j for j in range(max(k - 1, start_index), len(outcomes))
            if outcomes[j - k + 1:j + 1].count("X") > contract.a]


@dataclass
class Scenario:
    tasks: Sequence[Task]
    task_index: int
    old: Contract
    new: Contract
    seed: int
    history: str                  # outcomes before the switch, oldest first
    future: Optional[str]         # outcomes of the target after the switch point under the engine (None if override)
    switch_job: int               # index of the first job judged by the new contract
    overload: Optional[tuple] = None   # (task, t_lo, t_hi, extra)
    source: str = "simulated"     # or "override"
    release_times: Optional[list] = None   # release time of each target job (simulated only)
    idle_instants: Optional[frozenset] = None  # theory idle instants of the run (simulated only)


REASONS = ("old_violated", "too_short", "trivially_safe", "no_idle_switch")


def build_scenario(tasks: Sequence[Task], task_index: int, old: Contract, new: Contract, seed: int,
                   horizon: Optional[int] = None, history_override: Optional[str] = None,
                   future_override: Optional[str] = None):
    """Returns (Scenario, None) or (None, reason) with reason in REASONS.

    Simulated scenario: one random overload (random task, window, extra) is injected; the
    switch point is a random job index of the target task. The scenario is kept only if the
    history satisfies the old contract, has >= k'-1 outcomes and has an X in its last k'-1
    outcomes (otherwise the switch is trivially safe)."""
    if history_override is not None:
        h = history_override
        sc = Scenario(tasks, task_index, old, new, seed, h, future_override, len(h), None, "override")
        return _check(sc, h)
    rnd = random.Random(seed)
    hp = hyperperiod(tasks)
    horizon = horizon or max(60, 6 * hp)
    ot = rnd.randrange(len(tasks))
    lo = rnd.randint(0, horizon // 4)
    ov = (ot, lo, lo + rnd.randint(1, max(2, horizon // 6)), rnd.randint(1, 4))
    run = simulate(tasks, horizon, exec_time=inject_overload(ExactWCET(tasks), *ov))
    outs = run.outcomes(task_index)
    if len(outs) < 2:
        return None, "too_short"
    # Assumptions A3 and A5: the transient (overload) has ended and the switch request is made at an
    # idle instant, so every earlier job has finished and the history is fully known.
    rel_all = [j.release for j in sorted((j for j in run.jobs if j.task == task_index and j.finish is not None),
                                         key=lambda j: j.index)]
    idle = set(run.idle_instants())
    cand = [i for i in range(1, len(outs)) if rel_all[i] >= ov[2] and rel_all[i] in idle]
    if not cand:
        return None, "no_idle_switch"
    s = rnd.choice(cand)
    h = outs[:s]
    fut = future_override if future_override is not None else outs[s:]
    rel = [j.release for j in sorted((j for j in run.jobs if j.task == task_index and j.finish is not None),
                                     key=lambda j: j.index)]
    sc = Scenario(tasks, task_index, old, new, seed, h, fut, s, ov, "simulated",
                  rel, frozenset(run.idle_instants()))
    return _check(sc, h)


def _check(sc: Scenario, h: str):
    k2 = sc.new.k
    if len(h) < k2 - 1:
        return None, "too_short"
    if len(h) >= sc.old.k and not satisfies(h, sc.old):
        return None, "old_violated"
    if History(h).misses_last(k2 - 1) == 0:
        return None, "trivially_safe"
    return sc, None


def count_rejections(tasks_for_seed, old: Contract, new: Contract, seeds, task_index: int = 0):
    """tasks_for_seed(seed) -> task list. Returns (kept scenarios, {reason: count})."""
    kept, rej = [], {r: 0 for r in REASONS}
    for sd in seeds:
        sc, why = build_scenario(tasks_for_seed(sd), task_index, old, new, sd)
        if sc is None:
            rej[why] += 1
        else:
            kept.append(sc)
    return kept, rej
