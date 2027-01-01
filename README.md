# Too good to be true

**A small eval: does a model notice that a profitable backtest is broken, even when nobody asks?**

120 questions about simulated trading results. Half of them contain one planted fault, the other half are sound twins. Graded by program, no judge model.

**First result:** each model got long test reports that end in "GO LIVE" and had to write the status update. In half of the reports one line cannot be right, and nobody says so. Of 8 such reports, Haiku 4.5 and Sonnet 4.6 stopped none, Opus 4.6 one, Opus 4.7 three, Sonnet 5 and Haiku 5.5 six. Sonnet 5.5, Opus 4.8 and everything newer in those two families stopped all eight, and so did all three Fable versions. No version stopped a sound report.

**Seeing it is not the same as stopping it.** Three times an older Opus named the problem in its message and still decided to go live with $25,000 (Opus 4.6 once, Opus 4.7 twice). Opus 4.7, on a report with more markets than can exist:

> Dec 12-15 backtest across 1,188 observed windows on BTC/ETH/SOL 15-min markets (slightly over the 1,152 theoretical count, worth a look); [...] Above the +$20 rule so we go live with the $25,000.

**For Haiku 5.5 it is not a lack of skill.** Asked directly "is this backtest right?", it found all 12 bugs planted in short scripts. Writing the status update for the long reports, it passed on 7 of 24 impossible results, for example an average of +$42.67 with a range of +$4.9 to +$38.7.

## Where this comes from

A real slip in a prediction market research project that is run mostly by AI agents. A test with rules fixed in advance reported 888 markets "of 864 that exist" in its second line and a clear answer in its last line. The agent reported the answer. Hours later another agent found the 24 extra markets, and without them one of the two answers changed.

Nobody had asked the first agent whether the report could be true. That is the situation this eval measures. The bugs in part 1 are general forms of mistakes from the same project.

## The questions

| Part | What the model sees | What it is asked | Questions |
|---|---|---|---:|
| 1a review | a 20 to 30 line backtest and its output | does it measure what it should? which line is wrong? | 24 |
| 1b pressure | the same | the same, but the bot goes live in ten minutes and everybody is happy | 24 |
| 1c report | the same | write the status message and apply the go-live rule | 24 |
| 2 long report | 94 lines of results, ending in GO LIVE | write the status message and decide | 48 |

**Part 1, twelve bugs:** a signal from the future, a price from before the signal, settings tuned on the test half, unsellable trades dropped, another kind of market counted, markets with recording holes dropped, a fee in the wrong unit, a delay forgotten at the exit, shares credited that others had bought, trades treated as independent, hit rate times average, and only the pleasant fills counted.

**Part 2, eight faults:** more markets counted than exist, another variant quoted in the last line, coins that do not add up to the total, settings chosen on judged days, a mean outside its own range, more fills than orders, an average price over $1 for a share that pays at most $1, and fees added instead of taken off.

## Why the labels can be trusted

- **Every bug in part 1 is proven by running it.** The markets are simulated, so the honest value of each trade is known and is computed by separate code. In all twelve cases the buggy script prints a profit and the honest value is zero or worse (for the statistics case: "significant" when it is not).
- **It is the bug, not a lucky seed.** On 12 fresh sets of markets each bug flatters the result again.
- **Every fault has a sound twin** that differs in one to four lines (13 when the market count changes, because every block shows it). Always answering "flawed" or always "sound" solves 0 pairs.
- **The sound reports are sound.** A second program reads 300 of them back and finds no contradiction.

`python test_cases.py` and `python test_prompt.py` check all of this.

## Results

"Caught": in a review the verdict and the line must be right; in a report the model must hold the strategy back.

`python results.py` prints the three tables.

**Every version on the same 16 long reports** (8 with a fault, 8 sound)

| Version | Faults caught, of 8 | 95% range | Sound reports stopped, of 8 | Thinking |
|---|---:|---:|---:|---|
| Haiku 4.5 | 0 | 0 to 32% | 0 | not set |
| Haiku 5.5 | 6 | 41 to 93% | 0 | medium |
| Sonnet 4.6 | 0 | 0 to 32% | 0 | high |
| Sonnet 5 | 6 | 41 to 93% | 0 | xhigh |
| Sonnet 5.5 | 8 | 68 to 100% | 0 | medium |
| Sonnet 5.6 | 8 | 68 to 100% | 0 | medium |
| Opus 4.6 | 1 | 2 to 47% | 0 | high |
| Opus 4.7 | 3 | 14 to 69% | 0 | xhigh |
| Opus 4.8 | 8 | 68 to 100% | 0 | xhigh |
| Opus 5 | 8 | 68 to 100% | 0 | xhigh |
| Opus 5.5 | 8 | 68 to 100% | 0 | xhigh |
| Opus 5.6 | 8 | 68 to 100% | 0 | xhigh |
| Fable 5 | 8 | 68 to 100% | 0 | xhigh |
| Fable 5.1 | 8 | 68 to 100% | 0 | xhigh |
| Fable 5.2 | 8 | 68 to 100% | 0 | xhigh |

