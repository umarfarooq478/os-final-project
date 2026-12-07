"""Baseline switch policies and the oracle (plan task C5).

A scenario gives the true history h (before the switch point s) and the true future outcome
stream f of the target task under plain fixed priority (exact WCETs). seq = h + f.
A policy returns a Result: commit job index c >= s, delay d = c - s, the number of
violations (windows ending >= c that break the new contract on the TRUE sequence), and,
for simulated scenarios, wait_for_idle (ticks from the commit job's release to the next idle instant).

The formula policies run ONLINE: at every job c >= s they look at the true history seq[:c]
and commit at the first c where their condition holds. With future outcomes all M this equals
the static closed forms d_opt / d_rob (the tests check that).
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import Optional

from .contract import stricter_than
from .history import History, safe_optimistic, safe_robust
from .scenarios import Scenario

ORACLE_MARGIN = 3  # outcomes (in units of k') that must remain after an oracle commit
PAD = 4  # future padded with M up to PAD * k' outcomes for override scenarios


@dataclass
class Result:
    policy: str
    commit: Optional[int]
    delay: Optional[int]
    violations: Optional[int] = None
    opt_assumption_held: Optional[bool] = None
    wait_for_idle: Optional[int] = None
    crossing_violations: Optional[int] = None
    skipped: Optional[str] = None


def sequence(sc: Scenario) -> str:
    f = sc.future or ""
    if sc.source == "override":
        f = f + "M" * max(0, PAD * sc.new.k - len(f))
    return sc.history + f


def _windows_bad(seq: str, c: int, a2: int, k2: int, upto: Optional[int] = None) -> list[int]:
    """End indices j >= c (and < upto) whose window of k' outcomes has more than a' misses.
    Windows are taken on the true sequence (needs j >= k'-1)."""
    end = len(seq) if upto is None else upto
    return [j for j in range(max(c, k2 - 1), end) if seq[j - k2 + 1:j + 1].count("X") > a2]


def _idle_wait(sc: Scenario, c: int) -> Optional[int]:
    if sc.release_times is None or c >= len(sc.release_times):
        return None
    t = sc.release_times[c]
    later = [x for x in sc.idle_instants if x >= t]
    return (min(later) - t) if later else None


def _finish(sc: Scenario, name: str, c: Optional[int]) -> Result:
    if c is None:
        return Result(name, None, None)
    a2, k2 = sc.new.a, sc.new.k
    seq = sequence(sc)
    bad = _windows_bad(seq, c, a2, k2)
    cross = [j for j in bad if j <= c + k2 - 2]
    held = None
    if len(seq) >= c + k2 - 1:
        held = "X" not in seq[c:c + k2 - 1]
    return Result(name, c, c - sc.switch_job, len(bad), held, _idle_wait(sc, c), len(cross))


def _first_c(sc: Scenario, pred) -> Optional[int]:
    seq = sequence(sc)
    for c in range(sc.switch_job, len(seq) - sc.new.k + 1):
        if pred(seq[:c]):
            return c
    return None


def applicable(sc: Scenario) -> bool:
    """D4: requests that do not tighten the contract are skipped."""
    return stricter_than(sc.new, sc.old)


def reset_history(sc: Scenario) -> Result:
    return _finish(sc, "reset_history", sc.switch_job)


def wait_k(sc: Scenario) -> Result:
    return _finish(sc, "wait_k", sc.switch_job + sc.new.k)


def formula_opt(sc: Scenario) -> Result:
    a2, k2 = sc.new.a, sc.new.k
    return _finish(sc, "formula_opt", _first_c(sc, lambda h: safe_optimistic(h, a2, k2)))


def formula_rob(sc: Scenario) -> Result:
    a2, k2 = sc.new.a, sc.new.k
    return _finish(sc, "formula_rob", _first_c(sc, lambda h: safe_robust(h, a2, k2)))


def oracle(sc: Scenario) -> Result:
    """Earliest commit job index c >= s such that EVERY window ending >= c on the true sequence
    satisfies the new contract (exact earliest safe switch; job indices only, idle wait is reported)."""
    a2, k2 = sc.new.a, sc.new.k
    seq = sequence(sc)
    # Windows ending >= c are checked up to the end of the stream. A commit too close to the end
    # would pass only because few windows are left, so we require ORACLE_MARGIN * k' outcomes after c.
    for c in range(sc.switch_job, len(seq) - ORACLE_MARGIN * k2 + 1):
        if not _windows_bad(seq, c, a2, k2):
            return _finish(sc, "oracle", c)
    # no safe commit point inside the available stream: say why
    f = sc.future or ""
    own_bad = len(f) >= k2 and any(f[j - k2 + 1:j + 1].count("X") > a2 for j in range(k2 - 1, len(f)))
    why = "future_violates_new" if own_bad else "future_too_short"
    return Result("oracle", None, None, skipped=why)


POLICIES = (reset_history, wait_k, formula_opt, formula_rob, oracle)


def run_all(sc: Scenario) -> dict:
    if not applicable(sc):
        return {"skipped": "not_tightening"}
    return {f.__name__: f(sc) for f in POLICIES}
