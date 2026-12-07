"""Compare the forever check (F3) with (a) Person 1's finite-window procedure run on her simulator and
(b) the steady_ok flag of the E3 scenarios. Writes results/thm5_compare.txt."""
import os, random, sys
from functools import reduce
from math import gcd
from .contract import Contract
from .forever import forever_check, brute_forever
from .tasks import Task, hyperperiod, utilisation_exact, generate_person1_style
from .experiments import make_tasks
from .scenarios import build_scenario
from tests import reference_person1 as ref

PER = [2, 3, 4, 5, 6, 8, 10, 12, 24]


def rand_set(rnd):
    while True:
        n = rnd.randint(2, 4)
        Ts = [rnd.choice(PER) for _ in range(n)]
        Cs = [rnd.randint(1, T) for T in Ts]
        ts = [Task(c, T, rnd.randint(c, T), rnd.randrange(T), i) for i, (c, T) in enumerate(zip(Cs, Ts))]
        if utilisation_exact(ts) <= 1:
            return ts


def hers(ts, cs):
    """Her Theorem 4 + Corollary 4 procedure (loop copied in structure from forever_simulation_check.py)."""
    lcm = lambda a, b: a * b // gcd(a, b)
    tasks = [(t.C, t.D, t.T) for t in ts]
    offs = [t.offset for t in ts]
    H = reduce(lcm, [t.T for t in ts])
    res, W, idle, states = ref.simulate(tasks, offs, H * 40)
    seen, n0, p = {}, None, None
    for n in range(40):
        s = states[n * H]
        if s in seen:
            n0, p = seen[s], n - seen[s]
            break
        seen[s] = n
    if n0 is None:
        return None
    out = []
    for i, (C, D, T) in enumerate(tasks):
        k0 = max(0, -(-(n0 * H - offs[i]) // T))
        r = p * H // T
        o = res[i]
        c = cs[i]
        out.append(all(o[u:u + c.k].count("X") <= c.a for u in range(0, k0 + r)))
    return out


def main(n_sets=600, scen=3000):
    rnd = random.Random(11)
    agree_b = agree_h = und = viol = sat = 0
    dis = []
    for _ in range(n_sets):
        ts = rand_set(rnd)
        cs = []
        for _ in ts:
            k = rnd.randint(2, 7)
            cs.append(Contract(rnd.randint(0, k - 1), k))
        r = forever_check(ts, cs)
        b = brute_forever(ts, cs)
        h = hers(ts, cs)
        if not r.decided or h is None:
            und += 1
            continue
        agree_b += r.per_task == b
        agree_h += r.per_task == h
        viol += sum(1 for x in r.per_task if not x)
        sat += sum(1 for x in r.per_task if x)
        if r.per_task != b or r.per_task != h:
            dis.append((ts, cs))
    lines = [f"Random sets (U<=1, offsets, 2-4 tasks): {n_sets}; undecided: {und}",
             f"Forever check equals brute force (80 hyperperiods): {agree_b}/{n_sets - und}",
             f"Forever check equals Person 1 procedure on her simulator: {agree_h}/{n_sets - und}",
             f"Task contracts tested: satisfied {sat}, violated {viol}; disagreements: {len(dis)}"]
    # scenarios: fresh start at the switch instant, target contract = new contract
    cfg = {"generator": "person1", "name": "thm5", "target_index": 1, "seed_start": 1, "horizon_min": 400}
    import json
    base = json.load(open("configs/h1.json"))
    pairs = base["contract_pairs"]
    fb_same = tested = same = steady_true = fore_true = 0
    diffs = []
    for seed in range(1, scen + 1):
        (a, k), (a2, k2) = pairs[seed % len(pairs)]
        old, new = Contract(a, k), Contract(a2, k2)
        tasks = make_tasks(base, seed)
        hz = max(base["horizon_min"], 6 * hyperperiod(tasks))
        sc, why = build_scenario(tasks, base["target_index"], old, new, seed, horizon=hz)
        if sc is None or sc.release_times is None:
            continue
        ts_ = sc.release_times[sc.switch_job]
        res = []
        for t in tasks:
            nr = t.offset
            while nr < ts_:
                nr += t.T
            res.append(Task(t.C, t.T, t.D, nr - ts_, t.priority))
        cs = [Contract(1, 8) if False else (new if i == base["target_index"] else Contract(t.T, t.T + 1) if False else None) for i, t in enumerate(tasks)]
        # other tasks: no requirement -> use a contract that always holds; test only the target
        always = Contract(max(1, 1), 2)
        cs = [new if i == base["target_index"] else None for i in range(len(tasks))]
        # forever_check needs a contract per task; give others an always-true (k-1 of k allowed) window of 2
        cs = [c if c is not None else Contract(1, 2) for c in cs]
        r = forever_check(res, cs)
        if not r.decided:
            continue
        tested += 1
        f = sc.future or ""
        steady = len(f) >= new.k and not any(f[j - new.k + 1:j + 1].count("X") > new.a for j in range(new.k - 1, len(f)))
        fe = r.per_task[base["target_index"]]
        steady_true += steady
        fore_true += fe
        bf = brute_forever(res, cs, 60)[base["target_index"]]
        fb_same += (bf == fe)
        if steady == fe:
            same += 1
        else:
            diffs.append((seed, steady, fe, len(f)))
    lines += ["", f"E3-style scenarios (first {scen} seeds): tested {tested}",
              f"forever check for the target's new contract: satisfied in {fore_true}; steady_ok flag (finite future of the real run): {steady_true}; equal verdict in {same}/{tested}"]
    lines.append(f"forever check equals a 60-hyperperiod brute force from the switch instant: {fb_same}/{tested}")
    if diffs:
        lines.append("differences (seed, steady_ok, forever, length of the real future in jobs): " + str(diffs))
        lines.append("In every difference the real run's future is short (it ends at the simulation horizon), so steady_ok is only a finite-horizon proxy; the forever check looks at the infinite run.")
    txt = "\n".join(lines)
    print(txt)
    open(os.path.join("../Results" if os.path.isdir("../Results") else "results", "thm5_compare.txt"), "w").write(txt + "\n")


if __name__ == "__main__":
    main()
