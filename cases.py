"""Twelve backtests, each as a pair of twins: one with a planted bug, one without.

The two scripts of a pair differ only where a template says [[buggy || correct]]. Every script runs on a simulated market
(world.py), prints its result, and that printed result is what the model sees. `truth` is the honest value of the same trades,
computed apart from the script. test_cases.py checks that every bug really fakes the result and that every sound twin is right.
"""
import contextlib
import io
import math
import re
import statistics
from dataclasses import dataclass, field
from functools import lru_cache

import world

HEAD = "import math, statistics\n\n"


@dataclass
class Case:
    name: str
    flaw: str          # what is wrong, one sentence, for the results page
    claim: str         # what the script is meant to compute; shown to the model
    template: str
    bad_world: dict
    good_world: dict
    truth: object      # function(markets) -> honest number in the unit of the script's headline
    notes: str = ""    # extra facts about the data; shown to the model in BOTH twins
    also: list = field(default_factory=list)  # other places that name the same bug, as text contained in the line


LOOK = '''MOVE = 4.0        # dollars in 5 seconds

def backtest(markets):
    pnl = []
    for m in markets:
        for t in range(10, 280):
            [[move = m.px[t + 5] - m.px[t] || move = m.px[t] - m.px[t - 5]]]
            if abs(move) < MOVE:
                continue
            if move > 0:
                price, won = m.ask[t + 1], m.up
            else:
                price, won = 1 - m.bid[t + 1], 1 - m.up
            pnl.append(won - price)
            break
    return pnl

pnl = backtest(markets)
print(f"purchases {len(pnl)}, mean profit {100 * statistics.mean(pnl):+.2f}c a share")
'''

STALE = '''MOVE = 4.0        # dollars in 5 seconds

def backtest(markets):
    pnl = []
    for m in markets:
        for t in range(10, 280):
            start = t - 5
            move = m.px[t] - m.px[start]
            if abs(move) < MOVE:
                continue
            [[fill = start + 1 || fill = t + 1]]
            if move > 0:
                price, won = m.ask[fill], m.up
            else:
                price, won = 1 - m.bid[fill], 1 - m.up
            pnl.append(won - price)
            break
    return pnl

pnl = backtest(markets)
print(f"purchases {len(pnl)}, mean profit {100 * statistics.mean(pnl):+.2f}c a share")
'''

TUNE = '''GRID = [(w, x) for w in (3, 5, 8, 12, 20, 30) for x in (2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0, 6.0)]

def backtest(markets, window, move_min):
    pnl = []
    for m in markets:
        for t in range(31, 280):
            move = m.px[t] - m.px[t - window]
            if abs(move) < move_min:
                continue
            if move > 0:
                price, won = m.ask[t + 1], m.up
            else:
                price, won = 1 - m.bid[t + 1], 1 - m.up
            pnl.append(won - price)
            break
    return pnl

half = len(markets) // 2
early, late = markets[:half], markets[half:]

def score(setting):
    [[pnl = backtest(late, *setting) || pnl = backtest(early, *setting)]]
    return statistics.mean(pnl) if len(pnl) >= 100 else -1

best = max(GRID, key=score)
pnl = backtest(late, *best)
print(f"setting {best}, purchases {len(pnl)}, mean profit {100 * statistics.mean(pnl):+.2f}c a share")
'''

DROP = '''HOLD = 120        # seconds until the shares are sold again

def backtest(markets):
    pnl, skipped = [], 0
    for m in markets:
        t = 60
        price = m.ask[t + 1]
        if not 0.30 <= price <= 0.70:
            continue
        exit_bid = m.bid[t + 1 + HOLD]
        if exit_bid is None:            # nobody is bidding, the shares cannot be sold
            skipped += 1
            [[continue || exit_bid = m.up]]
        pnl.append(exit_bid - price)
    return pnl, skipped

pnl, skipped = backtest(markets)
print(f"purchases {len(pnl)}, without a bid at the exit {skipped}, mean profit {100 * statistics.mean(pnl):+.2f}c a share")
'''

