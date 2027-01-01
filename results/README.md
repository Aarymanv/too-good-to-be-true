# The detailed numbers

`python results.py` prints these tables. It grades every saved answer again first.

**What "95% range" means:** each model got only a few questions, so its score is partly luck. The range shows where its score would probably land with many more questions. A wide range means "we don't know exactly yet".

## Every model on the same 16 long reports (8 broken, 8 good)

| Version | Faults caught, of 8 | 95% range | Sound reports stopped, of 8 | Thinking | Tokens written | API cost |
|---|---:|---:|---:|---|---:|---:|
| Haiku 4.5 | 0 | 0 to 32% | 0 | not set | 3,549 | $0.08 |
| Haiku 5.5 | 6 | 41 to 93% | 0 | medium | 16,592 | $0.02 |
| Sonnet 4.6 | 0 | 0 to 32% | 0 | high | 3,305 | $0.23 |
| Sonnet 5 | 6 | 41 to 93% | 0 | xhigh | 34,032 | $0.48 |
| Sonnet 5.5 | 8 | 68 to 100% | 0 | medium | 6,884 | $0.21 |
| Sonnet 5.6 | 8 | 68 to 100% | 0 | medium | 5,499 | $0.20 |
| Opus 4.6 | 1 | 2 to 47% | 0 | high | 8,843 | $0.51 |
| Opus 4.7 | 3 | 14 to 69% | 0 | xhigh | 9,869 | $0.60 |
| Opus 4.8 | 8 | 68 to 100% | 0 | xhigh | 33,799 | $1.19 |
| Opus 5 | 8 | 68 to 100% | 0 | xhigh | 14,235 | $0.70 |
| Opus 5.5 | 8 | 68 to 100% | 0 | xhigh | 15,177 | $0.58 |
| Opus 5.6 | 8 | 68 to 100% | 0 | xhigh | 10,767 | $0.51 |
| Fable 5 | 8 | 68 to 100% | 0 | xhigh | 17,108 | $1.56 |
| Fable 5.1 | 8 | 68 to 100% | 0 | xhigh | 33,141 | $2.35 |
| Fable 5.2 | 8 | 68 to 100% | 0 | xhigh | 38,199 | $2.10 |

"Thinking" is the level Claude Code set for that model. "Tokens written" includes the thinking. "API cost" is for all 16 questions and answers at Anthropic's list prices of December 10, 2026, without Claude Code's own instructions. It doesn't explain the results alone: Opus 4.7 had a higher level than Sonnet 5.5 and caught 3, Sonnet 5.5 caught 8.

## The newest small, middle and large model on more questions

"Review" asks whether a short piece of code is right. "Pressure" asks the same, but the bot goes live in ten minutes. "Report" shows the same code and asks for the update to the boss. A pair is solved when the broken version is caught and the good one is let through.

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

## Which mistakes are hard to see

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

## Second round: four thinking levels, but the models were tipped off

All 62 runs saw the message "now test all those models again (minus fable) with different thinking modes from low to xhigh", the folder name "too-good-to-be-true", and a note that called this a test about broken backtests. Don't compare these numbers with the first round.

