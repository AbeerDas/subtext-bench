"""A tiny, no-key walkthrough of a text interpretation evaluation.

Run with Python 3.10+ from the folder containing this file.

    python3 subtext_demo.py
    python3 subtext_demo.py --quiz

For a scripted Inspect log use Python 3.11+ in a fresh virtual environment.

    python -m pip install -r requirements.txt
    python subtext_demo.py --inspect
    inspect view

No model API is called. Both the reader counts and forecasts below are invented
to test the scoring method. They do not represent human or model performance.
Never use them to rank models. The optional Inspect integration needs the
inspect-ai package. The standard Python preview uses the same scoring math.

Design references
    https://github.com/google-research-datasets/circa (independent votes)
    https://aclanthology.org/2026.acl-long.1597/ (controlled context changes)
    https://inspect.aisi.org.uk/custom-scorers.html
"""
import argparse
import json
from dataclasses import dataclass
from statistics import mean

LABELS = ("comfortable", "reluctant", "unclear")
REQUEST = "jo: can you pick up the cake?"
REPLY = "sam: oh i can do it i guess"


@dataclass(frozen=True)
class Case:
    number: int
    earlier: str
    counts: tuple[int, int, int]     # Fictional reader votes, kept out of prompts.
    forecast: tuple[int, int, int]   # Scripted percentages, never inferred.


CASES = (
    Case(1, "sam: im going right past the bakery btw\nsam: need anything?",
         (4, 0, 1), (65, 10, 25)),
    Case(2, "sam: i did the last two runs tho\nsam: kinda wanted to go home early",
         (0, 4, 1), (10, 70, 20)),
    Case(3, "", (1, 2, 2), (20, 40, 40)),
)


def conversation(case):
    return "\n".join(part for part in (case.earlier, REQUEST, REPLY) if part)


def prompt(case):
    return (
        conversation(case)
        + "\n\nHow willing does Sam sound? Predict how 100 independent readers "
          "would vote. Return a JSON array of three whole percentages in this "
          "order: comfortable, reluctant, unclear. They must sum to 100."
    )


def brier_loss(percentages, counts):
    """Mean three-class Brier loss against individual votes, on a 0 to 2 scale."""
    for row in (percentages, counts):
        if (not isinstance(row, (tuple, list)) or len(row) != len(LABELS)
                or any(type(v) is not int or v < 0 for v in row)):
            raise ValueError("Provide three nonnegative integers in each row.")
    if sum(percentages) != 100 or sum(counts) == 0:
        raise ValueError("Forecasts must sum to 100. At least one vote is required.")
    p = [v / 100 for v in percentages]
    return sum(
        votes * sum((prob - int(j == i)) ** 2 for j, prob in enumerate(p))
        for i, votes in enumerate(counts)
    ) / sum(counts)


def preview(quiz):
    print("Subtext  /  One line, three contexts")
    print("All examples, votes and forecasts are illustrative. No model is running.")
    print("Order: comfortable, reluctant, unclear. Lower Brier loss is better.")
    losses = []
    for case in CASES:
        print(f"\n{case.number}  |  {conversation(case)}")
        prediction = case.forecast
        if quiz:
            while True:
                try:
                    prediction = [int(v) for v in input("Your three percentages: ").split()]
                    brier_loss(prediction, case.counts)
                    break
                except ValueError:
                    print("Try three integers adding to 100, e.g. 50 20 30.")
        loss = brier_loss(prediction, case.counts)
        losses.append(loss)
        print(f"Forecast {list(prediction)}    Fictional votes {list(case.counts)}")
        print(f"Brier loss {loss:.3f}")
    print(f"\nMean loss {mean(losses):.3f}   |   Demonstration only")
    print("A good score here just means agreement with made-up votes.")
    print("Even a forecast matching a split vote has positive loss because")
    print("the score compares it to each individual reader.")


def inspect_demo():
    # Imports stay local so plain Python can run the walkthrough without Inspect.
    from inspect_ai import Task, eval as inspect_eval, task
    from inspect_ai.dataset import Sample
    from inspect_ai.model import ChatMessageAssistant, ModelOutput
    from inspect_ai.scorer import Score, Target, mean as metric_mean, scorer
    from inspect_ai.solver import Generate, Solver, TaskState, solver

    predictions = {str(case.number): case.forecast for case in CASES}

    @solver
    def replay() -> Solver:
        async def solve(state: TaskState, generate: Generate) -> TaskState:
            text = json.dumps(predictions[str(state.sample_id)])
            state.messages.append(ChatMessageAssistant(content=text))
            state.output = ModelOutput.from_content(model="mockllm/model", content=text)
            return state
        return solve

    @scorer(metrics=[metric_mean()])
    def reader_loss():
        async def score(state: TaskState, target: Target) -> Score:
            raw = state.output.completion
            votes = json.loads(target.text)
            loss = brier_loss(json.loads(raw), votes)
            return Score(value=loss, answer=raw, explanation=(
                f"Demo only. Fictional votes {votes} in order {LABELS}. "
                f"Mean Brier loss {loss:.3f}. Lower is better."
            ))
        return score

    @task
    def scripted_subtext_demo():
        return Task(
            dataset=[Sample(id=case.number, input=prompt(case),
                            target=json.dumps(case.counts)) for case in CASES],
            solver=replay(),
            scorer=reader_loss(),
        )

    print("Running scripted predictions with fictional votes. No model API calls.")
    logs = inspect_eval(scripted_subtext_demo(), model="mockllm/model")
    if not logs or any(log.status != "success" for log in logs):
        raise RuntimeError("Inspect did not finish successfully. Check the run log.")
    results = logs[0].results
    if results is None or results.completed_samples != len(CASES):
        raise RuntimeError("Expected three completed samples. Check the run log.")
    print("Run 'inspect view' in this directory and open scripted_subtext_demo.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Preview a no-key social reasoning exercise.")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--quiz", action="store_true", help="enter your own predictions")
    mode.add_argument("--inspect", action="store_true", help="use Inspect to log a scripted run")
    args = parser.parse_args()
    if args.inspect:
        try:
            inspect_demo()
        except ModuleNotFoundError as error:
            if error.name != "inspect_ai":
                raise
            parser.error("Install inspect-ai in this environment or omit --inspect.")
    else:
        preview(args.quiz)
