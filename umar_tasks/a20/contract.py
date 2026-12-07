"""Weakly-hard contracts (a, k) and the 'stricter than' relation.

A contract c = (a, k), 0 <= a < k, says: every window of k consecutive outcomes
contains at most a misses (Bernat's "meets any n in m" with n = k - a, m = k).
Outcomes are 'M' (met) and 'X' (missed).

Sources: ../../docs/person1/A20_Definitions_Sheet_Person_1.pdf, Sections 1-2;
Bernat, Burns, Llamosi 1999 report, Def. 10 and Thm. 5 (as quoted there).
"""
from __future__ import annotations

import itertools
from dataclasses import dataclass
from math import ceil


class UndefinedSatisfaction(ValueError):
    """Satisfaction is undefined for a sequence shorter than the window (Definitions Sheet, Sec. 1)."""


@dataclass(frozen=True)
class Contract:
    a: int  # maximum number of misses in any window
    k: int  # window length

    def __post_init__(self):
        if not (0 <= self.a < self.k):
            raise ValueError(f"contract needs 0 <= a < k, got a={self.a}, k={self.k}")

    @property
    def n(self) -> int:
        """Minimum number of met jobs in any window (Bernat's n; m is k)."""
        return self.k - self.a

    def __str__(self) -> str:
        return f"({self.a},{self.k})"


def _check_outcomes(seq: str) -> None:
    bad = set(seq) - {"M", "X"}
    if bad:
        raise ValueError(f"outcomes must be 'M' or 'X', found {sorted(bad)}")


def window_miss_counts(seq: str, k: int) -> list[int]:
    """Number of misses in every full window of length k (window i = seq[i:i+k])."""
    _check_outcomes(seq)
    return [seq[i:i + k].count("X") for i in range(len(seq) - k + 1)]


def satisfies(seq: str, c: Contract) -> bool:
    """True iff every window of c.k consecutive outcomes has at most c.a misses.

    Raises UndefinedSatisfaction if len(seq) < c.k (no complete window exists).
    """
    _check_outcomes(seq)
    if len(seq) < c.k:
        raise UndefinedSatisfaction(f"sequence of length {len(seq)} has no window of length {c.k}")
    return all(x <= c.a for x in window_miss_counts(seq, c.k))


# ---------------------------------------------------------------------------
# "Stricter than"
# ---------------------------------------------------------------------------

def harder_formula(n: int, m: int, p: int, q: int) -> bool:
    """Bernat Thm. 5: (n of m) is harder than (p of q) iff
    p <= max(floor(q/m)*n, q + ceil(q/m)*(n-m)).
    (Formula as quoted in the Definitions Sheet; checked there against brute force.)"""
    return p <= max((q // m) * n, q + ceil(q / m) * (n - m))


def stricter_than(new: Contract, old: Contract) -> bool:
    """True iff every sequence satisfying `new` also satisfies `old` (new is stricter or equal).

    In "n of m" terms the harder constraint is `new`: n = new.k - new.a, m = new.k,
    and the weaker one is `old`: p = old.k - old.a, q = old.k.
    """
    return harder_formula(new.n, new.k, old.n, old.k)


def min_met_in_window(n: int, m: int, q: int) -> int:
    """Minimum number of met jobs in any q-window of a sequence obeying (n of m).

    Sequences are padded with m met jobs on both sides (same convention as Fakhiha's
    script). Dynamic programme over the last m outcomes, written independently of hers.
    Then (n of m) is harder than (p of q) iff p <= min_met_in_window(n, m, q).
    """
    mask = (1 << m) - 1
    ones = lambda x: x.bit_count()
    # state: last m outcomes as bits (1 = met); value: fewest met jobs used inside the q-word so far
    states = {mask: 0}  # the padding: m met jobs
    for _ in range(q):
        nxt: dict[int, int] = {}
        for st, cost in states.items():
            for b in (0, 1):
                w = ((st << 1) | b) & mask
                if ones(w) >= n:
                    c = cost + b
                    if w not in nxt or c < nxt[w]:
                        nxt[w] = c
        states = nxt
    best = None
    for st, cost in states.items():  # append m met jobs of padding, every window must still hold
        s, ok = st, True
        for _ in range(m):
            s = ((s << 1) | 1) & mask
            if ones(s) < n:
                ok = False
                break
        if ok and (best is None or cost < best):
            best = cost
    assert best is not None  # the all-met word always works
    return best


def stricter_than_bruteforce(new: Contract, old: Contract) -> bool:
    """Brute-force check of 'new is stricter than old' (independent of the formula).

    Reduction (our argument): a counterexample is a sequence satisfying `new` that has
    some window of length old.k with more than old.a misses. Every contiguous part of a
    sequence satisfying `new` also satisfies `new`, so it is enough to look at that one
    window alone (padded with met jobs, the convention of the formula check). So we
    enumerate all 2^old.k words of that length. The reduction itself is tested against
    `stricter_than_bruteforce_full` in tests/test_B1_contract.py.
    """
    pad = "M" * new.k
    for bits in itertools.product("MX", repeat=old.k):
        w = "".join(bits)
        if w.count("X") > old.a and satisfies(pad + w + pad, new):
            return False
    return True


def stricter_than_bruteforce_full(new: Contract, old: Contract, L: int) -> bool:
    """Enumerate ALL sequences of length L (no padding) and test new => old.

    Needs L >= max(new.k, old.k) so that both contracts are defined. Only a finite-length
    check: a counterexample longer than L would be missed. L >= old.k + 2*new.k is enough
    to find every counterexample (pad the offending window with met jobs).
    """
    if L < max(new.k, old.k):
        raise ValueError("L must be at least max(new.k, old.k)")
    for bits in itertools.product("MX", repeat=L):
        s = "".join(bits)
        if satisfies(s, new) and not satisfies(s, old):
            return False
    return True
