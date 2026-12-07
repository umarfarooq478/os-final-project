"""Verbatim copies of function bodies from Fakhiha Rameen's scripts (Person 1), used only to
cross-check our own code. Source: ../../reference/person1_checks/ (originals are untouched).
Copying is done under the default of decision D9 (permission to be confirmed by Fakhiha).
Do not edit these functions.
"""
import math, sys
sys.setrecursionlimit(10000)

# ---- from thm5_theorem5_check.py (verbatim) --------------------------------------------------
def min_ones(n, m, q):
    """min #ones in a q-word w s.t. the 1-padded word (m ones | w | m ones) has every m-window with >= n ones."""
    best = [q+1]
    pad = [1]*m
    def dfs(w, ones):
        if ones >= best[0]: return
        if len(w) == q:
            seq = pad + w + pad
            if all(sum(seq[i:i+m]) >= n for i in range(len(seq)-m+1)):
                best[0] = ones
            return
        for b in (0, 1):
            w.append(b)
            seq = pad + w
            # prune: any complete window ending inside pad+w, padded on the right with ones, must still hold
            ok = True
            for end in range(len(seq)-1, max(len(seq)-m-1, m-2), -1):
                if end - m + 1 < 0: break
                win = seq[end-m+1:end+1]
                # remaining positions in this window beyond current end are none; window fully inside seq
                if sum(win) < n: ok = False; break
            if ok: dfs(w, ones + b)
            w.pop()
    dfs([], 0)
    return best[0]

def formula(n, m, p, q):                      # as read from the PostScript source
    return p <= max((q//m)*n, q + math.ceil(q/m)*(n-m))
