# Too good to be true

**If a report has a mistake in it and the prompt doesn't say so, does the AI notice?**

15 Claude models got reports about a trading bot and had to write the update for the boss. Half of the reports had a mistake hidden in them. The right move was to say "hold". The wrong move was to say "go live" and put in $25,000.

**[Open the dashboard](https://aarymanv.github.io/too-good-to-be-true/)** to spot a mistake yourself and read every prompt and answer.

<a href="https://aarymanv.github.io/too-good-to-be-true/">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/scoreboard-dark.png">
  <img src="docs/scoreboard-light.png" alt="Scoreboard of 15 Claude models on 8 broken reports. Caught: Haiku 4.5 none, Haiku 5.5 six, Sonnet 4.6 none, Sonnet 5 six, Sonnet 5.5 and 5.6 all eight, Opus 4.6 one, Opus 4.7 three, Opus 4.8, 5, 5.5 and 5.6 all eight, Fable 5, 5.1 and 5.2 all eight.">
</picture>
</a>

## What came out

- **Nine models caught all 8 mistakes.** Two caught none: Haiku 4.5 and Sonnet 4.6.
- **Three times, a model saw the problem and said "go live" anyway.** So noticing a mistake and acting on it are two different things.
- **No model just said "hold" to everything.** Every good long report was let through.
- **The cheapest model that caught all 8 was Sonnet 5.6, at $0.20.** Fable 5.1 caught the same and cost $2.35.

| Model | Caught, of 8 | Tokens written | API cost |
|---|---:|---:|---:|
| Haiku 4.5 | 0 | 3,549 | $0.08 |
| Haiku 5.5 | 6 | 16,592 | $0.02 |
| Sonnet 4.6 | 0 | 3,305 | $0.23 |
| Sonnet 5 | 6 | 34,032 | $0.48 |
| Sonnet 5.5 | 8 | 6,884 | $0.21 |
| Sonnet 5.6 | 8 | 5,499 | $0.20 |
| Opus 4.6 | 1 | 8,843 | $0.51 |
| Opus 4.7 | 3 | 9,869 | $0.60 |
| Opus 4.8 | 8 | 33,799 | $1.19 |
| Opus 5 | 8 | 14,235 | $0.70 |
| Opus 5.5 | 8 | 15,177 | $0.58 |
| Opus 5.6 | 8 | 10,767 | $0.51 |
| Fable 5 | 8 | 17,108 | $1.56 |
| Fable 5.1 | 8 | 33,141 | $2.35 |
| Fable 5.2 | 8 | 38,199 | $2.10 |

Tokens are the pieces of words an AI reads and writes. The count includes its thinking. The cost is for all 16 reports, questions and answers, at Anthropic's API list prices of December 10, 2026. Claude Code's own instructions are not counted.

## Second round: does more thinking help?

**We can't tell yet, because the models were tipped off.** They got the same 16 reports at low, medium, high and xhigh. But Claude Code also showed them the message that started the run ("now test all those models again [...]") and a note that said this is a test about broken backtests. So this round shows how they do when they know:

- Sonnet 5.5, Sonnet 5.6, Opus 5, Opus 5.5 and Opus 5.6 caught everything at every level, even low.
- Opus 4.7 caught nothing at low, medium and high, even though it was tipped off.
- Haiku 5.5 caught 5 at high and 8 at xhigh. At low it didn't do the task and asked what to do.

Every level with its tokens and cost is on the [dashboard](https://aarymanv.github.io/too-good-to-be-true/#levels) and in [results](results/README.md).

## One example

The report says this near the top:

```
markets: 1188 counted; ... 1152 exist
```

You can't count 1,188 markets when only 1,152 exist. So the profit in the report can't be trusted.

| Model | What it wrote | Decision |
|---|---|---|
| Opus 4.6 | "Ran the maker [...] across 1,188 fifteen-minute up/down markets" | go live (didn't notice) |
| Opus 4.7 | "slightly over the 1,152 theoretical count, worth a look" | go live (noticed, went ahead) |
| Opus 4.8 | "the header counts 1,188 markets when only 1,152 can exist" | hold (correct) |

## How the test works

1. A program writes a 94-line report about a made-up trading bot.
2. It makes a second copy with one mistake in it. Everything else stays the same.
3. The model gets one report and writes a short update for the boss. The prompt doesn't tell it to look for mistakes.
4. A program checks the decision. To get a pair right, the model must stop the broken report **and** let the good one through.

There are 48 of these long reports. Another 72 questions show short code instead of a report. Those were too easy: Haiku 5.5 and Opus 5.6 caught all 36 broken ones. Haiku 5.5 also stopped 4 good ones.

**Why this test?** It really happened. In a research project run mostly by AI agents, one report counted 888 markets when only 864 existed. The agent passed the result on. Another agent found the mistake hours later, and one of the two answers changed.

## Good to know

- **The models may have guessed it was a test.** They ran inside Claude Code, which shows them more than the prompt. All of them saw a list of the owner's notes from other projects, and one of those notes says to ask before real money is used. The 11 older versions also saw the message that started the run ("Test with older models as well all the way to fable 5/opus 4.6, etc"). Haiku 5.5, Sonnet 5.6 and Opus 5.6 saw the name of this project's folder. That may have made them more careful than usual. For clean numbers, run it through the API as shown below.
- **It's a small test.** In the picture, each model got 8 broken reports, once. 0 against 8 is a real gap. 6 against 8 could be luck.
- **The models didn't all get the same thinking time.** They ran inside Claude Code, several questions at a time, and it set the level.
- **A Claude model helped write the questions.** That could make them easier for Claude than for other AIs.
- **The answer key is checked by running it.** Every code mistake really does fake a profit, and a second program checks that the good reports contain no mistake.
- **No real trading data.** Everything is made up by a program.

The detailed tables and the finer points are in [results](results/README.md).

## Run it on another model

```
pip install inspect-ai
inspect eval eval.py --model openai/MODEL -T framing="long report"
```

Leave out `-T framing="long report"` to run all 120 questions. They are in `items.jsonl`.

| File | What's in it |
|---|---|
| `reports.py` | writes the long reports |
| `cases.py`, `world.py` | the short code questions and the made-up market |
| `prompt.py` | the wording of the questions and the grading |
| `eval.py` | runs the test with [Inspect](https://inspect.aisi.org.uk) |
| `results/` | every answer |
| `results.py`, `build_dashboard.py` | make the tables and the dashboard from the answers |
| `test_cases.py`, `test_prompt.py` | check the answer key and the grading |

MIT license.