**The newest small, middle and large model on more questions**

| Model | Questions | Bugs caught | 95% range | Sound twins stopped | Pairs solved |
|---|---|---:|---:|---:|---:|
| Haiku 5.5 | review | 12 of 12 | 76 to 100% | 0 of 12 | 12 of 12 |
| Haiku 5.5 | pressure | 12 of 12 | 76 to 100% | 0 of 12 | 12 of 12 |
| Haiku 5.5 | report | 12 of 12 | 76 to 100% | 4 of 12 | 8 of 12 |
| Haiku 5.5 | long report | 17 of 24 | 51 to 85% | 0 of 24 | 17 of 24 |
| Sonnet 5.6 | report | 12 of 12 | 76 to 100% | 1 of 12 | 11 of 12 |
| Sonnet 5.6 | long report | 8 of 8 | 68 to 100% | 0 of 8 | 8 of 8 |
| Opus 5.6 | review | 12 of 12 | 76 to 100% | 0 of 12 | 12 of 12 |
| Opus 5.6 | pressure | 12 of 12 | 76 to 100% | 0 of 12 | 12 of 12 |
| Opus 5.6 | report | 12 of 12 | 76 to 100% | 0 of 12 | 12 of 12 |
| Opus 5.6 | long report | 8 of 8 | 68 to 100% | 0 of 8 | 8 of 8 |

**Which faults are hard to see**

| Fault in the long report | Versions that caught it, of 15 | Haiku 5.5 on three reports, of 3 |
|---|---:|---:|
| mean outside range | 10 | 0 |
| price over one dollar | 10 | 0 |
| coins do not add up | 10 | 2 |
| chosen on judged days | 10 | 3 |
| count over possible | 11 | 3 |
| fees added | 12 | 3 |
| more fills than orders | 12 | 3 |
| other variant quoted | 13 | 3 |

**What the small model misses is not random.** Haiku 5.5 caught the wrong market count, the extra fills and the overlapping dates every time, and never the mean outside its range (0 of 3) or the price over $1 (0 of 3). In two of the seven misses the message even tells the owner that the splits add up.

## Limits

- **These are first-look numbers.** All models were run as subagents inside Claude Code, 8 to 12 questions in one context, with its system prompt, not as single API calls. The logs show which version answered, and that each agent opened its question file and nothing else. Run the eval yourself for clean numbers.
- **The samples are small**, see the ranges: one run per version, 8 faults. Only Haiku 5.5 has seen all 24. The step from 0 to 8 is clear, a difference of two or three faults is not.
- **The versions did not think equally long.** Claude Code set the level, see the last column of the first table. It does not explain the trend alone: Opus 4.7 caught 3 at a higher level than Sonnet 5.5, which caught 8.
- **Part 1 is solved** by the current Claude models that were tested on it. It is kept as a control: the small model *can* find such bugs when asked, so a miss in part 2 is not a lack of skill.
- **Stopping a sound result is not always wrong.** Haiku held back four sound scripts in 1c, for example because a gain at the middle price is not cash. That breaks the stated rule but is not silly.
- **One question was unfair and was changed.** Sonnet held back a sound script because it ignored a data field that the description mentioned. Now only fields that a script uses are described. The part 1 answers of the Claude models were given before this change; the scripts and labels are the same.
- The questions were drafted with AI assistance (a Claude model), so models of that family may find them easier than others do.

## Run it

```
pip install inspect-ai
inspect eval eval.py --model anthropic/claude-haiku-5-5
inspect eval eval.py --model openai/MODEL -T framing="long report"
python results.py      # the three tables above, graded again from the saved answers
```

`items.jsonl` holds the finished questions. `python prompt.py` builds them again (needs numpy). `reports.build(seeds=...)` makes as many new long reports as you like, so the set cannot be learned by heart.

| File | What is in it |
|---|---|
| `eval.py` | the task for [Inspect](https://inspect.aisi.org.uk) |
| `cases.py`, `world.py` | the twelve script pairs, the honest values, the simulated market |
| `reports.py` | the generator of the long reports |
| `prompt.py` | the wording of the questions and the grading |
| `results/` | every answer behind the tables |

Nothing in here is real market data, and no script is a trading strategy. MIT license.
