"""History of outcomes, transition-safety checks and delays.

Definitions follow ../../docs/person1/A20_Definitions_Sheet_Person_1.pdf, Sections 3-6:

* m_r(h)   = number of misses among the last r outcomes of the history h (m_0 = 0).
* switch point s = first job judged by the new contract c' = (a', k'); the history must
  have at least k'-1 outcomes (assumption A4).
* Lemma 1: the crossing window ending at job s+t (t = 0..k'-2) has exactly
  m_{k'-1-t}(h) + x_t misses, x_t = misses among the first t+1 new jobs.
* Theorem 1: safe under a set of allowed futures iff m_{k'-1-t}(h) + mu(t) <= a' for all t.
* Optimistic (first k'-1 new jobs meet): safe iff m_{k'-1}(h) <= a'.
* Robust (new jobs only obey c' among themselves): safe iff the last k' - max(a', 1)
  outcomes of h are all M.
* d_opt = min{d >= 0 : m_{k'-1-d}(h) <= a'};  d_rob = max(0, k' - max(a',1) - rho),
  rho = number of trailing M in h.  d = number of extra MET jobs run before switching.

Everything accepts either a History or a plain string such as "MXX" (oldest first).
"""
from __future__ import annotations

import itertools
from functools import lru_cache
from typing import Iterable, Sequence, Union

Outcomes = Union[str, "History"]


class History:
    """Outcome history stored as an integer bitmask (bit 0 = most recent outcome, 1 = miss).

    `maxlen` (optional) keeps only the most recent `maxlen` outcomes, which is all a
    transition needs: max(k, k') - 1 outcomes. Without it all outcomes are kept.
    """

    def __init__(self, outcomes: str = "", maxlen: int | None = None):
        if maxlen is not None and maxlen < 1:
            raise ValueError("maxlen must be >= 1")
        self.maxlen = maxlen
        self._bits = 0
        self._n = 0
        for o in outcomes:
            self.push(o)

    @classmethod
    def from_string(cls, s: str, maxlen: int | None = None) -> "History":
        return cls(s, maxlen)

    def push(self, outcome: str) -> None:
        if outcome not in ("M", "X"):
            raise ValueError(f"outcome must be 'M' or 'X', got {outcome!r}")
        self._bits = (self._bits << 1) | (1 if outcome == "X" else 0)
        self._n += 1
        if self.maxlen is not None and self._n > self.maxlen:
            self._bits &= (1 << self.maxlen) - 1
            self._n = self.maxlen

    def __len__(self) -> int:
        return self._n

    def misses_last(self, r: int) -> int:
        """m_r(h): misses among the last r outcomes (0 <= r <= len(h))."""
        if r < 0 or r > self._n:
            raise ValueError(f"r={r} outside 0..{self._n}")
        return (self._bits & ((1 << r) - 1)).bit_count()

    def trailing_met(self) -> int:
        """rho: number of consecutive M at the end of the history."""
        if self._bits == 0:
            return self._n
        return (self._bits & -self._bits).bit_length() - 1

    def as_string(self) -> str:
        return "".join("X" if (self._bits >> i) & 1 else "M" for i in range(self._n - 1, -1, -1))

    def copy(self) -> "History":
        h = History(maxlen=self.maxlen)
        h._bits, h._n = self._bits, self._n
        return h

    def __eq__(self, other) -> bool:
        return isinstance(other, History) and (self._bits, self._n) == (other._bits, other._n)

    def __hash__(self) -> int:
        return hash((self._bits, self._n))

    def __repr__(self) -> str:
        return f"History({self.as_string()!r})"


def _h(h: Outcomes) -> History:
    return h if isinstance(h, History) else History(h)


def _require(h: History, a2: int, k2: int) -> None:
    if not (0 <= a2 < k2):
        raise ValueError(f"new contract needs 0 <= a' < k', got ({a2},{k2})")
    if len(h) < k2 - 1:  # assumption A4
        raise ValueError(f"history has {len(h)} outcomes, need at least k'-1 = {k2 - 1} (assumption A4)")


