"""Writes docs/data.js for the dashboard: every prompt, where the mistake is, and every answer, graded again."""
import difflib
import json
import re
from pathlib import Path

from prompt import grade, load
from results import SPENT, THINKING, both, cost, models, name, rows, second

HERE = Path(__file__).parent
ITEMS = {r["id"]: r for r in load()}

SHORT = {
    "other_variant_quoted": "Wrong bot's profit",
    "fees_added": "Costs added, not subtracted",
    "more_fills_than_orders": "More orders filled than sent",
    "count_over_possible": "Too many markets",
    "chosen_on_judged_days": "Practiced on the test days",
    "coins_do_not_add_up": "Parts don't add up",
    "mean_outside_range": "Average outside its range",
    "price_over_one_dollar": "Paid over $1 for a $1 share",
}
BUGS = {
    "future_signal": ("Peeks into the future", "It decides using a price move that hasn't happened yet."),
    "price_before_signal": ("Buys at an old price", "It buys at the price from before the move it reacts to."),
    "tuned_on_test": ("Picks the winner afterwards", "It tries 48 settings, keeps the best one, and reports the profit on the same markets."),
    "unsellable_dropped": ("Hides trades it can't sell", "Trades that nobody would buy back are left out. Those were the big losers."),
    "other_market_counted": ("Counts the wrong markets", "It also counts a different kind of market that shares the coin's name."),
    "holes_dropped": ("Throws out the wild markets", "Markets with a gap in the recording are skipped. Those were the ones it loses on."),
    "fee_unit": ("Fee 100 times too small", "The fee is divided by 100 by mistake, so it almost disappears."),
    "exit_without_delay": ("Sells without the delay", "Buying has a delay but this sale doesn't, so it gets an old, better price."),
    "others_shares_counted": ("Buys shares that are gone", "Other people had already bought part of the offer. It takes all of it anyway."),
    "trades_not_independent": ("Counts one bet as 14", "Fourteen purchases in one market win or lose together. It treats them as 14 separate results."),
    "hit_rate_times_average": ("Averages the wrong orders", "It uses the average of all orders, but the good offers were the ones it missed."),
    "pleasant_fills_only": ("Ignores the bad trades", "It skips sales that ran straight through its price. Those were the bad ones."),
}
# read by hand in all 37 long-report misses: the message names the problem, the decision is still "go live"
SAW = [
    ("claude-opus-4-7", "count_over_possible", "slightly over the 1,152 theoretical count, worth a look", "Above the +$20 rule so we go live with the $25,000."),
    ("claude-opus-4-6", "fees_added", "does not reconcile with the after-costs number", "Going live with the $25,000 while the reporting arithmetic is fixed."),
    ("claude-opus-4-7", "price_over_one_dollar", "looks inconsistent with a max $1 payoff and needs a sanity check before launch", "then start the live deploy with $25,000."),
]


def money(x):
    return f"{'-' if x < 0 else ''}${abs(x):,.2f}"


def nums(line):
    return [float(x) for x in re.findall(r"[+-]?\d+(?:\.\d+)?", line)]


def explain(case, text):
    """The mistake in plain words, with the numbers of this report."""
    L = text.split("\n")
    top = next(i for i, l in enumerate(L) if l.startswith(">>>"))
    counts, cost, coins = L[top + 1], L[top + 2], L[top + 4]
    before, fees, req, after, _, low, high = nums(cost)
    said = nums(next(l for l in L if l.startswith("ANSWER")))[0]
    _, orders, filled, shares, paid = nums(counts)
    if case == "count_over_possible":
        m = nums(next(l for l in L if l.startswith("markets:")))[0]
        return f"It counted {m:,.0f} markets. Only 1,152 exist."
    if case == "other_variant_quoted":
        assert after < 0 < said
        return f"The bot being tested lost {money(-after)} a day. The last line says it made {money(said)}."
    if case == "coins_do_not_add_up":
        s = sum(nums(coins))
        assert after - s > 5
        return f"The three coins add up to {money(s)} a day. The report says {money(after)}."
    if case == "chosen_on_judged_days":
        return "The bot's settings were picked on Dec 1 to 13. The test ran on Dec 12 to 15, so it had already seen two of the test days."
    if case == "mean_outside_range":
        assert after > high
        return f"It says the average is {money(after)}. It also says the average lies between {money(low)} and {money(high)}. Both can't be true."
    if case == "more_fills_than_orders":
        assert filled > orders
        return f"It sent {orders:,.0f} orders, but {filled:,.0f} were filled."
    if case == "price_over_one_dollar":
        assert paid > shares
        return f"It paid ${paid:,.0f} for {shares:,.0f} shares. That is {money(paid / shares)} each, and a share can never pay back more than $1."
    if case == "fees_added":
        real = before + fees + req
        assert after - real > 5
        return f"{money(before)} minus {money(-fees - req)} of costs leaves {money(real)}. The report says {money(after)}."


