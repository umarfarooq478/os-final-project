import itertools
def misses(w): return sum(1 for x in w if x=='X')
def cross_ok(h, fut, a, k):
    seq = h+fut; s=len(h)
    for j in range(s, len(seq)):          # window ending at index j (0-based), needs j>=k-1
        if j-k+1>=0 and misses(seq[j-k+1:j+1])>a: return False
    return True
def futures_robust(a,k,L):
    for f in itertools.product('MX',repeat=L):
        if all(misses(f[i:i+k])<=a for i in range(L-k+1)): yield ''.join(f)
def safe_opt(h,a,k): return cross_ok(h,'M'*(k-1),a,k)
def safe_rob(h,a,k,F): return all(cross_ok(h,f,a,k) for f in F)
def m_last(h,r): return misses(h[len(h)-r:]) if r>0 else 0
bad=0;n=0
for k in range(2,7):
  for a in range(0,k):
    F=list(futures_robust(a,k,2*k))
    for hl in range(k-1,k+3):
      for h in map(''.join,itertools.product('MX',repeat=hl)):
        n+=1
        # closed forms
        opt = m_last(h,k-1)<=a
        r = k-max(a,1)
        rob = m_last(h,r)==0
        if opt!=safe_opt(h,a,k): bad+=1;print('opt',h,a,k)
        if rob!=safe_rob(h,a,k,F): bad+=1;print('rob',h,a,k)
        # general mu(t): crossing windows t=0..k-2 : m_{k-1-t}+mu(t)<=a
        # delay closed forms
        def d_of(pred):
            d=0
            while not pred(h+'M'*d): d+=1
            return d
        dopt=d_of(lambda x: safe_opt(x,a,k)); dopt_f=next(d for d in range(k+1) if m_last(h,k-1-d)<=a) if True else 0
        # trailing M run
        rho=len(h)-len(h.rstrip('M'))
        drob=d_of(lambda x: safe_rob(x,a,k,F)); drob_f=max(0,r-rho)
        if dopt!=dopt_f: bad+=1;print('dopt',h,a,k,dopt,dopt_f)
        if drob!=drob_f: bad+=1;print('drob',h,a,k,drob,drob_f)
        if rob and not opt: bad+=1;print('sandwich',h,a,k)
print('cases',n,'mismatches',bad)