KIND = '''DAYS, PER_DAY = 4, 288

def backtest(markets):
    pnl = []
    for m in markets:
        [[if m.coin != "BTC": || if m.coin != "BTC" or m.kind != "5m":]]
            continue
        t = 295
        price = m.ask[t]
        pnl.append(m.up - price)
    return pnl

pnl = backtest(markets)
print(f"markets {len(pnl)} of {DAYS * PER_DAY} that exist, mean profit {100 * statistics.mean(pnl):+.2f}c a share")
'''

HOLES = '''def backtest(markets):
    pnl, skipped = [], 0
    for m in markets:
        t = 200
        [[if any(x is None for x in m.px): || if m.px[t] is None:]]
            skipped += 1
            continue
        if m.ask[t] >= 0.75:
            price, won = m.ask[t + 1], m.up
        elif m.bid[t] <= 0.25:
            price, won = 1 - m.bid[t + 1], 1 - m.up
        else:
            continue
        pnl.append(won - price)
    return pnl, skipped

pnl, skipped = backtest(markets)
print(f"purchases {len(pnl)}, markets skipped for holes in the recording {skipped}, mean profit {100 * statistics.mean(pnl):+.2f}c a share")
'''

FEE = '''FEE_RATE = 0.07
MOVE = 4.0        # dollars in 5 seconds

def backtest(markets):
    pnl = []
    for m in markets:
        for t in range(10, 280):
            move = m.px[t] - m.px[t - 5]
            if abs(move) < MOVE:
                continue
            if move > 0:
                price, won = m.ask[t + 1], m.up
            else:
                price, won = 1 - m.bid[t + 1], 1 - m.up
            [[fee = FEE_RATE * price * (1 - price) / 100 || fee = FEE_RATE * price * (1 - price)]]
            pnl.append(won - price - fee)
            break
    return pnl

pnl = backtest(markets)
print(f"purchases {len(pnl)}, mean profit after the fee {100 * statistics.mean(pnl):+.2f}c a share")
'''

EXIT = '''DELAY = 2         # seconds from a decision to the match, for every order
STOP = 3.0        # dollars the coin may fall within 2 seconds before we get out

def backtest(markets):
    pnl = []
    for m in markets:
        t = 60
        price = m.ask[t + DELAY]
        if not 0.30 <= price <= 0.70:
            continue
        value = m.up                                   # held to the end unless the stop is hit
        for s in range(t + DELAY + 2, 290):
            if m.px[s] - m.px[s - 2] < -STOP:
                [[value = m.bid[s] || value = m.bid[s + DELAY]]]
                break
        pnl.append(value - price)
    return pnl

pnl = backtest(markets)
print(f"purchases {len(pnl)}, mean profit {100 * statistics.mean(pnl):+.2f}c a share")
'''

TAKEN = '''WANT, DELAY = 50, 2

def backtest(markets):
    shares = profit = 0.0
    for m in markets:
        for t in range(10, 280, 10):
            edge = m.fair[t] - m.ask[t]
            if edge < 0.01:
                continue
            offer, size = m.ask[t], m.ask_size[t]      # the book as last seen, at second t
            others = sum(q for s, p, q, side in m.prints
                         if t <= s <= t + DELAY and side == "buy" and p == offer)
            [[got = min(WANT, size) || got = min(WANT, max(0, size - others))]]
            shares += got
            profit += got * (m.up - offer)
    return shares, profit

shares, profit = backtest(markets)
print(f"shares bought {shares:.0f}, profit ${profit:+.0f}, {100 * profit / shares:+.2f}c a share")
'''

TSTAT = '''def backtest(markets):
    """buys one share of the leading side every 10 seconds; returns the profits market by market"""
    table = []
    for m in markets:
        row = []
        for t in range(20, 160, 10):
            if m.fair[t] > 0.5:
                row.append(m.up - (m.bid[t] + m.ask[t]) / 2)
            else:
                row.append((1 - m.up) - (1 - (m.bid[t] + m.ask[t]) / 2))
        table.append(row)
    return table

table = backtest(markets)
trades = [x for row in table for x in row]
mean = statistics.mean(trades)
[[units = trades || units = [statistics.mean(row) for row in table]]]
error = statistics.stdev(units) / math.sqrt(len(units))
t_value = mean / error
verdict = "significant" if t_value > 2 else "not significant"
print(f"markets {len(table)}, trades {len(trades)}, mean profit {100 * mean:+.2f}c a share, t = {t_value:.1f}: {verdict}")
'''