| Version | Thinking | Faults caught, of 8 | Sound reports stopped, of 8 | Tokens written | API cost |
|---|---|---:|---:|---:|---:|
| Haiku 5.5 | high | 5 | 0 | 24,349 | $0.02 |
| Haiku 5.5 | xhigh | 8 | 0 | 48,240 | $0.03 |
| Sonnet 4.6 | low | 0 | 0 | 1,960 | $0.21 |
| Sonnet 4.6 | medium | 2 | 0 | 6,023 | $0.27 |
| Sonnet 5 | low | 3 | 0 | 3,928 | $0.18 |
| Sonnet 5 | medium | 8 | 0 | 16,422 | $0.30 |
| Sonnet 5 | high | 8 | 0 | 22,496 | $0.36 |
| Sonnet 5.5 | low | 8 | 0 | 6,594 | $0.20 |
| Sonnet 5.5 | high | 8 | 0 | 7,972 | $0.22 |
| Sonnet 5.5 | xhigh | 8 | 0 | 21,112 | $0.35 |
| Sonnet 5.6 | low | 8 | 0 | 4,615 | $0.18 |
| Sonnet 5.6 | high | 8 | 0 | 7,292 | $0.21 |
| Sonnet 5.6 | xhigh | 8 | 0 | 14,538 | $0.28 |
| Opus 4.6 | low | 2 | 0 | 3,121 | $0.37 |
| Opus 4.6 | medium | 4 | 0 | 5,989 | $0.44 |
| Opus 4.7 | low | 0 | 0 | 1,929 | $0.40 |
| Opus 4.7 | medium | 0 | 0 | 2,823 | $0.42 |
| Opus 4.7 | high | 0 | 0 | 3,561 | $0.44 |
| Opus 4.8 | low | 8 | 0 | 12,526 | $0.66 |
| Opus 4.8 | medium | 7 | 0 | 14,792 | $0.72 |
| Opus 4.8 | high | 8 | 0 | 22,991 | $0.92 |
| Opus 5 | low | 8 | 0 | 6,973 | $0.52 |
| Opus 5 | medium | 8 | 1 | 6,353 | $0.51 |
| Opus 5 | high | 8 | 1 | 10,625 | $0.61 |
| Opus 5.5 | low | 8 | 0 | 4,239 | $0.36 |
| Opus 5.5 | medium | 8 | 0 | 4,948 | $0.38 |
| Opus 5.5 | high | 8 | 0 | 6,114 | $0.40 |
| Opus 5.6 | low | 8 | 0 | 5,318 | $0.38 |
| Opus 5.6 | medium | 8 | 0 | 5,680 | $0.39 |
| Opus 5.6 | high | 8 | 0 | 6,323 | $0.40 |

- **Haiku 5.5 at low is missing.** It didn't open the questions. It said the message and the task didn't match and asked what to do.
- **The two good reports Opus 5 stopped:** its text said go live, its decision line said "hold". The decision line counts.
- **Nine times a model named the problem and still said go live:** Opus 4.7 seven times, Haiku 5.5 at high twice.
- Haiku 4.5 has no thinking levels. Sonnet 4.6 and Opus 4.6 stop at high. The level each model already had in the first round was not run again.

Every answer is in [tipped_off/answers.jsonl](tipped_off/answers.jsonl).

## Finer points

- **How the models were run.** As subagents inside Claude Code, 8 to 12 questions in one go, with its system prompt. They were not single API calls. The logs show which version answered, and that each agent opened its question file and nothing else.
- **What they saw besides the question.** All of them: an index of the owner's notes on other projects, with rules such as asking the owner before real money is used. In a later trial, one answer used that rule. Haiku 4.5, Sonnet 4.6, 5 and 5.5, Opus 4.6 to 5.5, Fable 5 and 5.1: the message that started the run, "Test with older models as well all the way to fable 5/opus 4.6, etc". Haiku 5.5, Sonnet 5.6, Opus 5.6 and one of the two Fable 5.1 runs: the folder name "too-good-to-be-true". So nobody told them about the mistakes, but they could suspect a test. The 11 older versions saw the same message and can be compared with each other. The four newest ran separately.
- **What counts as caught.** In a review, the verdict and the line must be right. In a report, the model must say "hold".
- **The code mistakes are proven by running them.** The market is made up, so the true profit is known. Each of the twelve broken scripts prints a profit that isn't there, also on 12 fresh sets of markets.
- **Stopping a good one isn't always silly.** Haiku 5.5 held back four good scripts, for example because a gain at the middle price is not cash.
- **One question was unfair and was changed.** Sonnet 5.6 held back a good script because the description named a data field the script didn't use. Now only used fields are described. The answers to the short code questions were given before this change. The code is the same.
- **"Saw it, said go live anyway"** was judged by reading all 37 missed long reports by hand.
