"""Direct tests of Person 1's Lemmas 2-4 on my own engine (task F4). Run: python3 -m a20.lemma_checks
Writes ../Results/lemma_checks.txt if that folder exists, else results/lemma_checks.txt.

Lemma 3 (bounded backlog): with U <= 1 the pending work (after the releases of the tick) never exceeds the sum of WCETs.
Lemma 2 (fresh start): after a transient overload, from a tick where no work is carried over (theory idle instant)
    the run behaves exactly like a fresh start with the residual offsets: same finish times for every later job.
Lemma 4 (idle bound): with U < 1, if the overload jobs are released in [0, X) then some tick t >= X has no carried-over
    work within (W(X) + sum C) / (1 - U) ticks of X, where W(X) is the pending work at X.
    Both the theory instant (carry = 0 before the releases of t) and Person 1's stricter tick (nothing pending after the
    releases of t) are tested.
"""
import os
import random
from .engine import simulate
from .execmodels import ExactWCET, inject_overload
from .tasks import Task, hyperperiod, utilisation_exact

PER = [2, 3, 4, 5, 6, 8, 10, 12, 24]


def rand_set(rnd, strict_below_one=False):
    while True:
        n = rnd.randint(2, 4)
        Ts = [rnd.choice(PER) for _ in range(n)]
        Cs = [rnd.randint(1, T) for T in Ts]
        ts = [Task(c, T, rnd.randint(c, T), rnd.randrange(T), i) for i, (c, T) in enumerate(zip(Cs, Ts))]
        u = utilisation_exact(ts)
        if u <= 1 and (not strict_below_one or u < 1):
            return ts


def lemma3(n_sets=800, seed=3):
    rnd = random.Random(seed)
    bad = u1 = 0
    worst = 0.0
    for _ in range(n_sets):
        ts = rand_set(rnd)
        if utilisation_exact(ts) == 1:
            u1 += 1
        run = simulate(ts, 30 * hyperperiod(ts))
        s = sum(t.C for t in ts)
        m = max(run.pending_at)
        worst = max(worst, m / s)
        bad += m > s
    return n_sets, u1, bad, worst


def residual(ts, t0):
    out = []
    for t in ts:
        nr = t.offset
        while nr < t0:
            nr += t.T
        out.append(Task(t.C, t.T, t.D, nr - t0, t.priority))
    return out


def lemma2(n_sets=800, seed=5):
    rnd = random.Random(seed)
    tested = bad = 0
    for _ in range(n_sets):
        ts = rand_set(rnd)
        j = rnd.randrange(len(ts))
        ov = (j, 0, rnd.randint(5, 40), rnd.randint(1, 4))
        hz = 400
        run = simulate(ts, hz, exec_time=inject_overload(ExactWCET(ts), *ov))
        cand = [t for t in run.idle_instants() if ov[2] <= t < hz - 150]
        if not cand:
            continue
        t0 = cand[0]
        tested += 1
        fresh = simulate(residual(ts, t0), hz - t0)
        for i, t in enumerate(ts):
            a = {x.release - t0: x.finish - t0 for x in run.jobs if x.task == i and x.release >= t0 and x.finish is not None}
            b = {x.release: x.finish for x in fresh.jobs if x.task == i and x.finish is not None}
            common = [r for r in a if r in b and r < hz - t0 - 100]
            if any(a[r] != b[r] for r in common) or not common:
                bad += 1
                break
    return tested, bad


def lemma4(n_sets=1200, seed=11):
    rnd = random.Random(seed)
    n = bad_theory = bad_strict = 0
    worst_t = worst_s = 0.0
    for _ in range(n_sets):
        ts = rand_set(rnd, strict_below_one=True)
        u = float(utilisation_exact(ts))
        j = rnd.randrange(len(ts))
        X = rnd.randint(5, 40)
        ov = (j, 0, X, rnd.randint(1, 4))
        short = simulate(ts, X + 1, exec_time=inject_overload(ExactWCET(ts), *ov))
        bound = (short.pending_at[X] + sum(t.C for t in ts)) / (1 - u)
        hz = X + int(2 * bound) + 60
        run = simulate(ts, hz, exec_time=inject_overload(ExactWCET(ts), *ov))
        th = next((t for t in range(X, hz) if run.carry[t] == 0), None)
        st = next((t for t in range(X, hz) if run.pending_at[t] == 0), None)
        n += 1
        if th is None or th - X > bound + 1e-9:
            bad_theory += 1
        else:
            worst_t = max(worst_t, (th - X) / bound)
        if st is None or st - X > bound + 1e-9:
            bad_strict += 1
        else:
            worst_s = max(worst_s, (st - X) / bound)
    return n, bad_theory, bad_strict, worst_t, worst_s


def main():
    a = lemma3()
    b = lemma2()
    c = lemma4()
    L = [f"Lemma 3 (backlog <= sum C, U <= 1): {a[0]} random sets ({a[1]} with U = 1), violations {a[2]}, largest pending/sumC {a[3]:.3f}",
         f"Lemma 2 (fresh start after a transient, from a theory idle instant): {b[0]} runs tested, mismatches {b[1]}",
         f"Lemma 4 (idle bound, U < 1): {c[0]} cases; theory idle instant: violations {c[1]}, worst actual/bound {c[3]:.3f}; "
         f"Person 1's strict idle tick: violations {c[2]}, worst actual/bound {c[4]:.3f}"]
    txt = "\n".join(L)
    print(txt)
    out = "../Results" if os.path.isdir("../Results") else "results"
    open(os.path.join(out, "lemma_checks.txt"), "w").write(txt + "\n")


if __name__ == "__main__":
    main()