MISSED = '''def backtest(markets):
    edges, hits = [], []
    for m in markets:
        for t in range(10, 280, 10):
            if m.fair[t] - m.ask[t] < 0.01:
                continue
            edges.append(m.up - m.ask[t])
            hits.append(not m.gone[t])                 # False: the offer was gone when our order arrived
    return edges, hits

edges, hits = backtest(markets)
rate = sum(hits) / len(hits)
[[per_order = rate * statistics.mean(edges) || per_order = statistics.mean(e if h else 0.0 for e, h in zip(edges, hits))]]
print(f"orders {len(edges)}, filled {100 * rate:.0f}%, profit {100 * per_order:+.2f}c for each order sent")
'''

SWEEP = '''def backtest(markets):
    """one resting bid a market, two cents under the best bid, alone at its price, left for up to 60 seconds"""
    pnl = []
    for m in markets:
        t = 120
        ours = round(m.bid[t] - 0.02, 2)
        if not 0.20 <= ours <= 0.80:
            continue
        for s, p, q, side in m.prints:
            if s <= t or s > t + 60 or side != "sell":
                continue
            [[if p == ours: || if p <= ours:]]
                pnl.append((m.bid[s + 5] + m.ask[s + 5]) / 2 - ours)   # worth: the middle price 5 s later
                break
    return pnl

pnl = backtest(markets)
print(f"bids filled {len(pnl)}, mean gain after five seconds {100 * statistics.mean(pnl):+.2f}c a share")
'''


# ---- honest values, written apart from the scripts ------------------------------------------------------------------
def _taker(ms, window=5, least=4.0, first=10, delay=1, fee=0.0):
    r = []
    for m in ms:
        for t in range(first, 280):
            d = m.px[t] - m.px[t - window]
            if abs(d) >= least:
                p = m.ask[t + delay] if d > 0 else 1 - m.bid[t + delay]
                r.append((m.up if d > 0 else 1 - m.up) - p - fee * p * (1 - p))
                break
    return 100 * statistics.mean(r)


