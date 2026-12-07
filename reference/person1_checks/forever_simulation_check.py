import random, math
from functools import reduce
random.seed(7)
def lcm(a,b): return a*b//math.gcd(a,b)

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

def rand_taskset():
    n=random.randint(2,4)
    Ts=[random.choice([4,6,8,12,3,2,24,5,10]) for _ in range(n)]
    while True:
        Cs=[random.randint(1,max(1,T-0)) for T in Ts]
        U=sum(c/t for c,t in zip(Cs,Ts))
        if U<=1+1e-12: break
        Ts=[random.choice([4,6,8,12,3,2,24,5,10]) for _ in range(n)]
    # try to push utilisation close to / equal to 1 sometimes
    tasks=[(c,random.randint(c,t),t) for c,t in zip(Cs,Ts)]
    offs=[random.randint(0,t-1) for t in Ts]
    return tasks,offs

def U(tasks): return sum(c/t for c,_,t in tasks)

stats=dict(sets=0,lemma3_bad=0,periodic_bad=0,finite_bad=0,maxn=0,u1=0)
for trial in range(600):
    tasks,offs=rand_taskset()
    # Lemma 5: pending work <= sum C
    H=reduce(lcm,[t for *_,t in tasks])
    res,W,idle,states=simulate(tasks,offs,H*40)
    stats['sets']+=1
    if abs(U(tasks)-1)<1e-12: stats['u1']+=1
    if max(W)>sum(c for c,_,_ in tasks): stats['lemma3_bad']+=1
    # Theorem 4: state at multiples of H repeats; outcomes periodic afterwards
    seen={}
    n0=p=None
    for n in range(0,40):
        s=states[n*H]
        if s in seen: n0=seen[s]; p=n-n0; break
        seen[s]=n
    if n0 is None: stats['periodic_bad']+=1; continue
    stats['maxn']=max(stats['maxn'],n0+p)
    # outcomes of each task: jobs released at or after n0*H
    for i,(C,D,T) in enumerate(tasks):
        k0=max(0,-(-(n0*H-offs[i])//T))
        r=p*H//T
        o=res[i]
        # jobs finished only; use those released well before horizon end
        lim=len(o)-r-1
        for idx in range(k0,lim):
            if o[idx]!=o[idx+r]: stats['periodic_bad']+=1;break
        # Corollary: finite window check == long-run window check, random contracts
        for _ in range(3):
            kk=random.randint(2,7); aa=random.randint(0,kk-1)
            L=len(o)-2
            longrun=all(o[u:u+kk].count('X')<=aa for u in range(0,L-kk+1)) if L>=kk else True
            fin_end=k0+r+kk-2
            if fin_end+1>len(o): continue
            finite=all(o[u:u+kk].count('X')<=aa for u in range(0,k0+r))
            stats['contracts_satisfied' if longrun else 'contracts_violated']=stats.get('contracts_satisfied' if longrun else 'contracts_violated',0)+1
            if longrun!=finite: stats['finite_bad']+=1
print({k:v for k,v in stats.items()})
# Lemma 4 reduction: transient overload, then first idle tick t_s; compare to fresh start with residual offsets
bad=0;tested=0
for trial in range(600):
    tasks,offs=rand_taskset()
    n=len(tasks); j=random.randrange(n)
    ov=(j,0,random.randint(5,40),random.randint(1,4))
    horizon=400
    res,W,idle,states=simulate(tasks,offs,horizon,overload=ov)
    # first idle tick after the overload window ended
    cand=[t for t in range(ov[2]+1,horizon-150) if idle[t] and W[t]==0]
    if not cand: continue
    ts=cand[0]; tested+=1
    # residual offsets
    roffs=[]
    for k,(C,D,T) in enumerate(tasks):
        nr=offs[k]
        while nr<ts: nr+=T
        roffs.append(nr-ts)
    # fresh run
    fres,fW,fidle,_=simulate(tasks,roffs,horizon-ts)
    # per-task outcomes of jobs released >= ts, in the original run
    ores,_,_,_=simulate(tasks,offs,horizon,overload=ov)
    for k,(C,D,T) in enumerate(tasks):
        first=0
        while offs[k]+first*T<ts: first+=1
        a=ores[k][first:]; b=fres[k]
        m=min(len(a),len(b))-2
        if m>0 and a[:m]!=b[:m]: bad+=1;break
print('reduction tested',tested,'bad',bad)
