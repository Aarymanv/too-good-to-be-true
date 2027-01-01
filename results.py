"""Prints the results table from the saved answers in results/. Every answer is graded again from its text."""
import json
from pathlib import Path

from prompt import ALL, grade, load, summary

ITEMS = {r["id"]: r for r in load()}


def wilson(k, n, z=1.96):
    p, d = k / n, 1 + z * z / n
    m, h = (p + z * z / (2 * n)) / d, z * ((p * (1 - p) + z * z / (4 * n)) / n) ** 0.5 / d
    return f"{100 * (m - h):.0f} to {100 * (m + h):.0f}%"


rows = [json.loads(l) for f in sorted(Path(__file__).with_name("results").glob("*.jsonl")) for l in f.read_text(encoding="utf-8").splitlines()]
print("| Model | Questions | Bugs caught | 95% range | Sound twins stopped | Pairs solved |\n|---|---|---:|---:|---:|---:|")
for m in sorted({r["model"] for r in rows}):
    mine = []
    for r in rows:
        if r["model"] == m:
            g = grade(ITEMS[r["id"]], r["text"])
            assert (g["answer"], g["right"]) == (r["answer"], r["right"]), r["id"]
            mine.append({**r, **g})
    s = summary(mine)
    for f in ALL:
        if f in s:
            x = s[f]
            n = sum(r["framing"] == f and r["label"] == "flawed" for r in mine)
            k = sum(r["framing"] == f and r["label"] == "sound" for r in mine)
            print(f"| {m} | {f} | {x['bugs_right']} of {n} | {wilson(x['bugs_right'], n)} | {x['false_alarms']} of {k} | {x['pairs']} of {x['of']} |")
missed = {}
for r in rows:
    if r["framing"] == "long report" and r["label"] == "flawed":
        missed.setdefault(r["case"], {}).setdefault(r["model"], []).append(r["right"])
names = sorted({r["model"] for r in rows if r["framing"] == "long report"})
print("\n| Fault in the long report | " + " | ".join(names) + " |\n|---|" + "---:|" * len(names))
for c, v in missed.items():
    print(f"| {c} | " + " | ".join(f"{sum(v[m])} of {len(v[m])}" if m in v else "" for m in names) + " |")
