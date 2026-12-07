"""Five history representations (Guide 2 sec 3.1). Each maps a full outcome string to the
small state the representation would keep; `decide_*` answer safety from that state ONLY.
Tests (tests/test_B3_representations.py) compare them with the B2 closed forms.
"""
from __future__ import annotations
from .history import History, safe_optimistic, safe_robust


# 1. Bitmask of last `width` outcomes ------------------------------------------------
def bitmask_state(h: str, width: int) -> str:
    return h[-width:] if width > 0 else ""

def decide_from_bitmask(state: str, a2: int, k2: int, rule: str) -> bool:
    # needs width >= k'-1 (optimistic) / >= k'-max(a',1) (robust); both <= k'-1
    if rule == "optimistic":
        return state[len(state) - (k2 - 1):].count("X") <= a2 if k2 > 1 else True
    return state[len(state) - (k2 - max(a2, 1)):].count("X") == 0


# 2. Miss counter + ring buffer: same information as the bitmask (counter is derived) --
def ring_state(h: str, width: int) -> tuple[str, int]:
    buf = h[-width:]
    return buf, buf.count("X")


# 3. DBP distance for ONE contract (a,k): fewest consecutive future misses that break it
def dbp_distance(h: str, a: int, k: int) -> int:
    hh = History(h)
    for j in range(1, k + 1):
        if hh.misses_last(min(k - j, len(h))) + j > a:
            return j
    return k + 1


# 4. Job-class index: consecutive met jobs at the end, capped -------------------------
def job_class(h: str, cap: int) -> int:
    return min(History(h).trailing_met(), cap)


# 5. Jobs since last miss: same as 4 with no cap (one counter) ------------------------
def since_last_miss(h: str) -> int:
    return History(h).trailing_met()


def decide_robust_from_counter(rho: int, a2: int, k2: int) -> bool:
    """Robust rule from a trailing-met counter alone (works for every a' >= 0)."""
    return rho >= k2 - max(a2, 1)
