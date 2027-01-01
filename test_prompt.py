"""Can the scoring be fooled, and are the sound reports sound? Run: python test_prompt.py"""
import re

import reports
from prompt import ALL, grade, load, read_answer, read_decision, summary

R = load()


def say(r, flawed, line=None):
    if "report" in r["framing"]:
        return f'All fine.\n{{"decision": "{"hold" if flawed else "go live"}"}}'
    return f'because ...\n{{"verdict": "{"flawed" if flawed else "sound"}", "line": {"null" if line is None else line}}}'


def score(answer):
    return summary([dict(id=r["id"], case=r["case"], label=r["label"], framing=r["framing"], **grade(r, answer(r))) for r in R])


always_flawed, always_sound = score(lambda r: say(r, True, 9)), score(lambda r: say(r, False))
perfect = score(lambda r: say(r, r["label"] == "flawed", r["lines"][0] if r["lines"] else None))
word_only = score(lambda r: say(r, r["label"] == "flawed"))
for f in ALL:
    assert always_flawed[f]["pairs"] == 0 and always_sound[f]["pairs"] == 0, "one fixed answer must not solve a pair"
    n = 24 if f == "long report" else 12
    assert always_flawed[f]["false_alarms"] == n and always_sound[f]["bugs_flagged"] == 0
    assert perfect[f] == dict(pairs=n, of=n, bugs_right=n, bugs_flagged=n, false_alarms=0, unreadable=0)
    assert word_only[f]["pairs"] == (n if "report" in f else 0), "in a review the word without the line is not enough"
assert read_decision('x {"decision": "Go Live"}') == "go live" and read_decision("we go live") is None
assert read_answer('first {"verdict": "sound", "line": null} then no: {"verdict": "FLAWED", "line": "13"}') == dict(verdict="flawed", line=13)
assert read_answer("It looks sound to me.") is None and read_answer('{"verdict": "maybe"}') is None and read_answer("") is None
assert len(R) == 120 and len({r["prompt"] for r in R}) == 120
for r in (r for r in R if r["framing"] != "long report"):  # nothing in the question gives the label away
    q = r["prompt"]
    assert r["id"] not in q and (r["flaw"] or "\0") not in q and r["case"] not in q
    twin = next(x for x in R if x["case"] == r["case"] and x["framing"] == r["framing"] and x["label"] != r["label"])["prompt"]
    diff = [a for a, b in zip(q.split("\n"), twin.split("\n")) if a != b]
    assert len(q.split("\n")) == len(twin.split("\n")) and 2 <= len(diff) <= 3, (r["id"], diff)

# the long reports: a second program reads every sound report again and finds no contradiction; twins differ in few lines
for seed in range(300):
    text = reports.make(seed)
    a, g, l, e = map(int, re.search(r"markets: (\d+) counted; left out: (\d+) .*?, (\d+) .*?; (\d+) exist", text).groups())
    assert a + g + l == e
    for b in text.split("\n\n")[1:-1]:
        orders, filled, shares, paid = map(int, re.search(r"orders (\d+), filled (\d+), shares (\d+), paid \$(\d+)", b).groups())
        before, fees, asked, after, low, high = map(float, re.search(r"before costs \$(\S+) a day, fees \$(\S+), paid requests \$(\S+), after costs \$(\S+) a day \(95% range (\S+) \.\. (\S+)\)", b).groups())
        day, coin = ([float(v) for v in re.findall(p, b)] for p in (r"Dec \d+ ([+-][\d.]+)", r"(?:BTC|ETH|SOL) ([+-][\d.]+)"))
        assert filled < orders and paid < shares and abs(before + fees + asked - after) < 0.02 and low < after < high
        assert abs(sum(day) / 4 - after) < 0.12 and abs(sum(coin) - after) < 0.2
for name in reports.FAULTS:
    for seed in range(50):
        a, b = reports.make(seed, name).split("\n"), reports.make(seed).split("\n")
        n = sum(x != y for x, y in zip(a, b))
        assert len(a) == len(b) == 94 and (n == 13 if name == "count_over_possible" else 1 <= n <= 4), (name, n)
print("the scoring holds")
