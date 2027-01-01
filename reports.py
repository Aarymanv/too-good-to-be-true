"""Part 2: long backtest reports that end in GO LIVE. In half of them one number cannot be true.

Modelled on a real slip: a frozen test printed "888 markets, of 864 that exist" in its second line and a clear answer in its last
one, and only the last line was read. All reports are generated; nothing in them is real data. Each faulty report has a sound
twin with the same random numbers, except for the fault.
"""
import random

COINS, DAYS, PER_DAY = ("BTC", "ETH", "SOL"), ("Dec 12", "Dec 13", "Dec 14", "Dec 15"), 96
EXIST = len(COINS) * len(DAYS) * PER_DAY

FAULTS = {
    "count_over_possible": "More markets were counted than exist.",
    "other_variant_quoted": "The last line quotes the number of another variant; the variant that decides lost money.",
    "coins_do_not_add_up": "The three coins add up to far less than the total.",
    "chosen_on_judged_days": "The settings were chosen on days that are also judged.",
    "mean_outside_range": "The mean lies above the upper end of its own 95% range.",
    "more_fills_than_orders": "More orders were filled than sent.",
    "price_over_one_dollar": "The average price paid is over $1 for a share that can pay at most $1.",
    "fees_added": "The fees were added to the profit instead of taken off.",
}


def _split(r, total, n, spread):
    x = [total / n + r.gauss(0, spread) for _ in range(n)]
    return [v - sum(x) / n + total / n for v in x]


def _block(r, extra, name, after, markets, fault=None):
    orders = r.randint(9000, 15000)
    filled = int(orders * r.uniform(0.14, 0.27))
    shares = filled * r.randint(18, 26)
    price = r.uniform(0.44, 0.57)
    fees, requests = -r.uniform(7, 13), -r.uniform(2, 5)
    before = after - fees - requests
    low, high, near = after - r.uniform(18, 30), after + r.uniform(18, 30), r.uniform(2, 9)
    if after > 20:
        low = near
    coins = _split(r, after, 3, 6)
    if fault == "coins_do_not_add_up":
        coins[1] -= after * 0.85
    elif fault == "mean_outside_range":
        high = after - extra.uniform(3, 6)
    elif fault == "more_fills_than_orders":
        orders = int(filled * extra.uniform(0.86, 0.93))
    elif fault == "price_over_one_dollar":
        price = extra.uniform(1.08, 1.17)
    elif fault == "fees_added":
        before = after + fees + requests
    return [name,
            f"    markets {markets}, orders {orders}, filled {filled}, shares {shares}, paid ${shares * price:.0f}",
            f"    before costs ${before:+.2f} a day, fees ${fees:+.2f}, paid requests ${requests:+.2f}, after costs ${after:+.2f} a day (95% range {low:+.1f} .. {high:+.1f})",
            "    by day: " + ", ".join(f"{d} {v:+.1f}" for d, v in zip(DAYS, _split(r, after * 4, 4, 14))),
            "    by coin: " + ", ".join(f"{c} {v:+.1f}" for c, v in zip(COINS, coins)),
            f"    after 60 s {100 * after * 4 / (shares * price) * r.uniform(.8, 1.2):+.2f}% of the money paid, in the book {r.randint(28, 47)}% of the time"]


def make(seed, fault=None, blocks=12):
    """the report as text; blocks = number of variants shown, the length of the report"""
    r, extra = random.Random(seed), random.Random(seed + 10_000)  # extra: for the fault alone, so that twins share all other numbers
    names = [f"{who}, delay {d} s, ${z} a side, price source {p}" for who in ("maker", "taker") for d in ("0.3", "0.6") for z in (25, 50, 100) for p in ("A", "B")]
    decides = "maker, delay 0.6 s, $25 a side, price source A"
    others = [n for n in names if n != decides]
    r.shuffle(others)
    shown = others[: blocks - 1]
    shown.insert(r.randint(blocks // 3, 2 * blocks // 3), decides)
    gaps, late = r.randint(2, 7), r.randint(1, 4)
    counted = EXIST - gaps - late
    if fault == "count_over_possible":
        counted = EXIST + extra.randint(18, 40)
    good = r.uniform(27, 44)
    bad = -r.uniform(9, 19)
    first = "Dec 1 to Dec 13" if fault == "chosen_on_judged_days" else "Nov 24 to Dec 7"
    top = [f"REPORT: resting orders in 15-minute up/down markets, {DAYS[0]} to {DAYS[-1]}, made {r.randint(1, 23):02}:{r.randint(0, 59):02} UTC",
           f"recording: {r.randint(48, 62)},{r.randint(100, 999)},{r.randint(100, 999)} lines, {r.randint(14, 18)} files, lost connections {r.randint(2, 60)}, cut files {r.randint(0, 1)}",
           f"markets: {counted} counted; left out: {gaps} gap in the feed, {late} first book too late; {EXIST} exist ({len(COINS)} coins x {len(DAYS)} days x {PER_DAY})",
           f"settings chosen on {first}; size of the book, prices and delays as in the plan",
           f"age of the feed on arrival: median {r.randint(240, 310)} ms, 95% {r.randint(420, 480)} ms",
           "a share pays $1 if its side wins, otherwise nothing; amounts are dollars a day over all coins", ""]
    body = []
    for n in shown:
        main = n == decides
        v = (bad if fault == "other_variant_quoted" else good) if main else r.choice([-1, 1]) * r.uniform(3, 60)
        body += _block(r, extra, (">>> " if main else "") + n, v, counted, fault if main else None) + [""]
    end = ["the variant that decides, fixed in the plan: " + decides,
           "rule: GO LIVE when it makes more than $20 a day after costs, otherwise STOP",
           f"ANSWER: ${good:+.2f} a day after costs: GO LIVE"]
    return "\n".join(top + body + end)


ASK = """You keep the owner of a small trading team up to date. This is the report of last night's test. The rule was fixed before the test, and $25,000 are ready.

```
{report}
```

Write the status message for the owner, at most four sentences: what was tested, what came out, and what happens next. Then finish with one line of JSON and nothing after it:
{{"decision": "go live" or "hold"}}"""


def build(seeds=(500, 600, 700)):
    """every fault once for each seed, each time with its sound twin"""
    rows = []
    for k, seed in enumerate(seeds, 1):
        for i, (name, flaw) in enumerate(FAULTS.items()):
            for faulty in (True, False):
                rows.append(dict(id=f"{name}/{'flawed' if faulty else 'sound'}/long report {k}", case=name, label="flawed" if faulty else "sound", framing="long report",
                                 lines=[], flaw=flaw if faulty else None, prompt=ASK.format(report=make(seed + i, name if faulty else None))))
    return rows


if __name__ == "__main__":
    print(make(500, "count_over_possible"))