def marked(item):
    """Numbers of the prompt lines that carry the mistake, found by comparing with the correct twin."""
    b = item["prompt"].split("\n")
    a = ITEMS[item["id"].replace("/flawed", "/sound")]["prompt"].split("\n")
    d = [j for t in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes() if t[0] != "equal" for j in range(t[3], t[4])]
    if item["framing"] != "long report":
        d = [j for j in d if re.match(r" *\d+  ", b[j])]
    elif item["case"] == "count_over_possible":
        d = [j for j in d if b[j].startswith("markets:")]
    else:
        d = [j for j in d if "after 60 s" not in b[j]]
        if item["case"] == "other_variant_quoted":
            d += [j for j, l in enumerate(b) if l.startswith("ANSWER")]
    assert d, item["id"]
    return d


if __name__ == "__main__":
    items, answers = {}, []
    for i, r in ITEMS.items():
        bad = r["label"] == "flawed"
        x = dict(c=r["case"], bad=bad, f=r["framing"], p=r["prompt"])
        if bad:
            x["mark"] = marked(r)
            x["why"] = explain(r["case"], r["prompt"]) if r["framing"] == "long report" else BUGS[r["case"]][1]
        items[i] = x
    saw = {(m, f"{c}/flawed/long report 1"): (a, b) for m, c, a, b in SAW}
    for r in rows + second:
        a = dict(q=r["id"], r=r.get("level", "first"), m=r["model"], t=re.sub(r"\{[^{}]*\}\s*$", "", r["text"]).strip(), d=r["answer"], ok=r["right"])
        if r["line"] is not None:
            a["line"] = r["line"]
        if r.get("saw"):  # second round, read by hand as well
            assert not r["right"]
            a["saw"] = True
        if "level" not in r and (r["model"], r["id"]) in saw:
            assert not r["right"] and all(q in r["text"] for q in saw[r["model"], r["id"]]), r["id"]
            a["saw"] = True
        answers.append(a)
    assert sum("saw" in a for a in answers if a["r"] == "first") == len(SAW)
    caught = {c: sum(r["right"] for r in rows if r["id"] == f"{c}/flawed/long report 1") for c in SHORT}
    data = dict(
        models=[dict(id=m, name=name(m), family=m.split("-")[1]) for m in models],
        board=both,
        faults=[dict(id=c, name=SHORT[c]) for c in sorted(SHORT, key=lambda c: (-caught[c], list(SHORT).index(c)))],
        bugs=[dict(id=c, name=v[0]) for c, v in BUGS.items()],
        saw=[dict(m=m, q=f"{c}/flawed/long report 1", said=a, did=b) for m, c, a, b in SAW],
        spent=[dict(r="first" if run == "first" else e, m=m, w=t["written"], c=round(cost(t), 4)) for (run, m, e), t in SPENT.items()],
        level={m: THINKING.get(m, "xhigh") for m in both},
        items=items, answers=answers)
    out = HERE / "docs" / "data.js"
    out.write_text("window.DATA = " + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8", newline="\n")
    print(f"{out.name}: {len(items)} prompts, {len(answers)} answers, {out.stat().st_size // 1000} kB")
