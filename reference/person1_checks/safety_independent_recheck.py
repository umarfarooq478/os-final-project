# Independent re-check, written differently from lemma_check.py:
# (1) Theorem 1 on RANDOM sets of futures (not just the two named assumptions)
# (2) Lemma 1 window formula against direct window counting
# (3) Theorem 2 delay formulas via direct search, incl. histories that satisfy a real old contract
import itertools, random
random.seed(1)
def X(w): return w.count('X')
def windows_ending_at_or_after_s(h, f, k):
    seq=h+f; s=len(h)
    return [seq[j-k+1:j+1] for j in range(s, len(seq)) if j-k+1>=0]
bad=0; checked=0
# (2) Lemma 1: crossing window t formula
for k in range(2,7):
  for hl in range(k-1,k+3):
    for h in map(''.join, itertools.product('MX',repeat=hl)):
      for f in map(''.join, itertools.product('MX',repeat=k)):
        seq=h+f; s=len(h)
        for t in range(0,k-1):
          j=s+t; direct=X(seq[j-k+1:j+1])
          formula=X(h[len(h)-(k-1-t):] if k-1-t>0 else '')+X(f[:t+1])
          checked+=1
          if direct!=formula: bad+=1
print('Lemma1 window-count cases',checked,'bad',bad)
# (1) Theorem 1 on random future-sets
bad=0; checked=0
for trial in range(4000):
    k=random.randint(2,6); a=random.randint(0,k-1)
    hl=random.randint(k-1,k+2); h=''.join(random.choice('MX') for _ in range(hl))
    L=k  # crossing windows only need first k-1 outcomes
    allf=[''.join(p) for p in itertools.product('MX',repeat=L)]
    A=random.sample(allf, random.randint(1,min(12,len(allf))))
    # ground truth: every window ending in [s, s+k-2] in h+f has <=a misses, for every f in A
    truth=all(X(w)<=a for f in A for w in windows_ending_at_or_after_s(h,f,k)[:k-1])
    mu=[max(X(f[:t+1]) for f in A) for t in range(k-1)]
    def m(r): return X(h[len(h)-r:]) if r>0 else 0
    thm=all(m(k-1-t)+mu[t]<=a for t in range(k-1))
    checked+=1
    if truth!=thm: bad+=1
print('Theorem1 random-set cases',checked,'bad',bad)
# (3) Theorem 2 with histories that satisfy an old contract (a_old,k_old), stricter new contract
def satisfies(w,a,k): return all(X(w[i:i+k])<=a for i in range(len(w)-k+1))
def rob_safe(h,a,k):
    F=[f for f in map(''.join,itertools.product('MX',repeat=2*k)) if satisfies(f,a,k)]
    return all(X(w)<=a for f in F for w in windows_ending_at_or_after_s(h,f,k)[:k-1])
bad=0; checked=0
for k in range(2,6):
  for a in range(0,k):
    for ko in range(2,7):
      for ao in range(0,ko):
        for hl in range(max(k-1,1),k+3):
          for h in map(''.join,itertools.product('MX',repeat=hl)):
            if not satisfies(h,ao,ko): continue
            checked+=1
            d=0
            while not rob_safe(h+'M'*d,a,k): d+=1
            rho=len(h)-len(h.rstrip('M'))
            if d!=max(0,k-max(a,1)-rho): bad+=1
print('Theorem2 d_rob cases (old-contract histories)',checked,'bad',bad)
