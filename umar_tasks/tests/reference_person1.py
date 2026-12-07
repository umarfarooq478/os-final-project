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


# --- verbatim from reference/person1_checks/idle_bound_check.py (Fakhiha Rameen) ---
def simulate(tasks, offs, horizon, overload=None, start_pending=None):
    """Unit-tick fixed-priority preemptive, job-continue. tasks=[(C,D,T)] index 0 = highest priority.
    offs[j] = first release time of task j. overload=(task, t_lo, t_hi, extra): jobs of task released in [t_lo,t_hi) run C+extra.
    Returns per-task outcome lists (job index -> 'M'/'X', only for jobs finished), per-tick pending work, idle ticks, states function."""
    n=len(tasks)
    pend=[[] for _ in range(n)]   # list of [release, remaining, deadline_abs, idx]
    nxt=list(offs); cnt=[0]*n
    out=[[] for _ in range(n)]
    W=[]; idle=[]; states={}
    for t in range(horizon):
        for j,(C,D,T) in enumerate(tasks):
            while nxt[j]==t:
                e=C
                if overload and overload[0]==j and overload[1]<=t<overload[2]: e=C+overload[3]
                pend[j].append([t,e,t+D,cnt[j]]); cnt[j]+=1; nxt[j]+=T
        states[t]=tuple(tuple((r-t,rem) for r,rem,_,_ in pend[j]) for j in range(n))
        W.append(sum(rem for j in range(n) for _,rem,_,_ in pend[j]))
        run=None
        for j in range(n):
            if pend[j]: run=j;break
        idle.append(run is None)
        if run is not None:
            job=pend[run][0]; job[1]-=1
            if job[1]==0:
                out[run].append((job[3], 'M' if t+1<=job[2] else 'X'))
                pend[run].pop(0)
    res=[ [o for _,o in sorted(lst)] for lst in out]
    return res,W,idle,states

