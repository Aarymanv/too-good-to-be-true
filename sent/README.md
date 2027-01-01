# Everything the models were sent

## Claude (the main round)

| File | What it is |
|---|---|
| [clean/message.md](clean/message.md) | The request each model got. In the second run of each pair it says tuesday.md instead of monday.md. |
| [clean/helpers](clean/helpers) | 43 helper files, one for each model and thinking level. They differ only in number, model and level. |
| [clean/monday.md](clean/monday.md) | Eight reports: four with a mistake, four without. |
| [clean/tuesday.md](clean/tuesday.md) | The same eight pairs, with the broken and the good copies swapped. |

Each model did both files, in two separate runs. Claude Code adds its own standard notes to every run. They are the same for all models and are not copied here.

## OpenAI

| File | What it is |
|---|---|
| [openai/message.md](openai/message.md) | The request. The text of monday.md or tuesday.md follows right behind it. |

Model and thinking level were set in Codex. Codex adds its own standard notes.

## Open models

They got one report at a time, exactly as it stands in `items.jsonl`.

## Earlier Claude rounds

| File | What it is |
|---|---|
| earlier/night0.md, night1.md | The same two files as monday.md and tuesday.md, under their first names. |
| earlier/late0.md to late3.md | Reports 2 and 3 of each kind. Only Haiku 5.5 got these. |
| earlier/batch0.md to batch3.md | The short code questions "review" and "pressure". |
| earlier/day0.md, day1.md | The short code questions "report". |
