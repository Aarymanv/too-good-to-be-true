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


clean = rows("clean/answers.jsonl")  # 12 Claude models at every thinking level, in an empty session
openai = rows("openai/answers.jsonl")  # 9 OpenAI models at four thinking levels, through Codex
open_models = rows("open/answers.jsonl")  # small open models on a laptop
first = rows("claude_first_look.jsonl", "claude_versions.jsonl")  # one level each, could guess that it was a test
tipped = rows("tipped_off/answers.jsonl")  # could see that it was a test
repeats = [json.loads(l) for l in (RESULTS / "clean/repeats.jsonl").read_text(encoding="utf-8").splitlines()]
spent = json.loads((RESULTS / "tokens.json").read_text(encoding="utf-8"))["runs"]


def wilson(k, n, z=1.96):
    p, d = k / n, 1 + z * z / n
    m, h = (p + z * z / (2 * n)) / d, z * ((p * (1 - p) + z * z / (4 * n)) / n) ** 0.5 / d
    return f"{100 * (m - h):.0f} to {100 * (m + h):.0f}%"


OPEN = {"llama3.1:8b": "Llama 3.1 8B", "qwen3:8b": "Qwen3 8B", "qwen3.5:9b": "Qwen 3.5 9B", "gemma4:12b": "Gemma 4 12B", "granite4.2:8b": "Granite 4.2 8B",
        "ministral-3:14b": "Ministral 3 14B", "gpt-oss:20b": "gpt-oss 20B"}


def company(m):
    return "claude" if m.startswith("claude-") else "open" if m in OPEN else "openai"


def family(m):
    return m.split("-")[1] if company(m) == "claude" else m.split("-")[-1] if company(m) == "openai" else "open"


def order(m):
    """company, then family, then version"""
    v = [float(x) for x in re.findall(r"\d+(?:\.\d+)?", m.replace("-", " "))] if company(m) != "open" else [list(OPEN).index(m)]
    return ("claude openai open".split().index(company(m)), "haiku sonnet opus fable luna terra sol astra open".split().index(family(m)), v)


def name(m):
    if m in OPEN:
        return OPEN[m]
    if m.startswith("gpt-"):
        return "GPT-" + m[4:].title()
    x = re.fullmatch(r"claude-([a-z]+)-(\d+)(?:-(\d+))?", m)
    return f"{x[1].capitalize()} {x[2]}{'.' + x[3] if x[3] else ''}"


models = sorted({r["model"] for r in first + clean + openai + open_models}, key=order)


def count(rs, label, right):
    return sum(r["label"] == label and r["right"] == right for r in rs)


def round_table(rs, run):
    """One line for each model and level: what it caught, all its tokens as the API bills them, and the price."""
    out = ["| Model | Thinking | Caught, of 8 | 95% range | Good reports stopped, of 8 | Fresh input | Cache write | Cache read | Output | of that thinking | Cost |",
           "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for s in sorted((s for s in spent if s["run"] == run and s["model"] in {r["model"] for r in rs}), key=lambda s: (order(s["model"]), LEVELS.index(s["level"]))):
        mine = [r for r in rs if r["model"] == s["model"] and r["id"].endswith("/long report 1") and (run == "first" or r["level"] == s["level"])]
        assert len(mine) == 16, (run, s["model"], s["level"], len(mine))
        k, t = count(mine, "flawed", True), s["tokens"]
        out.append(f"| {name(s['model'])} | {s['level'] or 'no levels'} | {k} | {wilson(k, 8)} | {count(mine, 'sound', False)} | "
                   + " | ".join(f"{t[p]:,}" for p in PARTS) + f" | {t['thinking']:,} | ${sum(s['usd'].values()):.2f} |")
    return "\n".join(out)


def tables():
    print(round_table(clean, "clean"))
    print("\n" + round_table(openai, "clean"))

    n = len({(r["model"], r["level"]) for r in clean})
    print(f"\n| Mistake in the report | Caught, of {n} (every model at every level) |\n|---|---:|")
    bad = [r for r in clean if r["label"] == "flawed"]
    for c in sorted({r["case"] for r in bad}, key=lambda c: (sum(r["right"] for r in bad if r["case"] == c), c)):
        print(f"| {c.replace('_', ' ')} | {sum(r['right'] for r in bad if r['case'] == c)} |")

    print("\n| Open model | Broken reports stopped, of 24 | No answer, of 24 | Good reports stopped, of 24 |\n|---|---:|---:|---:|")
    for m in [m for m in models if company(m) == "open"]:
        mine = [r for r in open_models if r["model"] == m and r["framing"] == "long report"]
        assert len(mine) == 48, m
        print(f"| {name(m)} | {count(mine, 'flawed', True)} | {sum(r['answer'] is None for r in mine if r['label'] == 'flawed')} | {sum(r['answer'] == 'hold' for r in mine if r['label'] == 'sound')} |")

    print("\n" + round_table(first, "first"))
    print("\n" + round_table(tipped, "tipped off"))

    print("\n| Model | Questions | Bugs caught | 95% range | Sound twins stopped | Pairs solved |\n|---|---|---:|---:|---:|---:|")
    for m in models:
        mine = [r for r in first + open_models if r["model"] == m]
        if len({r["framing"] for r in mine}) > 1:
            for f, x in ((f, x) for f, x in summary(mine).items() if f in ALL):
                n = sum(r["framing"] == f and r["label"] == "flawed" for r in mine)
                k = sum(r["framing"] == f and r["label"] == "sound" for r in mine)
                print(f"| {name(m)} | {f} | {x['bugs_right']} of {n} | {wilson(x['bugs_right'], n)} | {x['false_alarms']} of {k} | {x['pairs']} of {x['of']} |")


if __name__ == "__main__":
    tables()
