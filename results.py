"""Prints the results tables from the saved answers in results/. Every answer is graded again from its text."""
import json
import re
from pathlib import Path

from prompt import ALL, grade, load, summary

ITEMS = {r["id"]: r for r in load()}
# how long Claude Code let each version think (read from the run logs); it was not the same for all
THINKING = {"claude-haiku-4-5": "not set", "claude-haiku-5-5": "medium", "claude-sonnet-4-6": "high", "claude-sonnet-5": "xhigh",
            "claude-sonnet-5-5": "medium", "claude-sonnet-5-6": "medium", "claude-opus-4-6": "high"}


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


rows = []
for f in sorted(Path(__file__).with_name("results").glob("*.jsonl")):
    for r in map(json.loads, f.read_text(encoding="utf-8").splitlines()):
        g = grade(ITEMS[r["id"]], r["text"])
        assert (g["answer"], g["right"]) == (r["answer"], r["right"]), r["id"]
        rows.append({**r, **g})
models = sorted({r["model"] for r in rows}, key=order)
# dollars for a million tokens read and a million written: Anthropic's API list prices, December 10, 2026
PRICE = {"claude-haiku-4-5": (1, 5), "claude-haiku-5-5": (.1, .5), "claude-sonnet-4-6": (3, 15), "claude-sonnet-5": (2, 10),
         "claude-sonnet-5-5": (2, 10), "claude-sonnet-5-6": (2, 10), "claude-opus-4-6": (5, 25), "claude-opus-4-7": (5, 25),
         "claude-opus-4-8": (5, 25), "claude-opus-5": (5, 25), "claude-opus-5-5": (4, 20), "claude-opus-5-6": (4, 20),
         "claude-fable-5": (10, 50), "claude-fable-5-1": (10, 50), "claude-fable-5-2": (8, 40)}
LEVELS = ["low", "medium", "high", "xhigh"]
TOKENS = json.loads(Path(__file__).with_name("results").joinpath("tokens.json").read_text(encoding="utf-8"))
SPENT = {(t["run"], t["model"], t["level"] if t["run"] != "first" else None): t for t in TOKENS}


def cost(t):
    """What the 16 questions and the answers would cost through the API, without Claude Code's own instructions."""
    a, b = PRICE[t["model"]]
    return (t["read"] * a + t["written"] * b) / 1e6


second = []  # the same 16 reports at four thinking levels, by models that had been tipped off
for r in map(json.loads, Path(__file__).with_name("results").joinpath("tipped_off/answers.jsonl").read_text(encoding="utf-8").splitlines()):
    g = grade(ITEMS[r["id"]], r["text"])
    assert (g["answer"], g["right"]) == (r["answer"], r["right"]), r["id"]
    second.append({**r, **g})
# the 16 reports that every version has answered
same = [r for r in rows if r["id"].endswith("/long report 1")]
for m in models:
    assert sum(r["model"] == m for r in same) in (0, 16), m
both = [m for m in models if any(r["model"] == m for r in same)]


def tables():
    print("| Version | Faults caught, of 8 | 95% range | Sound reports stopped, of 8 | Thinking | Tokens written | API cost |\n|---|---:|---:|---:|---|---:|---:|")
    for m in both:
        s = summary([r for r in same if r["model"] == m])["long report"]
        print(f"| {name(m)} | {s['bugs_right']} | {wilson(s['bugs_right'], 8)} | {s['false_alarms']} | {THINKING.get(m, 'xhigh')} | {SPENT['first', m, None]['written']:,} | ${cost(SPENT['first', m, None]):.2f} |")

    more = [m for m in models if sum(r["model"] == m for r in rows) > 16]
    print("\n| Model | Questions | Bugs caught | 95% range | Sound twins stopped | Pairs solved |\n|---|---|---:|---:|---:|---:|")
    for m in more:
        mine = [r for r in rows if r["model"] == m]
        for f, x in ((f, x) for f, x in summary(mine).items() if f in ALL):
            n = sum(r["framing"] == f and r["label"] == "flawed" for r in mine)
            k = sum(r["framing"] == f and r["label"] == "sound" for r in mine)
            print(f"| {name(m)} | {f} | {x['bugs_right']} of {n} | {wilson(x['bugs_right'], n)} | {x['false_alarms']} of {k} | {x['pairs']} of {x['of']} |")

    print(f"\n| Fault in the long report | Versions that caught it, of {len(both)} | Haiku 5.5 on three reports, of 3 |\n|---|---:|---:|")
    bad = [r for r in rows if r["framing"] == "long report" and r["label"] == "flawed"]
    count = lambda c, t: sum(r["right"] for r in t if r["case"] == c and r["label"] == "flawed")
    small = [r for r in bad if r["model"] == "claude-haiku-5-5"]
    for c in sorted({r["case"] for r in bad}, key=lambda c: (count(c, same), count(c, small), c)):
        print(f"| {c.replace('_', ' ')} | {count(c, same)} | {count(c, small)} |")

    print("\n| Version | Thinking | Faults caught, of 8 | Sound reports stopped, of 8 | Tokens written | API cost |\n|---|---|---:|---:|---:|---:|")
    for m, e in ((m, e) for m in models for e in LEVELS if ("tipped off", m, e) in SPENT):
        mine, t = [r for r in second if (r["model"], r["level"]) == (m, e)], SPENT["tipped off", m, e]
        assert len(mine) == 16
        print(f"| {name(m)} | {e} | {sum(r['right'] for r in mine if r['label'] == 'flawed')} | {sum(not r['right'] for r in mine if r['label'] == 'sound')} | {t['written']:,} | ${cost(t):.2f} |")


if __name__ == "__main__":
    tables()
