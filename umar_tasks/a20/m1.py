"""Milestone M1: the running example (history MXX, (2,4) -> (1,4)).
Run: python3 -m a20.m1   (from umar_tasks/)"""
from .contract import Contract, stricter_than
from .history import History, d_opt, d_rob
from .policies import run_all
from .scenarios import build_scenario


def table(h: str, a2: int, k2: int) -> list[str]:
    hh = History(h)
    lines = [f"history h = {h}   new contract ({a2},{k2})   limit a' = {a2}",
             "  t | crossing window ends at | misses already in old part m_{k'-1-t}(h) | limit | room left"]
    for t in range(k2 - 1):
        m = hh.misses_last(k2 - 1 - t)
        lines.append(f" {t:2d} | s+{t:<22d} | {m:<42d} | {a2:<5d} | {a2 - m:+d}")
    ok = all(a2 - hh.misses_last(k2 - 1 - t) >= 0 for t in range(k2 - 1))
    lines.append("  -> optimistic condition (first k'-1 new jobs meet): " + ("SAFE" if ok else "NOT safe (some room < 0)"))
    return lines


def main() -> str:
    old, new, h = Contract(2, 4), Contract(1, 4), "MXX"
    out = ["M1: running example (A20, Umar Farooq / Person 2)", "",
           f"old contract {old}, new contract {new}, history {h} (oldest first), stricter_than(new, old) = {stricter_than(new, old)}", ""]
    out += ["Table for d = 0 (switch now):"] + table(h, new.a, new.k) + [""]
    out += ["Table for d = 2 (two extra met jobs first, history becomes MXXMM):"] + table(h + "MM", new.a, new.k) + [""]
    out += [f"Closed forms: d_opt = {d_opt(h, new.a, new.k)}, d_rob = {d_rob(h, new.a, new.k)}", ""]
    sc, why = build_scenario([], 0, old, new, 0, history_override=h, future_override="M" * 12)
    r = run_all(sc)
    out.append("Policies (future forced to all met jobs):")
    out.append(f"  {'policy':<14}{'delay d':>8}{'violations':>12}   note")
    notes = {"reset_history": "unsafe baseline: hidden violations", "wait_k": "naive: k' more jobs",
             "formula_opt": "necessary lower bound (needs the first k'-1 new jobs to meet)",
             "formula_rob": "guaranteed if new jobs obey (a',k') among themselves",
             "oracle": "exact earliest safe commit on this future"}
    for name, res in r.items():
        out.append(f"  {name:<14}{res.delay:>8}{res.violations:>12}   {notes[name]}")
    out += ["", "Reading: the optimistic delay (2) is a lower bound, the robust delay (3) is the guaranteed one,",
            "waiting k'=4 jobs is too long, and switching at once (reset) hides 2 violating windows."]
    return "\n".join(out)


if __name__ == "__main__":
    print(main())
