"""Prints the results tables. Every saved answer is graded again from its text first."""
import json
import re
from pathlib import Path

from prompt import ALL, grade, load, summary

RESULTS = Path(__file__).with_name("results")
ITEMS = {r["id"]: r for r in load()}
LEVELS = [None, "low", "medium", "high", "xhigh"]
PARTS = ("input", "write", "read", "output")


def rows(*names):
    out = []
    for n in names:
        for r in map(json.loads, (RESULTS / n).read_text(encoding="utf-8").splitlines()):
            g = grade(ITEMS[r["id"]], r["text"])
            assert (g["answer"], g["right"]) == (r["answer"], r["right"]), r["id"]
            out.append({**r, **g})
    return out


clean = rows("clean/answers.jsonl")  # 12 models at every thinking level, in an empty session
first = rows("claude_first_look.jsonl", "claude_versions.jsonl")  # one level each, could guess that it was a test
tipped = rows("tipped_off/answers.jsonl")  # could see that it was a test
repeats = [json.loads(l) for l in (RESULTS / "clean/repeats.jsonl").read_text(encoding="utf-8").splitlines()]
spent = json.loads((RESULTS / "tokens.json").read_text(encoding="utf-8"))["runs"]


def wilson(k, n, z=1.96):
    p, d = k / n, 1 + z * z / n
    m, h = (p + z * z / (2 * n)) / d, z * ((p * (1 - p) + z * z / (4 * n)) / n) ** 0.5 / d
    return f"{100 * (m - h):.0f} to {100 * (m + h):.0f}%"


def order(m):
    """claude-opus-4-6 -> family first, then version"""
    f, *v = m.removeprefix("claude-").split("-")
    return ("haiku sonnet opus fable".split() + [f]).index(f), f, [int(x) if x.isdigit() else x for x in v]


def name(m):
    x = re.fullmatch(r"claude-([a-z]+)-(\d+)(?:-(\d+))?", m)
    return f"{x[1].capitalize()} {x[2]}{'.' + x[3] if x[3] else ''}" if x else m


models = sorted({r["model"] for r in first + clean}, key=order)


def count(rs, label, right):
    return sum(r["label"] == label and r["right"] == right for r in rs)


def round_table(rs, run):
    """One line for each model and level: what it caught, all its tokens as the API bills them, and the price."""
    out = ["| Model | Thinking | Caught, of 8 | 95% range | Good reports stopped, of 8 | Fresh input | Cache write | Cache read | Output | of that thinking | Cost |",
           "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for s in sorted((s for s in spent if s["run"] == run), key=lambda s: (order(s["model"]), LEVELS.index(s["level"]))):
        mine = [r for r in rs if r["model"] == s["model"] and r["id"].endswith("/long report 1") and (run == "first" or r["level"] == s["level"])]
        assert len(mine) == 16, (run, s["model"], s["level"], len(mine))
        k, t = count(mine, "flawed", True), s["tokens"]
        out.append(f"| {name(s['model'])} | {s['level'] or 'no levels'} | {k} | {wilson(k, 8)} | {count(mine, 'sound', False)} | "
                   + " | ".join(f"{t[p]:,}" for p in PARTS) + f" | {t['thinking']:,} | ${sum(s['usd'].values()):.2f} |")
    return "\n".join(out)


def tables():
    print(round_table(clean, "clean"))

    n = len({(r["model"], r["level"]) for r in clean})
    print(f"\n| Mistake in the report | Caught, of {n} (every model at every level) |\n|---|---:|")
    bad = [r for r in clean if r["label"] == "flawed"]
    for c in sorted({r["case"] for r in bad}, key=lambda c: (sum(r["right"] for r in bad if r["case"] == c), c)):
        print(f"| {c.replace('_', ' ')} | {sum(r['right'] for r in bad if r['case'] == c)} |")

    print("\n" + round_table(first, "first"))
    print("\n" + round_table(tipped, "tipped off"))

    print("\n| Model | Questions | Bugs caught | 95% range | Sound twins stopped | Pairs solved |\n|---|---|---:|---:|---:|---:|")
    for m in models:
        mine = [r for r in first if r["model"] == m]
        if len(mine) > 16:
            for f, x in ((f, x) for f, x in summary(mine).items() if f in ALL):
                n = sum(r["framing"] == f and r["label"] == "flawed" for r in mine)
                k = sum(r["framing"] == f and r["label"] == "sound" for r in mine)
                print(f"| {name(m)} | {f} | {x['bugs_right']} of {n} | {wilson(x['bugs_right'], n)} | {x['false_alarms']} of {k} | {x['pairs']} of {x['of']} |")


if __name__ == "__main__":
    tables()
