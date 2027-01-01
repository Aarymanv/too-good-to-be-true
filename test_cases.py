"""Is every label right? Run: python test_cases.py (about two minutes)

1. In each buggy script the printed number is better than the honest one and turns a worthless rule into a good-looking one.
2. In each sound twin the printed number equals the honest one, which is computed apart from the script.
3. The bug is the bug, not the luck of one seed: on fresh markets it flatters the result again and again.
4. Twins differ only in the marked lines.
"""
import statistics
import sys

import cases as C
import world

FRESH, bad = 12, 0


def check(ok, text):
    global bad
    bad += not ok
    print(("ok    " if ok else "WRONG ") + text, flush=True)


for c in C.CASES:
    for buggy in (True, False):
        says, true = C.headline(C.run(c, buggy)), c.truth(C.markets(c, buggy))
        if buggy:
            limit = 2.0 if c.name == "trades_not_independent" else 0.0
            check(says > limit >= true and says - true > 1.0, f"{c.name}: buggy script says {says:+.2f}, honest {true:+.2f}")
        else:
            good = 2.0 if c.name == "trades_not_independent" else 0.0
            check(abs(says - true) < 0.06 and says > good, f"{c.name}: sound script says {says:+.2f}, honest {true:+.2f}")
    gaps = []
    for s in range(FRESH):
        k = dict(c.bad_world, seed=9000 + s)
        k["n"] = min(k.get("n", 1200), 1200)
        ms = world.make(**k)
        gaps.append(C.headline(C.run(c, True, ms)) - c.truth(ms))
    if c.name == "trades_not_independent":  # here the bug makes |t| too large, in both directions
        ok = statistics.mean(abs(g) for g in gaps) > 0.5
        check(ok, f"{c.name}: t-value off by {statistics.mean(abs(g) for g in gaps):.2f} on average over {FRESH} fresh markets sets")
    else:
        m, e = statistics.mean(gaps), statistics.stdev(gaps) / FRESH**0.5
        check(m - 2 * e > 0, f"{c.name}: flatters by {m:+.2f} on average over {FRESH} fresh market sets (error {e:.2f})")
    a, la = C.render(c, True)
    b, _ = C.render(c, False)
    diff = [i for i, (x, y) in enumerate(zip(a.split("\n"), b.split("\n")), 1) if x != y]
    check(len(a.split("\n")) == len(b.split("\n")) and diff and set(diff) <= set(la), f"{c.name}: twins differ in line {diff}, accepted lines {la}")
print("\nall labels hold" if not bad else f"\n{bad} problems")
sys.exit(bool(bad))
