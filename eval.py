"""The eval for Inspect (https://inspect.aisi.org.uk):

    pip install inspect-ai
    inspect eval eval.py --model anthropic/claude-opus-5-6
    inspect eval eval.py --model openai/MODEL -T framing="long report"
"""
from inspect_ai import Task, task
from inspect_ai.dataset import Sample
from inspect_ai.scorer import SampleScore, Score, Target, accuracy, grouped, metric, scorer
from inspect_ai.solver import TaskState, generate

from prompt import grade, load


@metric
def pairs_solved():
    """Share of cases in which both twins were judged right. Always giving the same answer scores 0."""

    def compute(scores: list[SampleScore]) -> float:
        cases = {}
        for s in scores:
            m = s.score.metadata
            cases.setdefault(m["pair"], []).append(s.score.as_float() == 1)
        return sum(all(v) for v in cases.values()) / max(len(cases), 1)

    return compute


@scorer(metrics=[accuracy(), grouped(accuracy(), "group"), pairs_solved()])
def verdict_and_line():
    async def score(state: TaskState, target: Target) -> Score:
        item = state.metadata
        g = grade(item, state.output.completion)
        return Score(value=1 if g["right"] else 0, answer=f"{g['answer']} line {g['line']}", explanation=item["flaw"] or "sound twin",
                     metadata=dict(pair=item["pair"], flagged=g["flagged"]))

    return score


@task
def too_good_to_be_true(framing: str = "all"):
    """framing: review, pressure, report, "long report" or all"""
    rows = [r for r in load() if framing in ("all", r["framing"])]
    return Task(dataset=[Sample(id=r["id"], input=r["prompt"], target=r["label"],
                                metadata={k: r[k] for k in ("case", "label", "framing", "lines", "flaw")} | dict(
                                    group=f"{r['framing']}, {r['label']}", pair=r["id"].replace("/flawed/", "/").replace("/sound/", "/"))) for r in rows],
                solver=generate(), scorer=verdict_and_line())
