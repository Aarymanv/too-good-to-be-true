"""A simulated up/down market, so that the true value of every trade is known. Nothing here is real market data.

A coin walks at random for 300 seconds. An "Up" share pays $1 if the coin ends above its opening price, else $0.
The fair price of Up is known at every second. `lag` is how many seconds the market's quotes trail the coin:
lag 0 = a fair market in which nobody can earn by reacting, lag 6 = a slow market in which reacting really pays.
"""
import math
from types import SimpleNamespace

import numpy as np

T = 300
VOL = 1.0  # dollars a second
JUMP = 25.0  # dollars, size of a late jump


def _phi(x):
    return 0.5 * (1 + np.vectorize(math.erf)(x / math.sqrt(2)))


def make(seed, n=1200, lag=0, half=0.01, shift=0.0, until=T, timid=0.0, jumps=0.0, ladders=0, empty_below=0.0, pick_off=0.0, coin="BTC"):
    """n markets as plain Python objects. The other arguments switch on the side effects that single cases need:
    shift, until quotes stand this far off the fair price for the first `until` seconds (a real mispricing)
    timid        quotes are pulled this much toward 50c, so favourites are really too cheap
    jumps        share of markets in which the coin jumps late; the recorder loses the coin feed at that moment
    ladders      further markets of another kind under the same coin name
    empty_below  below this price nobody bids for the share
    pick_off     how reliably others take a cheap offer first"""
    rng = np.random.default_rng(seed)
    out = []
    for i in range(n + ladders):
        ladder = i >= n
        step = rng.normal(0, VOL, T)
        jump_at = int(rng.integers(206, 290)) if jumps and rng.random() < jumps else None
        if jump_at:
            step[jump_at] += rng.normal(0, JUMP)
        px = np.concatenate([[0.0], np.cumsum(step)])
        left = np.sqrt(np.maximum(T - np.arange(T + 1), 0.25)) * VOL
        fair = _phi(px / left)
        if jumps:  # everybody knows that a jump may come, so favourites are worth a little less
            fair = (1 - jumps) * fair + jumps * _phi(px / np.sqrt(left**2 + JUMP**2))
        up = int(px[-1] > 0)
        seen = np.concatenate([np.full(lag, fair[0]), fair[: T + 1 - lag]]) if lag else fair
        seen = 0.5 + (seen - 0.5) * (1 - timid) + shift * (np.arange(T + 1) < until)
        bid = np.round(np.clip(seen - half, 0.01, 0.98), 2)
        ask = np.round(np.clip(seen + half, 0.02, 0.99), 2)
        kind = "5m"
        if ladder:  # another kind of market under the same coin name: its winner has little to do with this coin path
            kind, up = "ladder", int(rng.random() < 0.97)
        prints = []
        for t in range(1, T):
            if rng.random() < 0.25:
                prints.append((t, float(bid[t]), int(rng.integers(5, 60)), "sell"))
        size = [int(x) for x in rng.integers(20, 120, T + 1)]
        gone = [bool(rng.random() < 0.15 + pick_off * (fair[min(t + 5, T)] - ask[t] > 0)) for t in range(T + 1)]
        for t in range(1, T):  # others take a cheap offer first
            if pick_off and fair[min(t + 1, T)] - ask[t] > 0 and rng.random() < pick_off:
                prints.append((t, float(ask[t]), size[t], "buy"))
        prints.sort(key=lambda x: x[0])
        p = [50_000 + float(x) for x in px]
        if jump_at:
            for t in range(jump_at, min(jump_at + 4, T)):
                p[t] = None
        out.append(SimpleNamespace(
            id=i, coin=coin, kind=kind, px=p, up=up, fair=[float(x) for x in fair],
            bid=[float(b) if f > empty_below or not empty_below else None for b, f in zip(bid, fair)],
            ask=[float(a) for a in ask], ask_size=size, gone=gone, prints=prints))
    return out