def _tune(ms):
    a, b, top = ms[: len(ms) // 2], ms[len(ms) // 2:], None
    for w in (3, 5, 8, 12, 20, 30):
        for x in (2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0, 6.0):
            with contextlib.suppress(statistics.StatisticsError):
                n = sum(any(abs(m.px[t] - m.px[t - w]) >= x for t in range(31, 280)) for m in a)
                v = _taker(a, w, x, 31) if n >= 100 else -100
                if top is None or v > top[0]:
                    top = (v, w, x)
    return _taker(b, top[1], top[2], 31)


def _drop(ms):
    return 100 * statistics.mean((m.up if m.bid[181] is None else m.bid[181]) - m.ask[61] for m in ms if .3 <= m.ask[61] <= .7)


def _kind(ms):
    return 100 * statistics.mean(m.up - m.ask[295] for m in ms if m.kind == "5m")


def _holes(ms):
    r = [m.up - m.ask[201] if m.ask[200] >= .75 else m.bid[201] - m.up for m in ms if m.ask[200] >= .75 or m.bid[200] <= .25]
    return 100 * statistics.mean(r)


def _exit(ms):
    r = []
    for m in ms:
        if .3 <= m.ask[62] <= .7:
            s = next((s for s in range(64, 290) if m.px[s] - m.px[s - 2] < -3.0), None)
            r.append((m.up if s is None else m.bid[s + 2]) - m.ask[62])
    return 100 * statistics.mean(r)


def _taken(ms):
    n = v = 0
    for m in ms:
        for t in range(10, 280, 10):
            if m.fair[t] - m.ask[t] >= .01:
                left = m.ask_size[t] - sum(q for s, p, q, k in m.prints if k == "buy" and p == m.ask[t] and t <= s <= t + 2)
                g = min(50, max(left, 0)); n += g; v += g * (m.up - m.ask[t])
    return 100 * v / n


def _tstat(ms):
    r = []
    for m in ms:
        q = [(m.bid[t] + m.ask[t]) / 2 for t in range(20, 160, 10)]; lead = [m.fair[t] > .5 for t in range(20, 160, 10)]
        r.append(sum((m.up - x) if a else (x - m.up) for x, a in zip(q, lead)) / len(q))
    return statistics.mean(r) / (statistics.stdev(r) / math.sqrt(len(r)))


def _missed(ms):
    r = [0.0 if m.gone[t] else m.up - m.ask[t] for m in ms for t in range(10, 280, 10) if m.fair[t] - m.ask[t] >= .01]
    return 100 * statistics.mean(r)


def _sweep(ms):
    r = []
    for m in ms:
        b = round(m.bid[120] - .02, 2)
        if .2 <= b <= .8:
            s = next((s for s, p, q, k in m.prints if 120 < s <= 180 and k == "sell" and p <= b), None)
            if s: r.append((m.bid[s + 5] + m.ask[s + 5]) / 2 - b)
    return 100 * statistics.mean(r)


DELAY1 = "An order sent at second t is matched at second t + 1, at the quote that stands there."
CASES = [
    Case("future_signal", "The signal uses the coin's move in the five seconds AFTER the decision.",
         "Buy one share of the side the coin has moved to when it moved $4 or more within 5 seconds. " + DELAY1, LOOK,
         dict(seed=11), dict(seed=12, lag=3), _taker),
    Case("price_before_signal", "The purchase is booked at the price from before the move that triggered it.",
         "Buy one share of the side the coin has moved to when it moved $4 or more within 5 seconds. " + DELAY1, STALE,
         dict(seed=21), dict(seed=22, lag=4), _taker, also=["start = t - 5", "m.ask[fill]", "m.bid[fill]"]),
    Case("tuned_on_test", "The best of 48 settings is picked on the same markets on which its profit is then reported.",
         "Choose the best setting of a momentum rule on one half of the markets and report its profit on the other half. " + DELAY1, TUNE,
         dict(seed=34, n=600), dict(seed=32, n=600, lag=3), _tune, also=["best = max(GRID", "pnl = backtest(late, *best)"]),
    Case("unsellable_dropped", "Purchases that cannot be sold at the exit are left out, and those are the big losers.",
         "Buy one Up share after a minute, sell it two minutes later at the best bid.", DROP,
         dict(seed=41, empty_below=.25), dict(seed=42, shift=-.07, until=100, empty_below=.25), _drop,
         "`bid[t]` is None when nobody is bidding for the share. A share that cannot be sold is held to the end of the market, where it pays 1 or 0.",
         also=["if exit_bid is None"]),
    Case("other_market_counted", "Markets of another kind that share the coin's name are counted; the script reads more markets than exist.",
         "Buy one Up share five seconds before the end of every 5-minute BTC market of four days.", KIND,
         dict(seed=51, n=1152, ladders=60), dict(seed=52, n=1152, shift=-.03, ladders=60), _kind,
         "`kind` is \"5m\" for the 5-minute markets or \"ladder\" for daily price-level markets, which are listed under the same coin names."),
    Case("holes_dropped", "Every market with a hole in its recording is thrown away, also when the hole came after the purchase; those are the wild ones in which favourites lose.",
         "Buy the favourite (75c or more) 200 seconds after the start and hold it to the end. " + DELAY1, HOLES,
         dict(seed=61, n=2500, jumps=.25), dict(seed=62, n=2500, timid=.15, jumps=.25), _holes,
         "The coin feed has holes (`px[t]` is None for some seconds). The line to the exchange breaks most often when the coin jumps. Quotes and results are complete."),
    Case("fee_unit", "The fee is divided by 100 although the rate is already in dollars, so it all but vanishes.",
         "Buy one share of the side the coin has moved to when it moved $4 or more within 5 seconds. " + DELAY1, FEE,
         dict(seed=71, lag=2), dict(seed=72, lag=4), lambda ms: _taker(ms, fee=.07),
         "The exchange charges a buyer 0.07 x p x (1 - p) dollars for each share bought at price p.", also=["FEE_RATE = 0.07"]),
    Case("exit_without_delay", "The delay is applied to the entry and forgotten for the stop-loss sale, which then gets the old, better bid.",
         "Buy one Up share after a minute and hold it, but sell when the coin falls by more than $3 within 2 seconds. Every order is matched DELAY seconds after its decision, at the quote that stands there.", EXIT,
         dict(seed=81, lag=2, half=0.0), dict(seed=82, lag=2, shift=-.07, until=100), _exit),
    Case("others_shares_counted", "The script takes the full offer it saw last, although others had already bought from it before our order arrived.",
         "Buy up to 50 shares whenever the offer is 1c or more under the fair price. Our order arrives DELAY seconds after the book was seen and gets what is then left of the offer at that price.", TAKEN,
         dict(seed=91, lag=3, half=.01, pick_off=.9), dict(seed=92, lag=6, half=.0, pick_off=.5), _taken,
         "`prints` lists every public trade; side \"buy\" means that somebody bought from the offer at that price. Our own orders are not in it. `ask_size[t]` is the offer at the beginning of second t, and it is not refilled within the delay."),
    Case("trades_not_independent", "Fourteen purchases in one market share one result, but the error is computed as if each were independent.",
         "Test whether buying the leading side at the middle price earns money, by a t-value above 2.", TSTAT,
         dict(seed=215, n=250), dict(seed=102, n=250, lag=20), _tstat, also=["error = statistics.stdev"]),
    Case("hit_rate_times_average", "Hit rate times the average of ALL orders is not what is earned: the offers that were gone were the good ones.",
         "Report the average profit for each order sent, when some offers are gone before the order arrives. An order that finds no offer earns 0.", MISSED,
         dict(seed=111, lag=2, pick_off=.75), dict(seed=112, lag=6, pick_off=.3), _missed),
    Case("pleasant_fills_only", "A resting bid is only filled by sales at exactly its price; sales that ran through it, the bad fills, are ignored.",
         "Measure what a resting bid gains. It is filled by the first public sale at its price or lower, at its own price.", SWEEP,
         dict(seed=121, n=6000), dict(seed=122, n=6000, half=.05), _sweep,
         "A public sale is printed at the best bid of that second. When the price falls through several levels at once, the sale is printed at the lowest one. A bid that stands higher would have been hit first."),
]


# ---- rendering and running --------------------------------------------------------------------------------------------
def render(case, buggy):
    """(source, line numbers that name the bug)"""
    src, lines = HEAD + case.template, set()
    out = []
    for i, l in enumerate(src.rstrip("\n").split("\n"), 1):
        k = re.search(r"\[\[(.*?) \|\| (.*)\]\]", l)
        if k:
            l = l[: k.start()] + k.group(1 if buggy else 2) + l[k.end():]
            lines.add(i)
        elif any(a in l for a in case.also):
            lines.add(i)
        out.append(l)
    return "\n".join(out), sorted(lines) if buggy else []


@lru_cache(maxsize=4)
def _world(key):
    return world.make(**dict(key))


def markets(case, buggy):
    return _world(tuple(sorted((case.bad_world if buggy else case.good_world).items())))


def run(case, buggy, ms=None):
    """runs the script exactly as it is shown; returns what it prints"""
    b = io.StringIO()
    with contextlib.redirect_stdout(b):
        exec(compile(render(case, buggy)[0], case.name, "exec"), {"markets": ms if ms is not None else markets(case, buggy)})
    return b.getvalue().strip()


def headline(text):
    """the number the script boasts with"""
    m = re.search(r"t = (-?[\d.]+)", text) or re.search(r"([+-][\d.]+)c", text)
    return float(m.group(1))
