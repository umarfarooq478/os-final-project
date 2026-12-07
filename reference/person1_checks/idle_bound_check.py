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


random.seed(11)
bad=0;n=0;worst=0
for _ in range(1200):
    tasks,offs=rand_taskset()
    u=U(tasks)
    if u>=1-1e-12: continue
    j=random.randrange(len(tasks)); X=random.randint(5,40)
    ov=(j,0,X,random.randint(1,4))
    _,W0,_,_=simulate(tasks,offs,X+1,overload=ov)
    S=sum(c for c,_,_ in tasks)
    bound=(W0[X]+S)/(1-u)
    hor=X+int(2*bound)+60
    res,W,idle,_=simulate(tasks,offs,hor,overload=ov)
    first=next((t for t in range(X,hor) if W[t]==0),None)
    n+=1
    if first is None or first-X>bound+1e-9: bad+=1
    else: worst=max(worst,(first-X)/bound)
print('Lemma 4 (U<1) cases',n,'violations of the idle-time bound',bad,'worst ratio actual/bound',round(worst,3))