# ---------------------------------------------------------------------------
# Closed forms
# ---------------------------------------------------------------------------

def safe_under_mu(h: Outcomes, a2: int, k2: int, mu: Sequence[int]) -> bool:
    """Theorem 1: safe iff m_{k'-1-t}(h) + mu[t] <= a' for every t = 0..k'-2.

    mu[t] = largest number of misses among the first t+1 new jobs over the allowed futures.
    """
    h = _h(h)
    _require(h, a2, k2)
    if len(mu) != k2 - 1:
        raise ValueError(f"mu needs k'-1 = {k2 - 1} entries, got {len(mu)}")
    return all(h.misses_last(k2 - 1 - t) + mu[t] <= a2 for t in range(k2 - 1))


def safe_optimistic(h: Outcomes, a2: int, k2: int) -> bool:
    """Corollary 1: first k'-1 new jobs all meet  =>  safe iff m_{k'-1}(h) <= a'.
    Also a NECESSARY condition under any assumption."""
    h = _h(h)
    _require(h, a2, k2)
    return h.misses_last(k2 - 1) <= a2


def safe_robust(h: Outcomes, a2: int, k2: int) -> bool:
    """Corollary 2: new jobs only obey (a', k') among themselves  =>  safe iff the last
    k' - max(a', 1) outcomes of h are all M."""
    h = _h(h)
    _require(h, a2, k2)
    return h.misses_last(k2 - max(a2, 1)) == 0


def d_opt(h: Outcomes, a2: int, k2: int) -> int:
    """Smallest number d of extra met jobs after which the optimistic condition holds."""
    h = _h(h)
    _require(h, a2, k2)
    for d in range(k2):
        if h.misses_last(k2 - 1 - d) <= a2:
            return d
    raise AssertionError("unreachable: m_0 = 0 <= a'")


def d_rob(h: Outcomes, a2: int, k2: int) -> int:
    """Smallest number d of extra met jobs after which the robust condition holds."""
    h = _h(h)
    _require(h, a2, k2)
    return max(0, k2 - max(a2, 1) - h.trailing_met())


# ---------------------------------------------------------------------------
# Brute force (enumerates futures; no closed form used)
# ---------------------------------------------------------------------------

def crossing_ok(history: str, future: str, a2: int, k2: int) -> bool:
    """True iff every crossing window (ending at s .. s+k'-2) of history+future has <= a' misses.
    Needs len(history) >= k'-1 and len(future) >= k'-1."""
    s = len(history)
    seq = history + future
    for t in range(k2 - 1):
        j = s + t
        if seq[j - k2 + 1:j + 1].count("X") > a2:
            return False
    return True


@lru_cache(maxsize=None)
def robust_future_prefixes(a2: int, k2: int) -> tuple[str, ...]:
    """Distinct first k'-1 outcomes of all futures (length 2k') in which every window of
    k' new jobs has at most a' misses. Theorem 1 only reads these k'-1 outcomes."""
    prefixes = set()
    for bits in itertools.product("MX", repeat=2 * k2):
        f = "".join(bits)
        if all(f[i:i + k2].count("X") <= a2 for i in range(k2 + 1)):
            prefixes.add(f[:k2 - 1])
    return tuple(sorted(prefixes))


def safe_bruteforce(h: str, a2: int, k2: int, assumption: str) -> bool:
    """Safety by enumeration. assumption is 'optimistic' or 'robust'."""
    if assumption == "optimistic":
        futures: Iterable[str] = ["M" * (k2 - 1)]
    elif assumption == "robust":
        futures = robust_future_prefixes(a2, k2)
    else:
        raise ValueError("assumption must be 'optimistic' or 'robust'")
    return all(crossing_ok(h, f, a2, k2) for f in futures)


def d_bruteforce(h: str, a2: int, k2: int, assumption: str) -> int:
    """Smallest d such that h + 'M'*d is safe, found by enumerating futures."""
    _require(History(h), a2, k2)
    for d in range(k2 + 1):
        if safe_bruteforce(h + "M" * d, a2, k2, assumption):
            return d
    raise AssertionError("no safe d found within k'+1 steps")
