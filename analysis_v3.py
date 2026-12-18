"""Build the paper's tables, figures and number file from the committed aggregate results.

python3.12 analysis_v3.py                  write paper/tables, paper/figures and paper/numbers.json
python3.12 analysis_v3.py --rows FILE      also run the version 3 statistics on per-row scores kept outside git
python3.12 analysis_v3.py --dry-run        build everything in memory and print the summary, writing nothing

It reads results/pilot.json, every results/runs/*.json, results/references.json, the budget in
results/status.json and the lineup table in section 5 of docs/protocol-v3.md. It never reads model answers,
prompts or source rows. Run files are read generically, so a run that lands later joins the tables on the next
build, and a run that states no answer order is read as the pilot's fixed order unless its setting note says
shuffled.

Every number the paper cites goes into paper/numbers.json with the file and field it came from. A number that
can't exist yet, such as a version 3 score or a gate's outcome, is a STUB entry with "stub": true, no value and
the ticket that fills it. Tables and figures show those as PENDING. No STUB carries a value, a per-row file
marked as a stub is refused, and nothing here writes inside results/.

The per-row file for --rows is written by the version 3 scorer (T-033) and stays outside git, since it holds a
score for every item. Its shape is
  {"schema": 1, "anchor": NAME, "groups": {"frontier": [...], "older": [...], "anchors": [...], "opus45": NAME},
   "tests": {TASK: {"rows": [{"key", "unit", "group"}], "scores": {NAME: {ROW KEY: LOSS}}},
             "flips": {"pairs": [{"key", "group"}], "values": {NAME: {PAIR KEY: 0 or 1}}}}}
where TASK is pairs, cei or csc, a NAME starting "ref:" is a yardstick from references.py, a NAME ending
"~softened" is a model's softened forecast, and model names may be blinding codes. In "flips" a pair's group is
"flip" or "stable", and its value is 1 when the model followed a confirmed flip or broke a stable pair, by the
sides rule of protocol section 7.
"""
import argparse
import csv
import hashlib
import io
import json
import math
import re
from collections import namedtuple
from pathlib import Path
from statistics import NormalDist, fmean
from xml.sax.saxutils import escape

import answer_order
import order_subset
import stats

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
PAPER = ROOT / "paper"
PROTOCOL = ROOT / "docs" / "protocol-v3.md"
PENDING = "PENDING"
TESTS = {"pairs": "Indirect answers", "contrast": "Flipped meaning", "cei": "Emotion", "csc": "Sarcasm"}
# The yardstick each test's models are compared with first, from section 8 of the protocol draft.
PRIMARY = {"pairs": "word_counter_reply_blocked", "contrast": "word_counter_question_reply",
           "cei": "type_mix", "csc": "situation_rate"}
# Each test's Holm family beyond the primary yardstick (protocol section 9). "anchor" stands for the anchor model.
COMPARATORS = {"pairs": ("ref:word_counter_reply_blocked", "ref:setting_mix", "anchor"),
               "csc": ("ref:situation_rate", "ref:usual_mix", "anchor"),
               "cei": ("ref:even_split",)}
SOFTENED_COMPARATOR = "ref:type_mix"
COUNTER = "ref:word_counter_question_reply"
ORDERS = ("fixed", "shuffled", "reversed", "letters")
# Words in a run's id that mark an arm or subset rather than a full main-view run of a test.
VARIANT_WORDS = ("subset", "repeat", "revers", "listener", "guidance", "rotat", "named", "bridge", "drift",
                 "thinking", "trial", "probe")
# The lineup as section 5 of the protocol draft first listed it, used only when that file is missing.
FALLBACK_LINEUP = (
    ("GPT-4.1 mini", "gpt-4.1-mini-2025-04-14", "A", "Pilot anchor"),
    ("Claude Haiku 4.5", "claude-haiku-4-5-20251001", "A", "Pilot anchor"),
    ("DeepSeek V4.1 Flash", "deepseek-ai/DeepSeek-V4.1-Flash-1214", "A", "Pilot anchor"),
    ("Gemma 4 31B", "gemma4:31b", "A", "Pilot anchor"),
    ("GPT-4o mini", "gpt-4o-mini-2024-07-18", "A", "Older control"),
    ("GPT-4o", "gpt-4o-2024-08-06", "A", "Older control"),
    ("Claude Opus 4.5", "claude-opus-4-5-20251101", "A", "Older control"),
    ("GPT-6.3 Astra", "gpt-6.3-astra", "B", "Frontier"),
    ("Claude Opus 5.5", "claude-opus-5-5", "B", "Frontier"),
    ("Gemini 4 Carbon", "gemini-4-carbon", "B", "Frontier"),
    ("Claude Fable 5.2", "claude-fable-5-2", "B", "Frontier"),
    ("GPT-6.2 Sol", "gpt-6.2-sol", "B", "Current mid tier"),
    ("GPT-6 Luna", "gpt-6-luna", "B", "Current small"),
    ("Claude Sonnet 5.5", "claude-sonnet-5-5", "B", "Current mid tier"),
    ("Claude Haiku 5.5", "claude-haiku-5-5", "B", "Current small"),
    ("Gemini 4 Hydrogen", "gemini-4-hydrogen", "B", "Current mid tier"),
    ("Kimi K3.1 Pro", "moonshotai/Kimi-K3.1-Pro", "B", "Open model"),
    ("Qwen3.6 35B", "Qwen/Qwen3.6-35B-A3B", "B", "Open model"),
    ("GLM-5.4", "glm-5.4", "B", "Open flagship"),
    ("GLM-5.3 Flash", "zai-org/GLM-5.3-Flash", "B", "Open model"),
    ("Mistral Large 4", "mistral-large-4", "B", "European open model"),
    ("Muse Spark open", "muse-spark-open", "B", "Meta's open weights"),
)
# The batch of the main run that gives each group of the lineup its version 3 rows.
BATCH = {"anchors": "T-038", "older": "T-038", "frontier": "T-040", "current": "T-039"}
SHUFFLED_RERUNS = "the shuffled reruns of 18 December (follow-up protocol)"
# T-031 plans the lead's power around about 50 fresh flips.
PLANNED_FRESH_FLIPS = 50
# Numbers the paper quotes from a document rather than computes. test_analysis_v3 checks each display appears
# in its source, so a typo here fails a test.
QUOTED = (
    ("audit.problems_listed", 47, "47", "docs/methods-audit.md", "How the audit worked"),
    ("audit.problems_rerun", 36, "36", "docs/methods-audit.md", "How the audit worked"),
    ("audit.major", 19, "19", "docs/methods-audit.md", "How the audit worked"),
    ("audit.minor", 17, "17", "docs/methods-audit.md", "How the audit worked"),
    ("audit.noise_floor.pairs", .248, ".248", "docs/methods-audit.md", "M10"),
    ("audit.noise_floor.contrast", .133, ".133", "docs/methods-audit.md", "M10"),
    ("audit.noise_floor.cei", .676, ".676", "docs/methods-audit.md", "M10"),
    ("audit.noise_floor.csc", .345, ".345", "docs/methods-audit.md", "M10"),
    ("audit.readers_each_other.pairs", .309, ".309", "docs/methods-audit.md", "M10"),
    ("audit.readers_each_other.contrast", .200, ".200", "docs/methods-audit.md", "M10"),
    ("audit.readers_each_other.csc", .460, ".460", "docs/methods-audit.md", "M10"),
    ("audit.detectable.pairs", .137, ".137", "docs/methods-audit.md", "M04"),
    ("audit.detectable.contrast", .162, ".162", "docs/methods-audit.md", "M04"),
    ("audit.detectable.cei", .069, ".069", "docs/methods-audit.md", "M04"),
    ("audit.detectable.csc", .105, ".105", "docs/methods-audit.md", "M04"),
    ("audit.sarcasm_two_way.low", -.129, "−.129", "docs/methods-audit.md", "M21"),
    ("audit.sarcasm_two_way.high", .012, "+.012", "docs/methods-audit.md", "M21"),
    ("audit.cei_lean.scenarios", 94, "94", "docs/methods-audit.md", "M35"),
    ("audit.cei_lean.low", -.025, "−.025", "docs/methods-audit.md", "M35"),
    ("audit.cei_lean.high", .024, "+.024", "docs/methods-audit.md", "M35"),
    ("audit.unanimous", 43, "43", "docs/methods-audit.md", "M02"),
    ("audit.sadness_matches", 15, "15", "docs/methods-audit.md", "M02"),
    ("audit.gemma_declines", 65, "65", "docs/methods-audit.md", "M26"),
    ("audit.reverse.items", 10, "10", "docs/methods-audit.md", "M05"),
    ("audit.reverse.pooled", .093, "+.093", "docs/methods-audit.md", "M05"),
    ("audit.reverse.low", .008, ".008", "docs/methods-audit.md", "M05"),
    ("audit.reverse.high", .201, ".201", "docs/methods-audit.md", "M05"),
    ("audit.readers_sample_widening", 1.3, "1.3", "docs/methods-audit.md", "M20"),
    ("audit.counter_votes", 152000, "152,000", "docs/methods-audit.md", "M03"),
    ("audit.slips", 12, "12", "docs/methods-audit.md", "M25"),
    ("audit.invalid", 24, "24", "docs/methods-audit.md", "M25"),
    ("audit.opus_hidden_thinking", 36, "36", "docs/methods-audit.md", "M29"),
    ("audit.hash_orders.low", 31, "31", "docs/methods-audit.md", "M22"),
    ("audit.hash_orders.high", 45, "45", "docs/methods-audit.md", "M22"),
    ("audit.setting_gain.deepseek", .059, "+.059", "docs/methods-audit.md", "M19"),
    ("second_audit.L_sides", .272, "+.272", "docs/protocol-v3.md", "section 7, N13"),
    ("second_audit.L_sides.low", .069, ".069", "docs/protocol-v3.md", "section 7, N13"),
    ("second_audit.L_sides.high", .474, ".474", "docs/protocol-v3.md", "section 7, N13"),
    ("second_audit.L_exact", .118, "+.118", "docs/protocol-v3.md", "section 7, N13"),
    ("second_audit.L_exact.low", -.081, "−.081", "docs/protocol-v3.md", "section 7, N13"),
    ("second_audit.L_exact.high", .314, "+.314", "docs/protocol-v3.md", "section 7, N13"),
    ("protocol.fixed_bar.pairs", .063, ".063", "docs/protocol-v3.md", "section 10"),
    ("protocol.fixed_bar.contrast", .074, ".074", "docs/protocol-v3.md", "section 10"),
    ("protocol.fixed_bar.cei", .020, ".020", "docs/protocol-v3.md", "section 10"),
    ("protocol.fixed_bar.csc", .016, ".016", "docs/protocol-v3.md", "section 10"),
    ("protocol.flip_margin", .10, ".10", "docs/protocol-v3.md", "section 10"),
    ("protocol.lineup_eligible", 22, "22", "docs/protocol-v3.md", "section 9"),
    ("story.circa_answers", 34268, "34,268", "docs/research-story.md", "chapter 2"),
    ("story.i_guess", 12, "12", "docs/research-story.md", "chapter 2"),
    ("story.whatever", 24, "24", "docs/research-story.md", "chapter 2"),
    ("story.audit_agents", 45, "45", "docs/research-story.md", "chapter 5"),
    ("story.ledger_usd", 9.54, "$9.54", "docs/research-story.md", "Running ledger"),
    ("story.situations", 120, "120", "docs/research-story.md", "chapter 11"),
)
QUOTED_VALUES = {key: value for key, value, *_ in QUOTED}
# Numbers that wait on work not yet done, with the ticket that fills each. None has a value.
STUBS = (
    ("lead.L", "T-045, T-048", "The lineup's mean flip discrimination minus the question-and-reply counter's"),
    ("lead.L_interval", "T-045, T-048", "The 95% interval of the lead number L"),
    ("lead.story", "T-048, G18", "Which of stories A to D gate G18 picks"),
    ("lead.n_flips", "T-008, G3", "Confirmed fresh flips in the confirmatory set"),
    ("lead.n_stable", "T-008, G3", "Confirmed stable pairs matched to the fresh flips"),
    ("lead.power", "T-031, G13", "Power for L at the gain the pilot and frontier rows suggest"),
    ("lead.S1", "T-048", "Frontier models' mean d minus the question-and-reply counter's"),
    ("lead.S2", "T-048", "Frontier models' mean d minus Claude Opus 4.5's"),
    ("lead.S3", "T-048", "Frontier models' mean d minus the older controls' mean"),
    ("lead.S4", "T-048", "Older controls' mean d minus the counter's"),
    ("lead.S5", "T-048", "Pilot anchors' mean d minus the counter's"),
    ("fresh_pairs.rows", "T-035", "Rows in the fresh Circa pairs"),
    ("gate.G2", "T-006", "Whether Haiku's collapse was a harness bug or a position lean"),
    ("gate.G3", "T-008", "Whether enough fresh flips exist"),
    ("gate.G5", "T-021", "Whether answer order moved any other fixed-order model materially"),
    ("gate.G6", "T-024", "Whether listener wording moved emotion loss"),
    ("gate.G7", "T-025", "Whether emotion probability follows the listed slot or the label"),
    ("gate.G8", "T-026", "Whether call settings moved loss past .03"),
    ("gate.G9", "T-027", "Whether prompt version 2.1 cut Gemma's declines to 10 or fewer"),
    ("gate.G10", "T-028", "The Circa exposure probes' outcome"),
    ("gate.G13", "T-031", "Whether the lead test has 80% power"),
    ("gate.G16", "T-046", "The exposure gate in the analysis"),
    ("gate.G17", "T-047", "Whether flipped meaning hits its ceiling"),
    ("order.material_models", "T-021, G5", "Fixed-order models whose shuffled change passes .02, interval clear"),
    ("listener.gpt-4.1-mini", "T-024", "Paired loss change from speaker to listener wording"),
    ("listener.claude-haiku-4.5", "T-024", "Paired loss change from speaker to listener wording"),
    ("settings_bridge.claude-opus-4.5", "T-026", "Largest paired change across the three settings arms"),
    ("settings_bridge.gpt-5.4", "T-026", "Largest paired change across the three settings arms"),
    ("thinking.gpt-6-luna", "T-043", "Paired change from lowest to high thinking on flipped meaning"),
    ("thinking.claude-haiku-5.5", "T-043", "Paired change from lowest to high thinking on flipped meaning"),
    ("thinking.gemini-4-hydrogen", "T-043", "Paired change from lowest to high thinking on flipped meaning"),
    ("drift.claude-haiku-4.5", "T-041", "Distance between start and end forecasts on the 300 CEI prompts"),
    ("drift.gpt-4.1-mini", "T-041", "Distance between start and end forecasts on the 300 CEI prompts"),
    ("v2_1.gemma-4-31b.declines", "T-027, G9", "Gemma's declines of 100 reply-only prompts under version 2.1"),
    ("exposure.circa_flagged", "T-028, G10", "Models flagged by the Circa probes"),
    ("exposure.cei_flagged", "T-046, G16", "Models flagged on CEI"),
    ("exposure.contrast", "T-046", "Newer-minus-older gain on CEI minus the same gain on Circa"),
    ("compliance.v3.slips", "T-044", "Arithmetic slips across the main run"),
    ("compliance.v3.cut_offs", "T-044", "Cut-off replies across the main run before their retries"),
    ("lineup.eligible", "T-045", "Lineup models with at least 95% usable answers on every test"),
    ("spend.final_usd", "T-070", "Total model spend when the paper is pushed"),
    ("models.release_dates", "T-017", "Each model's dated snapshot against each dataset's public date"),
) + tuple((f"gap.smallest.{t}", "T-031", f"Smallest gap worth reporting on {n.lower()}") for t, n in TESTS.items()) \
  + tuple((f"gap.detectable.{t}", "T-031", f"Gap the lineup detects 80% of the time on {n.lower()}")
          for t, n in TESTS.items()) \
  + tuple((f"repeat_noise.{t}", "T-022", f"Repeat noise on the {n.lower()} subset") for t, n in TESTS.items()) \
  + tuple((f"order_noise.{t}", "T-022", f"Order noise on the {n.lower()} subset") for t, n in TESTS.items()) \
  + tuple((f"v3.{t}.eligible", "T-045", f"Eligible models on {n.lower()}") for t, n in TESTS.items()) \
  + tuple((f"v3.{t}.beats_primary", "T-045", f"Models that beat the primary yardstick on {n.lower()}")
          for t, n in TESTS.items() if t != "contrast")
# A dataset's public date and terms, from the paper outline and section 14 of the protocol draft.
DATASETS = {
    "pairs": ("Circa", "2020", "CC BY 4.0 named, BY-SA 4.0 linked (unresolved)"),
    "contrast": ("Circa, screened pairs", "2020", "As Circa"),
    "cei": ("CEI", "February 2026", "CC BY 4.0 data, MIT code"),
    "csc": ("CSC", "2024", "MIT"),
}
Row = namedtuple("Row", "key unit group")


# Numbers -------------------------------------------------------------------------------------------------

def show(value, digits=3, signed=False):
    """A number the way the paper prints it. Scores drop the leading zero (.281), negatives take a minus sign,
    whole numbers take thousands commas, and a signed gap takes a plus when positive."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"Expected a number, got {value!r}")
    if isinstance(value, int):
        text = f"{abs(value):,}"
    else:
        text = f"{abs(value):.{digits}f}"
        text = text[1:] if text.startswith("0.") else text
    zero = not any(c in "123456789" for c in text)
    sign = "−" if value < 0 and not zero else "+" if signed and value > 0 else ""
    return sign + text


def show_interval(interval, digits=3):
    return f"[{show(interval[0], digits)}, {show(interval[1], digits)}]"


def number(value, source, field, display=None, kind="computed", note=""):
    """A number the paper may cite, with the file and field it came from. kind is computed, quoted, constant or
    planning, the last being a calculation from measured rates under a stated assumption, never a result."""
    if value is None:
        raise ValueError(f"{field} has no value, so it must be a stub")
    return dict(stub=False, value=value, display=display if display is not None else show(value),
                source=source, field=field, kind=kind, note=note)


def stub(waits_on, note):
    """A number that can't exist yet. It never carries a value, and the paper renders it as PENDING."""
    return dict(stub=True, value=None, display=None, waits_on=waits_on, note=note)


def put(numbers, key, entry, replace_stub=False):
    """Add one number. A key is written once, except that a real number may replace a stub when asked."""
    old = numbers.get(key)
    if old is not None and not (replace_stub and old["stub"]):
        raise KeyError(f"Number {key} is already set")
    numbers[key] = entry


def interval_number(interval, source, field, kind="computed", note=""):
    return number(list(interval), source, field, show_interval(interval), kind, note)


# Inputs ------------------------------------------------------------------------------------------------

def read(path):
    try:
        return json.loads(path.read_text("utf-8"))
    except (OSError, ValueError) as error:
        raise ValueError(f"{path.name}: {error}") from None


def slug(label):
    """A short stable name for a model in number keys, such as gpt-6.3-astra."""
    text = re.sub(r"\(.*?\)", "", label).strip().lower()
    return re.sub(r"[^a-z0-9.]+", "-", text).strip("-")


def family_of(group):
    """Which group of gate G18 a lineup row belongs to, read from the protocol's group column."""
    lowered = group.lower()
    if "pilot anchor" in lowered:
        return "anchors"
    if "older control" in lowered:
        return "older"
    if lowered.startswith("frontier"):
        return "frontier"
    return "current"


def planned_model(label, ident, cls, group):
    family = family_of(group)
    return dict(label=label, id=ident, cls=cls, group=re.split(r"[.,]", group)[0].strip(), family=family,
                slug=slug(label), waits_on=BATCH[family])


def lineup(text):
    """The planned models from the table in section 5 of the protocol draft, in its order.

    The table's columns are model, exact id, route, class, thinking, cap, timeout and group. The exact id is the
    first code span in its cell, so a tag digest still marked STUB beside it is ignored.
    """
    section = re.search(r"^## 5\..*?(?=^## )", text, re.S | re.M)
    if not section:
        raise ValueError("No section 5 lineup in the protocol")
    models = []
    for line in section[0].splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not line.startswith("|") or len(cells) != 8 or cells[0] == "Model" or set(cells[0]) <= set("-: "):
            continue
        ident = re.search(r"`([^`]+)`", cells[1])
        if not ident:
            raise ValueError(f"No exact id for {cells[0]}")
        models.append(planned_model(cells[0], ident[1], cells[3], cells[7]))
    if not models:
        raise ValueError("The protocol's lineup table is empty")
    return models


def load_lineup(path=PROTOCOL):
    if path.exists():
        inside = path.resolve().is_relative_to(ROOT)
        return lineup(path.read_text("utf-8")), path.resolve().relative_to(ROOT).as_posix() if inside else path.name
    return [planned_model(*row) for row in FALLBACK_LINEUP], "analysis_v3.FALLBACK_LINEUP"


def find(planned, ident, label):
    for model in planned:
        if ident and model["id"].lower() == ident.lower():
            return model
    for model in planned:
        if label and model["label"].lower() == label.lower():
            return model
    return None


def order_of(run, model):
    """How the answer list was ordered for this model in this run, one of ORDERS.

    A run states it in an "order" field when its writer knew to. Letter-scored runs average a listed and a
    reversed letter order. A reversed arm says so in its id or note, and the frontier check's note says
    "shuffled order". Everything else ran the pilot's one fixed order, including CEI's alphabetical list.
    """
    stated = model.get("order") or run.get("order")
    if stated in ORDERS:
        return stated
    if run.get("method") == "letters":
        return "letters"
    text = " ".join(str(x) for x in (run.get("id"), run.get("arm"), run.get("setting_note"), model.get("settings"))
                    if x).lower()
    if "revers" in text:
        return "reversed"
    if "shuffl" in text or "balanced" in text:
        return "shuffled"
    return "fixed"


def run_kind(run, model, expected_rows):
    """main for a full-view run on every row of a test, letters for letter scores, variant for any arm or subset."""
    if run.get("method") == "letters":
        return "letters"
    full = model.get("views", {}).get("full", {})
    if run.get("arm") or run.get("subset") or any(w in run["id"] for w in VARIANT_WORDS):
        return "variant"
    return "main" if full.get("n") == expected_rows else "variant"


def make_entry(task, run_id, title, source, field, model, planned, order, kind, comparison=None):
    ident = model.get("run", {}).get("model", "")
    match = find(planned, ident, model.get("label"))
    label = match["label"] if match else (model.get("label") or ident)
    return dict(task=task, run=run_id, title=title, source=source, field=field, model=model, label=label,
                slug=match["slug"] if match else slug(label), planned=match, order=order, kind=kind,
                comparison=comparison or {}, usd=model.get("run", {}).get("usd", 0))


def entries(pilot, runs, planned):
    """One entry per model, run and test, the flat list every table and number reads. Pilot rows come first,
    then run files in name order, so the first entry for a model, test and order is the earliest saved."""
    expected = {task: pilot["tasks"][task]["rows"] for task in TESTS}
    found = []
    for task in TESTS:
        for provider, model in pilot["tasks"][task]["direct"].items():
            found.append(make_entry(task, "pilot", "The first pilot, prompt version 2", "results/pilot.json",
                                    f"tasks.{task}.direct.{provider}", model, planned, "fixed", "main"))
    for run in runs:
        if run.get("task") not in TESTS:
            continue
        for key, model in run["models"].items():
            comparison = run.get("comparison", {}).get(key)
            found.append(make_entry(run["task"], run["id"], run.get("title", run["id"]),
                                    f"results/runs/{run['id']}.json", f"models.{key}", model, planned,
                                    order_of(run, model), run_kind(run, model, expected[run["task"]]),
                                    comparison if isinstance(comparison, dict) else None))
    return found


def first_main(found, task, order):
    """The earliest main entry per model for one test and order, by slug."""
    picked = {}
    for e in found:
        if e["task"] == task and e["order"] == order and e["kind"] == "main":
            picked.setdefault(e["slug"], e)
    return picked


def references_by_task(references):
    return {task: {r["key"]: r for r in test["references"]} for task, test in references["tests"].items()}


# Number groups -----------------------------------------------------------------------------------------------

def design_numbers(numbers, status):
    put(numbers, "design.draws", number(stats.DRAWS, "stats.py", "DRAWS", kind="constant"))
    put(numbers, "design.seed", number(stats.SEED, "stats.py", "SEED", kind="constant"))
    put(numbers, "design.orders", number(len(answer_order.orders(8)), "answer_order.py", "len(orders(8))",
                                         kind="constant"))
    put(numbers, "design.orders_two", number(len(answer_order.orders(2)), "answer_order.py", "len(orders(2))",
                                             kind="constant"))
    subset = sum(order_subset.SUBSET_UNITS[t] * order_subset.ROWS_PER_UNIT[t] for t in order_subset.SUBSET_UNITS)
    put(numbers, "design.subset_rows", number(subset, "order_subset.py", "SUBSET_UNITS times ROWS_PER_UNIT",
                                              kind="constant"))
    put(numbers, "design.budget_usd", number(status["budget_usd"], "results/status.json", "budget_usd",
                                             f"${status['budget_usd']}", kind="constant"))
    put(numbers, "design.planned_fresh_flips", number(PLANNED_FRESH_FLIPS, "TICKETS.md", "T-031",
                                                      kind="planning", note="The ticket's planning size"))


def data_numbers(numbers, pilot):
    for task in TESTS:
        test, field = pilot["tasks"][task], f"tasks.{task}"
        for name in ("rows", "units", "votes"):
            put(numbers, f"data.{task}.{name}", number(test[name], "results/pilot.json", f"{field}.{name}"))
        options = round(1 / (1 - test["uniform"]))
        put(numbers, f"data.{task}.options", number(options, "results/pilot.json", f"{field}.uniform",
                                                    note="An even split scores 1 - 1/k on k options"))
        put(numbers, f"data.{task}.votes_per_row", number(round(test["votes"] / test["rows"]), "results/pilot.json",
                                                          f"{field}.votes over rows"))


def reference_numbers(numbers, references):
    for task, test in references["tests"].items():
        for i, ref in enumerate(test["references"]):
            field = f"tests.{task}.references[{i}]"
            put(numbers, f"ref.{task}.{ref['key']}", number(ref["loss"], "results/references.json", f"{field}.loss"))
            screen = ref.get("by_screen")
            if screen:
                put(numbers, f"ref.{task}.{ref['key']}.flips", number(
                    screen["shift"]["both_reversed"], "results/references.json",
                    f"{field}.by_screen.shift.both_reversed"))
                put(numbers, f"ref.{task}.{ref['key']}.stable", number(
                    screen["stable"]["both_stable"], "results/references.json",
                    f"{field}.by_screen.stable.both_stable"))


def quoted_numbers(numbers):
    for key, value, display, source, field in QUOTED:
        put(numbers, key, number(value, source, field, display, kind="quoted"))


def entry_numbers(numbers, found, references):
    """Generic keys for every saved row, such as pairs.shuffled.gpt-6.3-astra.full.loss. The first entry wins
    when two runs hold the same model, test and order, and the tables list the rest."""
    refs = references_by_task(references)
    seen = set()
    for e in found:
        model, source, field = e["model"], e["source"], e["field"]
        if e["kind"] == "main":
            base = f"{e['task']}.{e['order']}.{e['slug']}"
        elif e["kind"] == "letters":
            base = f"letters.{e['task']}.{e['slug']}"
        else:
            base = f"variant.{e['run']}.{e['slug']}"
        if base in seen:
            continue
        seen.add(base)
        for view, score in model.get("views", {}).items():
            for name, value in (("loss", score["loss"]), ("unusable", score["invalid"]), ("rows", score["n"])):
                put(numbers, f"{base}.{view}.{name}", number(value, source, f"{field}.views.{view}.{name}"))
        views = model.get("views", {})
        if "qa" in views and "full" in views:
            put(numbers, f"{base}.setting_gain", number(
                views["full"]["loss"] - views["qa"]["loss"], source, f"{field}.views.full.loss minus qa.loss",
                show(views["full"]["loss"] - views["qa"]["loss"], signed=True), note="Point estimate only"))
        if "delta" in model and "interval" in model:
            put(numbers, f"{base}.context_gain", number(model["delta"], source, f"{field}.delta",
                                                       show(model["delta"], signed=True)))
            put(numbers, f"{base}.context_gain_interval", interval_number(model["interval"], source,
                                                                         f"{field}.interval"))
        screen = model.get("by_screen")
        if screen:
            for name, part, count in (("flips", "shift", "both_reversed"), ("flips_of", "shift", "reversals"),
                                      ("stable", "stable", "both_stable"), ("stable_of", "stable", "same_majority")):
                put(numbers, f"{base}.{name}", number(screen[part][count], source,
                                                      f"{field}.by_screen.{part}.{count}"))
        if "confidence" in model:
            put(numbers, f"{base}.top_probability", number(model["confidence"]["predicted"], source,
                                                          f"{field}.confidence.predicted"))
            put(numbers, f"{base}.top_vote_share", number(model["confidence"]["observed"], source,
                                                         f"{field}.confidence.observed"))
        for name in ("letter_mass", "order_tv"):
            if name in model:
                put(numbers, f"{base}.{name}", number(model[name], source, f"{field}.{name}"))
        if "usd" in model.get("run", {}):
            put(numbers, f"{base}.usd", number(model["run"]["usd"], source, f"{field}.run.usd",
                                               f"${model['run']['usd']:.2f}"))
        primary = refs.get(e["task"], {}).get(PRIMARY[e["task"]])
        full = views.get("full")
        if e["kind"] == "main" and primary and full and full["n"] == references["tests"][e["task"]]["rows"]:
            gap = full["loss"] - primary["loss"]
            put(numbers, f"{base}.minus_primary", number(
                gap, f"{source} and results/references.json", f"{field}.views.full.loss minus {primary['key']}",
                show(gap, signed=True), note="Point estimate on the same rows, no interval"))
        run_field = field.replace("models.", "comparison.", 1)
        for ref, compared in e["comparison"].items():
            if isinstance(compared, dict) and "delta" in compared and "interval" in compared:
                put(numbers, f"{base}.vs.{ref}", number(compared["delta"], source, f"{run_field}.{ref}.delta",
                                                        show(compared["delta"], signed=True)))
                put(numbers, f"{base}.vs.{ref}.interval", interval_number(compared["interval"], source,
                                                                         f"{run_field}.{ref}.interval"))


def shuffled_stubs(numbers, planned):
    """A stub for every planned model's shuffled score and flip count not saved yet."""
    tested = {m["slug"] for m in planned if m["family"] != "current"}
    for model in planned:
        waits = "the shuffled reruns of 18 December" if model["slug"] in tested else model["waits_on"]
        for task in TESTS:
            key = f"{task}.shuffled.{model['slug']}.full.loss"
            if key not in numbers:
                put(numbers, key, stub(waits, f"{model['label']} on {TESTS[task].lower()}, shuffled orders"))
        key = f"contrast.shuffled.{model['slug']}.flips"
        if key not in numbers:
            put(numbers, key, stub(waits, f"{model['label']}'s flips both right, shuffled orders"))


def order_numbers(numbers, found, planned):
    """Each model's shuffled-minus-fixed loss where both full runs exist, else a stub for the order bridge.
    Point estimates only, since an interval needs per-row scores."""
    for task in TESTS:
        fixed, shuffled = first_main(found, task, "fixed"), first_main(found, task, "shuffled")
        for model in planned:
            key = f"order_change.{task}.{model['slug']}"
            a, b = fixed.get(model["slug"]), shuffled.get(model["slug"])
            if a and b:
                change = b["model"]["views"]["full"]["loss"] - a["model"]["views"]["full"]["loss"]
                put(numbers, key, number(change, f"{b['source']} and {a['source']}",
                                         f"{b['field']}.views.full.loss minus {a['field']}.views.full.loss",
                                         show(change, signed=True), note="Point estimate, no interval"))
            elif a:
                put(numbers, key, stub("T-021, " + SHUFFLED_RERUNS, f"{model['label']} needs a shuffled run"))


def pilot_numbers(numbers, pilot, found):
    totals = pilot["totals"]
    put(numbers, "pilot.cost_usd", number(sum(t["cost"] for t in totals.values()), "results/pilot.json",
                                          "sum of totals.*.cost", f"${sum(t['cost'] for t in totals.values()):.2f}"))
    put(numbers, "pilot.responses", number(sum(t["returned"] for t in totals.values()), "results/pilot.json",
                                           "sum of totals.*.returned"))
    put(numbers, "pilot.models", number(len(totals), "results/pilot.json", "count of totals"))
    flips = [e["model"]["by_screen"]["shift"] for e in found if e["run"] == "pilot" and e["task"] == "contrast"]
    field = "tasks.contrast.direct.*.by_screen.shift"
    put(numbers, "pilot.flips.fewest", number(min(f["both_reversed"] for f in flips), "results/pilot.json",
                                              f"min of {field}.both_reversed"))
    put(numbers, "pilot.flips.most", number(max(f["both_reversed"] for f in flips), "results/pilot.json",
                                            f"max of {field}.both_reversed"))
    put(numbers, "pilot.flips.of", number(max(f["reversals"] for f in flips), "results/pilot.json",
                                          f"max of {field}.reversals"))


def approximate_p(delta, interval):
    """A two-sided p-value read back from a saved 95% interval under a normal approximation. Only the frontier
    check's restated Holm family uses it, since its per-row draws aren't in the repository."""
    spread = (interval[1] - interval[0]) / (2 * NormalDist().inv_cdf(.975))
    if spread <= 0:
        raise ValueError("Expected an interval with width")
    return 2 * (1 - NormalDist().cdf(abs(delta) / spread))


def frontier_numbers(numbers, found):
    """The frontier check's margins, pass count and its eight comparisons restated with Holm (T-005, T-045)."""
    pairs = [e for e in first_main(found, "pairs", "shuffled").values()
             if e["planned"] and e["planned"]["family"] == "frontier" and "word_counter_reply" in e["comparison"]]
    contrast = {e["slug"]: e for e in first_main(found, "contrast", "shuffled").values()
                if e["planned"] and e["planned"]["family"] == "frontier" and "half_yes_no" in e["comparison"]}
    if not pairs:
        return None
    sources = " and ".join(sorted({e["source"] for e in pairs} | {e["source"] for e in contrast.values()}))
    margins = [-e["comparison"]["word_counter_reply"]["delta"] for e in pairs]
    field = "comparison.*.word_counter_reply.delta, negated"
    put(numbers, "frontier.margin.smallest", number(min(margins), sources, f"min of {field}"))
    put(numbers, "frontier.margin.largest", number(max(margins), sources, f"max of {field}"))
    passed = sum(e["comparison"]["word_counter_reply"]["interval"][1] < 0 and e["slug"] in contrast
                 and contrast[e["slug"]]["comparison"]["half_yes_no"]["interval"][1] < 0 for e in pairs)
    put(numbers, "frontier.passed", number(passed, sources, "models whose word_counter_reply and half_yes_no "
                                                            "intervals sit below zero"))
    put(numbers, "frontier.models", number(len(pairs), sources, "frontier models with saved comparisons"))
    flips = [e["model"]["by_screen"]["shift"] for e in contrast.values()]
    if flips:
        put(numbers, "frontier.flips.fewest", number(min(f["both_reversed"] for f in flips), sources,
                                                     "min of models.*.by_screen.shift.both_reversed"))
        put(numbers, "frontier.flips.most", number(max(f["both_reversed"] for f in flips), sources,
                                                   "max of models.*.by_screen.shift.both_reversed"))
    pvalues = {f"{e['slug']} vs word_counter_reply": approximate_p(**e["comparison"]["word_counter_reply"])
               for e in pairs}
    pvalues.update({f"{s} vs half_yes_no": approximate_p(**e["comparison"]["half_yes_no"])
                    for s, e in contrast.items()})
    family = stats.holm("The frontier check, restated", pvalues)
    note = "Normal approximation from saved intervals. Bootstrap p-values from per-row scores replace it (T-045)"
    put(numbers, "frontier.holm.family_size", number(len(pvalues), sources, "comparisons in the family"))
    put(numbers, "frontier.holm.rejected", number(sum(t["reject"] for t in family["tests"].values()), sources,
                                                  "Holm rejections at .05", note=note))
    largest = max(t["adjusted"] for t in family["tests"].values())
    put(numbers, "frontier.holm.largest_adjusted_p", number(largest, sources, "largest Holm-adjusted p",
                                                            "<.001" if largest < .001 else show(largest), note=note))
    return family


def softened_numbers(numbers, runs, planned):
    """Each system's emotion loss softened by one shared weight, from any run whose comparison carries it."""
    values = []
    for run in runs:
        for key, row in run.get("comparison", {}).items():
            if isinstance(row, dict) and "softened_one_weight" in row:
                match = find(planned, "", row.get("label"))
                name = match["slug"] if match else slug(row.get("label", key))
                source, field = f"results/runs/{run['id']}.json", f"comparison.{key}.softened_one_weight"
                if f"cei.softened.{name}" not in numbers:
                    put(numbers, f"cei.softened.{name}", number(row["softened_one_weight"], source, field))
                    values.append((row["softened_one_weight"], source))
        prior = run.get("references", {}).get("usual_mix")
        if prior is not None and run.get("shared_rows") and "cei.softened.prior" not in numbers:
            source = f"results/runs/{run['id']}.json"
            put(numbers, "cei.softened.prior", number(prior, source, "references.usual_mix"))
            put(numbers, "cei.softened.shared_rows", number(run["shared_rows"], source, "shared_rows"))
    if values:
        sources = " and ".join(sorted({s for _, s in values}))
        put(numbers, "cei.softened.lowest", number(min(v for v, _ in values), sources,
                                                   "min of comparison.*.softened_one_weight"))
        put(numbers, "cei.softened.highest", number(max(v for v, _ in values), sources,
                                                    "max of comparison.*.softened_one_weight"))
        put(numbers, "cei.softened.systems", number(len(values), sources, "count of softened systems"))


def spend_numbers(numbers, pilot, runs):
    total = sum(t["cost"] for t in pilot["totals"].values())
    total += sum(m.get("run", {}).get("usd", 0) for run in runs for m in run["models"].values())
    put(numbers, "spend.in_run_files_usd", number(total, "results/pilot.json and results/runs/*.json",
                                                  "totals.*.cost plus models.*.run.usd", f"${total:.2f}",
                                                  note="Excludes trial and format calls kept only in the ledger"))


def planning_numbers(numbers, found):
    """Power for one frontier-versus-older flip comparison from measured both-right rates, as T-031 plans it.

    The pilot differences assume a frontier model and Claude Opus 4.5 succeed on a pair independently, at the
    frontier models' pooled shuffled rate and Opus 4.5's fixed-order rate. That is a planning assumption, so
    these numbers are kind planning and never a result.
    """
    frontier = [e["model"]["by_screen"]["shift"] for e in first_main(found, "contrast", "shuffled").values()
                if e["planned"] and e["planned"]["family"] == "frontier"]
    older = first_main(found, "contrast", "fixed").get("claude-opus-4.5")
    if not frontier or not older:
        return
    high = sum(f["both_reversed"] for f in frontier) / sum(f["reversals"] for f in frontier)
    shift = older["model"]["by_screen"]["shift"]
    low = shift["both_reversed"] / shift["reversals"]
    scale = 1000
    better, worse = round(scale * high * (1 - low)), round(scale * low * (1 - high))
    differences = [1] * better + [-1] * worse + [0] * (scale - better - worse)
    note = ("Planning only. Assumes independent success on each pair at the frontier models' pooled shuffled "
            "rate and Claude Opus 4.5's fixed-order rate")
    source = "results/runs contrast files"
    put(numbers, "planning.frontier_rate", number(high, source, "pooled frontier both_reversed over reversals",
                                                  kind="planning", note=note))
    put(numbers, "planning.opus45_rate", number(low, older["source"], f"{older['field']}.by_screen.shift",
                                                kind="planning", note=note))
    for family_size, key in ((1, "planning.power_one_test"), (5, "planning.power_story_family")):
        value = stats.power(differences, high - low, PLANNED_FRESH_FLIPS, family_size=family_size)
        put(numbers, key, number(value, source, f"stats.power on {PLANNED_FRESH_FLIPS} flips, family of "
                                                f"{family_size}", f"{100 * value:.0f}%", kind="planning", note=note))


def stub_numbers(numbers):
    for key, waits_on, note in STUBS:
        if key not in numbers:
            put(numbers, key, stub(waits_on, note))


# Version 3 statistics on per-row scores ------------------------------------------------------------------------

def read_rows(path):
    """The private per-row file the version 3 scorer writes. A file marked as a stub is refused, so simulated
    scores can never become paper numbers."""
    doc = read(path)
    if not isinstance(doc, dict) or doc.get("schema") != 1 or not isinstance(doc.get("tests"), dict):
        raise ValueError(f"{path.name} must hold schema 1 and its tests")
    if doc.get("stub") or "stub" in path.name.lower():
        raise ValueError(f"Refusing {path.name}, a STUB file can't feed the paper's numbers")
    return doc


def verdict(estimate, adjusted, equivalent, smallest):
    """One of the protocol's four verdict words for a model against a comparator, lower loss being better."""
    if adjusted < .05:
        if estimate < 0:
            return "beats by a meaningful margin" if smallest and -estimate > smallest else "beats"
        return "trails"
    return "no meaningful difference" if equivalent else "can't tell"


def loss_test(task, test, anchor=None, smallest=None, draws=stats.DRAWS):
    """Every model's loss, its Holm family against the test's comparators, and rank sets, on one shared
    resample of whole units within strata (protocol section 9)."""
    rows = [Row(r["key"], r["unit"], r["group"]) for r in test["rows"]]
    scores = test["scores"]
    boot = stats.resample(rows, scores, draws)
    models = [n for n in scores if not n.startswith("ref:") and not n.endswith("~softened")]
    softened = [n for n in scores if n.endswith("~softened")]
    pairs = []
    for model in models:
        for comparator in COMPARATORS.get(task, ()):
            name = anchor if comparator == "anchor" else comparator
            if name and name in scores and name != model:
                pairs.append((model, name))
    pairs += [(model, SOFTENED_COMPARATOR) for model in softened if SOFTENED_COMPARATOR in scores]
    compared = {f"{a} vs {b}": stats.compare(boot, a, b) for a, b in pairs}
    family = stats.holm(TESTS[task], {k: c["p"] for k, c in compared.items()}) if compared else None
    sameness = {}
    if smallest and compared:
        tost = {k: stats.equivalence(stats.difference(boot, c["a"], c["b"])[1], smallest)["p"]
                for k, c in compared.items()}
        sameness = stats.holm(TESTS[task] + ", equivalence", tost)["tests"]
    for key, c in compared.items():
        adjusted = family["tests"][key]["adjusted"]
        c.update(adjusted=adjusted, verdict=verdict(c["estimate"], adjusted,
                                                    sameness.get(key, {}).get("reject", False), smallest))
    ranks = None
    if task != "cei" and len(models) > 1:
        ranks = stats.rank_sets(dict(estimate={m: boot["estimate"][m] for m in models},
                                     draws={m: boot["draws"][m] for m in models}))["ranks"]
    return dict(task=task, estimate=boot["estimate"], compared=compared, ranks=ranks, models=models)


def flip_scores(test):
    """Per-pair scores whose mean over all pairs is F minus S, followed flips scaled up by all pairs over flips
    and broken stable pairs scaled down by all pairs over stable pairs. Resampling pairs within the flip and
    stable strata then gives each model's d on every draw."""
    pairs = [Row(p["key"], p["key"], p["group"]) for p in test["pairs"]]
    counts = {g: sum(p.group == g for p in pairs) for g in ("flip", "stable")}
    if not all(counts.values()) or len(pairs) != sum(counts.values()):
        raise ValueError("Expected flip and stable pairs only, at least one of each")
    total = len(pairs)
    scores = {}
    for name, values in test["values"].items():
        if set(values) != {p.key for p in pairs} or any(v not in (0, 1) for v in values.values()):
            raise ValueError(f"{name} needs a 0 or 1 for every pair")
        scores[name] = {p.key: values[p.key] * total / counts["flip"] if p.group == "flip"
                        else -values[p.key] * total / counts["stable"] for p in pairs}
    return pairs, scores, counts


def mean_draws(boot, names):
    return [fmean(column) for column in zip(*(boot["draws"][n] for n in names))]


def pick_story(lead_passes, upper, passes, margin):
    """Gate G18's story from the five Holm-tested legs, checked in the protocol's order. passes maps S1 to S5 to
    whether that leg passed in the frontier's or the group's favour."""
    if passes["S1"] and not passes["S2"]:
        return "B"
    if passes["S1"] and passes["S2"] and passes["S3"]:
        return "A"
    if not lead_passes and not any(passes[s] for s in ("S1", "S4", "S5")) and upper < margin:
        return "C"
    return "D"


def flip_test(test, groups=None, margin=.10, draws=stats.DRAWS):
    """Flip discrimination d per model, the lead number L, the per-model Holm family and gate G18's story
    (protocol sections 7 and 15). L is the equal-weight mean of every model's d minus the counter's."""
    pairs, scores, counts = flip_scores(test)
    if COUNTER not in scores:
        raise ValueError(f"The flip test needs {COUNTER}")
    boot = stats.resample(pairs, scores, draws)
    models = [n for n in scores if not n.startswith("ref:")]
    counter = boot["draws"][COUNTER]
    lead_draws = [m - c for m, c in zip(mean_draws(boot, models), counter)]
    lead = fmean(boot["estimate"][m] for m in models) - boot["estimate"][COUNTER]
    lead_interval = stats.interval(lead_draws)
    per_model = {}
    for m in models:
        per_model[f"{m} vs no change"] = stats.p_value(boot["draws"][m])
        per_model[f"{m} vs counter"] = stats.p_value([x - c for x, c in zip(boot["draws"][m], counter)])
    result = dict(counts=counts, d={m: boot["estimate"][m] for m in models},
                  d_interval={m: stats.interval(boot["draws"][m]) for m in models}, counter=boot["estimate"][COUNTER],
                  lead=lead, lead_interval=lead_interval, lead_passes=lead_interval[0] > 0,
                  family=stats.holm("RQ1, per model", per_model), story=None, legs=None)
    if groups and all(groups.get(g) for g in ("frontier", "older", "anchors", "opus45")):
        frontier, older, anchors = (mean_draws(boot, groups[g]) for g in ("frontier", "older", "anchors"))
        estimate = {g: fmean(boot["estimate"][m] for m in groups[g]) for g in ("frontier", "older", "anchors")}
        opus = boot["draws"][groups["opus45"]]
        legs = {"S1": (frontier, counter, estimate["frontier"] - boot["estimate"][COUNTER]),
                "S2": (frontier, opus, estimate["frontier"] - boot["estimate"][groups["opus45"]]),
                "S3": (frontier, older, estimate["frontier"] - estimate["older"]),
                "S4": (older, counter, estimate["older"] - boot["estimate"][COUNTER]),
                "S5": (anchors, counter, estimate["anchors"] - boot["estimate"][COUNTER])}
        gaps = {s: [a - b for a, b in zip(x, y)] for s, (x, y, _) in legs.items()}
        stories = stats.holm("RQ1, the stories", {s: stats.p_value(v) for s, v in gaps.items()})
        passes = {s: stories["tests"][s]["reject"] and legs[s][2] > 0 for s in legs}
        result["legs"] = {s: dict(estimate=legs[s][2], interval=stats.interval(gaps[s]),
                                  adjusted=stories["tests"][s]["adjusted"], passes=passes[s]) for s in legs}
        result["story"] = pick_story(result["lead_passes"], lead_interval[1], passes, margin)
    return result


def key_name(name):
    """A per-row name as it appears in a number key, with the yardstick prefix written ref. rather than ref:."""
    return name.replace("ref:", "ref.", 1)


def v3_numbers(numbers, doc, source, draws=stats.DRAWS):
    """Version 3 numbers from a per-row file, replacing the stubs they fill."""
    results = {}
    smallest = doc.get("smallest_gap", {})
    for task, test in doc["tests"].items():
        if task == "flips":
            continue
        if task not in COMPARATORS:
            raise ValueError(f"Unknown test {task} in the per-row file")
        result = loss_test(task, test, doc.get("anchor"), smallest.get(task), draws)
        results[task] = result
        for model, value in result["estimate"].items():
            put(numbers, f"v3.{task}.{key_name(model)}.loss", number(value, source,
                                                                     f"tests.{task}.scores.{model} mean"))
        for c in result["compared"].values():
            base = f"v3.{task}.{key_name(c['a'])}.vs.{key_name(c['b'])}"
            put(numbers, base, number(c["estimate"], source, "paired bootstrap", show(c["estimate"], signed=True)))
            put(numbers, f"{base}.interval", interval_number(c["interval"], source, "paired bootstrap"))
            put(numbers, f"{base}.verdict", number(c["verdict"], source, "Holm family", c["verdict"]))
        for model, (low, high) in (result["ranks"] or {}).items():
            put(numbers, f"v3.{task}.{key_name(model)}.rank_set", number([low, high], source, "stats.rank_sets",
                                                              f"{low} to {high}" if low != high else str(low)))
        put(numbers, f"v3.{task}.eligible", number(len(result["models"]), source, "models scored"), True)
        if task != "cei":
            primary = "ref:" + PRIMARY[task]
            beats = sum(c["b"] == primary and c["verdict"].startswith("beats") for c in result["compared"].values())
            put(numbers, f"v3.{task}.beats_primary", number(beats, source, "Holm verdicts"), True)
    if "flips" in doc["tests"]:
        flips = flip_test(doc["tests"]["flips"], doc.get("groups"), QUOTED_VALUES["protocol.flip_margin"],
                          draws)
        results["flips"] = flips
        for model, value in flips["d"].items():
            put(numbers, f"v3.flips.{key_name(model)}.d", number(value, source, "flip discrimination",
                                                                show(value, signed=True)))
            put(numbers, f"v3.flips.{key_name(model)}.d_interval", interval_number(flips["d_interval"][model], source,
                                                                        "flip discrimination"))
        put(numbers, "lead.L", number(flips["lead"], source, "L", show(flips["lead"], signed=True)), True)
        put(numbers, "lead.L_interval", interval_number(flips["lead_interval"], source, "L"), True)
        put(numbers, "lead.n_flips", number(flips["counts"]["flip"], source, "flip pairs"), True)
        put(numbers, "lead.n_stable", number(flips["counts"]["stable"], source, "stable pairs"), True)
        for leg, value in (flips["legs"] or {}).items():
            put(numbers, f"lead.{leg}", number(value["estimate"], source, f"G18 leg {leg}",
                                               show(value["estimate"], signed=True)), True)
        if flips["story"]:
            put(numbers, "lead.story", number(flips["story"], source, "G18", flips["story"]), True)
    return results



# Tables ------------------------------------------------------------------------------------------------------

def cell(numbers, key, fallback=""):
    """A table cell from the number file, PENDING for a stub and the fallback when the key is absent."""
    entry = numbers.get(key)
    if entry is None:
        return fallback
    return PENDING if entry["stub"] else entry["display"]


def table(ident, title, caption, columns, rows):
    if any(len(r) != len(columns) for r in rows):
        raise ValueError(f"Table {ident} has a row of the wrong width")
    return dict(id=ident, title=title, caption=caption, columns=list(columns), rows=[list(map(str, r)) for r in rows],
                pending=sum(PENDING in r for r in rows))


def reference_rows(task, references, numbers):
    """The yardstick rows on top of a results table, then the two references no model can reach."""
    rows = []
    for ref in references["tests"].get(task, {}).get("references", []):
        role = "Primary yardstick" if ref["key"] == PRIMARY[task] else "Yardstick"
        row = [ref["label"], role, "", "", "results/references.json", references["tests"][task]["rows"], "",
               show(ref["loss"]), "", "", ""]
        if task == "contrast":
            screen = ref.get("by_screen", {})
            row += [f"{screen['shift']['both_reversed']} of {screen['shift']['reversals']}" if screen else "",
                    f"{screen['stable']['both_stable']} of {screen['stable']['same_majority']}" if screen else ""]
        rows.append(row)
    for name, label in (("readers_each_other", "Readers predicting each other"), ("noise_floor", "Noise floor")):
        key = f"audit.{name}.{task}"
        if key in numbers and not any(r[0] == label for r in rows):
            row = [label, "Reference no model can reach", "", "", "docs/methods-audit.md, M10", "", "",
                   numbers[key]["display"], "", "", ""]
            rows.append(row + [""] * (2 if task == "contrast" else 0))
    return rows


def model_row(e, numbers, ranks=None):
    base = f"{e['task']}.{e['order']}.{e['slug']}"
    full = e["model"]["views"]["full"]
    saved = [f"{ref}, {numbers[f'{base}.vs.{ref}']['display']} {numbers[f'{base}.vs.{ref}.interval']['display']}"
             for ref, c in e["comparison"].items() if isinstance(c, dict) and f"{base}.vs.{ref}" in numbers]
    row = [e["label"], "Model", e["order"], e["planned"]["cls"] if e["planned"] else "", e["source"], full["n"],
           full["invalid"], show(full["loss"]), cell(numbers, f"{base}.minus_primary"), "; ".join(saved),
           ranks or PENDING]
    if e["task"] == "contrast":
        row += [f"{cell(numbers, base + '.flips')} of {cell(numbers, base + '.flips_of')}",
                f"{cell(numbers, base + '.stable')} of {cell(numbers, base + '.stable_of')}"]
    return row


def results_table(task, order, found, planned, references, numbers, ident):
    """Table T3 for one test, reference rows on top, then saved rows in lineup order, then a PENDING row for
    every planned model with no row in this order. Fixed-order rows go to their own appendix table."""
    columns = ["Row", "Kind", "Order", "Settings class", "Source", "Rows", "Unusable", "Loss",
               "Minus primary yardstick", "Saved comparison [95%]", "Rank set"]
    if task == "contrast":
        columns += ["Flips both right", "Stable both right"]
    rows = reference_rows(task, references, numbers)
    picked = [e for e in found if e["task"] == task and e["order"] == order and e["kind"] == "main"]
    position = {m["slug"]: i for i, m in enumerate(planned)}
    picked.sort(key=lambda e: (position.get(e["slug"], len(position)), e["source"]))
    rows += [model_row(e, numbers) for e in picked]
    if order == "shuffled":
        have = {e["slug"] for e in picked}
        for model in planned:
            if model["slug"] not in have:
                waits = cell(numbers, f"{task}.shuffled.{model['slug']}.full.loss")
                row = [model["label"], "Model, stub", "shuffled", model["cls"], "waits on "
                       + numbers[f"{task}.shuffled.{model['slug']}.full.loss"].get("waits_on", ""), PENDING, PENDING,
                       waits, PENDING, PENDING, PENDING]
                rows.append(row + [PENDING] * (len(columns) - len(row)))
    rows_note = (f"{references['tests'][task]['rows']} reused rows from the pilot's item set, full view. Every "
                 "row here is exploratory, since these items were seen before the freeze (protocol section 20).")
    caption = (f"{TESTS[task]}, {order} answer orders. {rows_note} Lower loss is better. The primary yardstick is "
               f"{PRIMARY[task]}, and the minus column is a point difference from it on the same rows. A saved comparison is the run file's own paired bootstrap. Rank sets "
               "need per-row scores and stay PENDING until the version 3 analysis runs. PENDING rows are planned "
               "models with no saved row in this order and carry no value.")
    title = f"{ident}. {TESTS[task]}, {order} answer orders"
    return table(ident, title, caption, columns, rows)


def models_table(planned, found, numbers):
    rows = []
    for model in planned:
        mine = [e for e in found if e["slug"] == model["slug"] and e["kind"] == "main"]
        saved = sorted({f"{e['task']} {e['order']}" for e in mine})
        n = sum(e["model"]["views"]["full"]["n"] for e in mine)
        bad = sum(e["model"]["views"]["full"]["invalid"] for e in mine)
        usd = sum(e["usd"] for e in found if e["slug"] == model["slug"])
        status = "Run before the freeze" if mine else f"{PENDING}, waits on {model['waits_on']}"
        rows.append([model["label"], model["id"], model["cls"], model["group"], ", ".join(saved) or PENDING,
                     f"{1 - bad / n:.1%}" if n else PENDING, f"${usd:.2f}" if mine else PENDING, status])
    caption = ("The planned lineup from section 5 of the protocol draft, with what each model has saved so far. "
               "Usable share counts full-view rows across saved main runs. Cost is what the run files record. Class "
               "A runs at pilot settings and class B at the lowest thinking the model accepts. PENDING marks a model "
               "with no saved run, and the ticket that gives it one.")
    return table("T2", "T2. Models", caption, ["Model", "Exact id", "Class", "Group", "Saved main runs",
                                                 "Usable share", "Recorded cost", "Status"], rows)


def datasets_table(numbers):
    rows = []
    for task, (name, date, terms) in DATASETS.items():
        rows.append([name, TESTS[task], cell(numbers, f"data.{task}.rows"), cell(numbers, f"data.{task}.units"),
                     cell(numbers, f"data.{task}.votes_per_row"), cell(numbers, f"data.{task}.options"),
                     cell(numbers, f"audit.noise_floor.{task}"),
                     cell(numbers, f"audit.readers_each_other.{task}", cell(numbers, "ref.cei.readers_each_other")),
                     terms, date])
    caption = ("The scored item sets. Votes per row are scoring votes, and the flipped-meaning set used two further "
               "votes per row only to screen. The noise floor and readers predicting each other come from the "
               "methods audit (M10) or the yardstick file and are references no model can reach.")
    return table("T1", "T1. Datasets", caption, ["Dataset", "Test", "Rows", "Units", "Votes per row", "Options",
                                                 "Noise floor", "Readers predicting each other", "Terms",
                                                 "Public since"], rows)


def exposure_table(numbers):
    rows = [["Circa", "2020", PENDING, PENDING, "Not applicable", cell(numbers, "gate.G10")],
            ["CEI", "February 2026", PENDING, PENDING,
             f"No lean, {cell(numbers, 'audit.cei_lean.low')} to {cell(numbers, 'audit.cei_lean.high')} on "
             f"{cell(numbers, 'audit.cei_lean.scenarios')} split scenarios, models in the methods audit (M35)",
             cell(numbers, "gate.G16")],
            ["CSC", "2024", PENDING, PENDING, "Not applicable", PENDING],
            ["Older-against-newer contrast", "", "", "", "", cell(numbers, "exposure.contrast")]]
    caption = ("Possible training exposure. Every probe waits on the rules of T-017 and the runs of T-028 and T-100. "
               "The free lean check rules out only a large lean toward CEI's released labels. Results will read "
               "'found evidence' or 'found none', never 'clean'. Circa can't fully absorb a capability gain in the "
               "contrast unless T-104 runs.")
    return table("T4", "T4. Possible training exposure", caption,
                 ["Dataset", "Public since", "Completion probe", "Quiz probe", "Free lean check", "Gate outcome"],
                 rows)


def robustness_table(found, planned, numbers):
    rows = []
    for task in TESTS:
        fixed, shuffled = first_main(found, task, "fixed"), first_main(found, task, "shuffled")
        for model in planned:
            key = f"order_change.{task}.{model['slug']}"
            if key in numbers:
                a, b = fixed.get(model["slug"]), shuffled.get(model["slug"])
                rows.append([f"Answer order, {TESTS[task].lower()}", model["label"],
                             show(a["model"]["views"]["full"]["loss"]),
                             show(b["model"]["views"]["full"]["loss"]) if b else PENDING, cell(numbers, key),
                             PENDING, "T-021"])
    rows.append(["Reversed answer list on 10 pilot items", "Pilot four, pooled", "", "",
                 cell(numbers, "audit.reverse.pooled"),
                 f"[{cell(numbers, 'audit.reverse.low')}, {cell(numbers, 'audit.reverse.high')}]", "M05"])
    for key, label, models in (("listener", "Listener wording on emotion", ("gpt-4.1-mini", "claude-haiku-4.5")),
                               ("settings_bridge", "Settings bridge", ("claude-opus-4.5", "gpt-5.4")),
                               ("thinking", "Thinking effort on flipped meaning",
                                ("gpt-6-luna", "claude-haiku-5.5", "gemini-4-hydrogen")),
                               ("drift", "Drift across the main run", ("claude-haiku-4.5", "gpt-4.1-mini"))):
        for name in models:
            entry = numbers[f"{key}.{name}"]
            rows.append([label, name, "", "", cell(numbers, f"{key}.{name}"), PENDING, entry.get("waits_on", "")])
    for task in TESTS:
        rows.append([f"Repeat noise, {TESTS[task].lower()}", "Five models of T-022", "", "",
                     cell(numbers, f"repeat_noise.{task}"), PENDING, "T-022"])
    caption = ("Robustness and measurement checks, each a paired change on the same items. Answer-order rows are "
               "point differences, shuffled minus fixed, where both full runs exist, and PENDING where the shuffled "
               "run hasn't landed. Their intervals need per-row scores. Every other row waits on the ticket named.")
    return table("T5", "T5. Robustness", caption, ["Check", "Model", "Before", "After", "Change", "Interval",
                                                    "Source or ticket"], rows)


def pilot_table(found, numbers):
    rows = []
    for e in [e for e in found if e["run"] == "pilot" and e["task"] == "pairs"]:
        base, key = f"pairs.fixed.{e['slug']}", e["slug"]
        rows.append([e["label"], cell(numbers, f"{base}.answer.loss"), cell(numbers, f"{base}.qa.loss"),
                     cell(numbers, f"{base}.full.loss"),
                     f"{cell(numbers, base + '.context_gain')} {cell(numbers, base + '.context_gain_interval')}",
                     f"{cell(numbers, f'contrast.fixed.{key}.flips')} of "
                     f"{cell(numbers, f'contrast.fixed.{key}.flips_of')}",
                     cell(numbers, f"cei.fixed.{key}.full.loss"), cell(numbers, f"csc.fixed.{key}.full.loss")])
    caption = ("The first pilot reproduced from results/pilot.json, fixed answer order, prompt version 2, thinking "
               "off at temperature 0. The context gain is full view minus reply-only view on indirect answers, "
               "negative favouring context. A historical panel, never compared with shuffled rows.")
    return table("T6", "T6. The first pilot, reproduced", caption,
                 ["Model", "Indirect, reply only", "Indirect, question and reply", "Indirect, full",
                  "Context gain [95%]", "Flips both right", "Emotion", "Sarcasm"], rows)


def letters_table(found, numbers):
    rows = []
    for e in [e for e in found if e["kind"] == "letters" and e["task"] in TESTS]:
        base = f"letters.{e['task']}.{e['slug']}"
        rows.append([e["label"], TESTS[e["task"]], cell(numbers, f"{base}.full.loss"),
                     cell(numbers, f"ref.{e['task']}.even_split"),
                     cell(numbers, f"{base}.letter_mass"), cell(numbers, f"{base}.order_tv")])
    caption = ("Letter-scored local models in their own table, never ranked with direct forecasts (precedent P13). "
               "Letter share is the next-word probability on the answer letters, and order shift is how far the "
               "forecast moves when the letter order flips. Averaging the two orders flattens forecasts, so a model "
               "that only prefers a position lands on the even split.")
    return table("TL", "TL. Letter-scored local models", caption,
                 ["Model", "Test", "Loss", "Even split", "Letter share", "Order shift"], rows)


def frontier_table(found, family):
    rows = []
    for name, test in sorted((family or {}).get("tests", {}).items()):
        rows.append([name, "<.001" if test["p"] < .001 else show(test["p"]),
                     "<.001" if test["adjusted"] < .001 else show(test["adjusted"]), "yes" if test["reject"] else "no"])
    caption = ("The frontier check's eight comparisons of 18 December restated in one Holm family, a sensitivity "
               "check (T-005, T-045). The p-values are read back from each saved 95% interval under a normal "
               "approximation, since the per-row draws stay private. The version 3 analysis replaces them with "
               "bootstrap p-values.")
    return table("T7", "T7. The frontier check, restated with Holm", caption,
                 ["Comparison", "Approximate p", "Holm-adjusted p", "Passes at .05"], rows)


def v3_table(results):
    rows = []
    for task, result in results.items():
        if task == "flips":
            for model, value in result["d"].items():
                rows.append([TESTS["contrast"], model, show(value, signed=True),
                             show_interval(result["d_interval"][model]), "", ""])
            continue
        for c in result["compared"].values():
            rank = result["ranks"].get(c["a"]) if result["ranks"] else None
            rows.append([TESTS[task], f"{c['a']} vs {c['b']}", show(c["estimate"], signed=True),
                         show_interval(c["interval"]), c["verdict"], f"{rank[0]} to {rank[1]}" if rank else ""])
    caption = ("Version 3 comparisons from the per-row file, each test its own Holm family, rank sets simultaneous "
               "by the step-down max-t method. On flipped meaning each row is a model's flip discrimination d.")
    return table("T3v3", "T3. Version 3 comparisons", caption,
                 ["Test", "Comparison", "Estimate", "95% interval", "Verdict", "Rank set"], rows)


def pending_table(numbers):
    rows = [[key, entry["waits_on"], entry["note"]] for key, entry in sorted(numbers.items()) if entry["stub"]]
    caption = ("Every number the paper may cite that doesn't exist yet. Each renders as PENDING until the ticket "
               "named fills it. None has a value.")
    return table("pending", "Pending numbers", caption, ["Key", "Waits on", "What it is"], rows)


def markdown(t):
    lines = [f"# {t['title']}", "", t["caption"], "", "| " + " | ".join(t["columns"]) + " |",
             "| " + " | ".join("---" for _ in t["columns"]) + " |"]
    lines += ["| " + " | ".join(c.replace("|", "/") for c in row) + " |" for row in t["rows"]]
    return "\n".join(lines) + "\n"


def csv_text(t):
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(t["columns"])
    writer.writerows(t["rows"])
    return out.getvalue()


# Figures -----------------------------------------------------------------------------------------------------

COLORS = {"fixed": "#b35806", "shuffled": "#2166ac", "reference": "#666666", "ink": "#1a1a1a", "grid": "#d9d9d9"}


def svg_document(width, height, title, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" '
            f'height="{height}" role="img" aria-label="{escape(title)}" font-family="Helvetica, Arial, sans-serif">'
            f'<title>{escape(title)}</title><rect width="100%" height="100%" fill="#ffffff"/>{body}</svg>\n')


def svg_text(x, y, text, size=12, anchor="start", fill=COLORS["ink"], weight="normal"):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" fill="{fill}" '
            f'font-weight="{weight}">{escape(str(text))}</text>')


def svg_line(x1, y1, x2, y2, color=COLORS["grid"], width=1, dash=None):
    extra = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" '
            f'stroke-width="{width}"{extra}/>')


def svg_marker(x, y, order, number=None):
    """A circle for fixed order and a square for shuffled, so colour isn't the only cue."""
    color = COLORS.get(order, COLORS["reference"])
    shape = (f'<rect x="{x - 5:.1f}" y="{y - 5:.1f}" width="10" height="10" fill="{color}"/>' if order == "shuffled"
             else f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="{color}"/>')
    return shape + (svg_text(x + 7, y - 6, number, 10) if number is not None else "")


def ticks(low, high, most=8):
    """Round tick values from low to high, at the smallest of a few round steps that gives at most `most`."""
    for step in (.05, .1, .2, .25, .5, 1, 2, 5, 10):
        first = math.ceil(round(low / step, 9))
        values = [round(i * step, 9) for i in range(first, math.floor(round(high / step, 9)) + 1)]
        if len(values) <= most:
            return values
    return [low, high]


def tick_label(value):
    return show(float(value), 2) if abs(value) < 10 else f"{value:g}"


def dot_chart(title, rows, low, high, references=(), note="", axis=""):
    """One row per series, each with points and optional interval whiskers on a shared horizontal axis, and
    dashed reference lines. rows hold label and points, each point a value, an order and maybe an interval."""
    left, plot, top, step = 270, 420, 70, 26
    height = top + step * max(len(rows), 1) + 90
    x = lambda v: left + (min(max(v, low), high) - low) / (high - low) * plot
    body = [svg_text(20, 28, title, 15, weight="bold")]
    bottom = top + step * len(rows)
    for t in ticks(low, high):
        body += [svg_line(x(t), top - 10, x(t), bottom), svg_text(x(t), bottom + 16, tick_label(t), 10, "middle")]
    body.append(svg_text(left + plot / 2, bottom + 34, axis, 11, "middle"))
    for i, ref in enumerate(references):
        body += [svg_line(x(ref["value"]), top - 10, x(ref["value"]), bottom, COLORS["reference"], 1, "4 3"),
                 svg_text(x(ref["value"]), top - 14 - 11 * (i % 3), ref["label"], 9, "middle", COLORS["reference"])]
    for i, row in enumerate(rows):
        y = top + step * i + step / 2
        body.append(svg_text(left - 10, y + 4, row["label"], 11, "end"))
        for point in row["points"]:
            if point.get("interval"):
                lo, hi = point["interval"]
                body.append(svg_line(x(lo), y, x(hi), y, COLORS.get(point["order"], COLORS["ink"]), 2))
            body.append(svg_marker(x(point["value"]), y, point["order"]))
    body += [svg_marker(20, height - 30, "fixed"), svg_text(30, height - 26, "fixed answer order", 10),
             svg_marker(150, height - 30, "shuffled"), svg_text(160, height - 26, "shuffled answer orders", 10),
             svg_marker(300, height - 30, "reference"), svg_text(310, height - 26, "second measure, see caption", 10),
             svg_text(20, height - 10, note, 10, fill=COLORS["reference"])]
    return svg_document(left + plot + 40, height, title, "".join(body))


def scatter(title, points, references, xlabel, ylabel, diagonal=False, note=""):
    """Numbered points on a unit square, with the key beside the plot so labels never overlap."""
    left, top, size = 60, 60, 360
    x = lambda v: left + v * size
    y = lambda v: top + (1 - v) * size
    body = [svg_text(20, 28, title, 15, weight="bold")]
    for t in ticks(0, 1):
        body += [svg_line(x(t), top, x(t), top + size), svg_line(left, y(t), left + size, y(t)),
                 svg_text(x(t), top + size + 16, tick_label(t), 10, "middle"),
                 svg_text(left - 6, y(t) + 4, tick_label(t), 10, "end")]
    if diagonal:
        body.append(svg_line(x(0), y(0), x(1), y(1), COLORS["reference"], 1, "4 3"))
    body += [svg_text(left + size / 2, top + size + 34, xlabel, 11, "middle"),
             f'<g transform="rotate(-90 18 {top + size / 2})">{svg_text(18, top + size / 2, ylabel, 11, "middle")}</g>']
    key_x, key_y = left + size + 30, top
    for i, point in enumerate(points, 1):
        body.append(svg_marker(x(point["x"]), y(point["y"]), point["order"], i))
        body.append(svg_text(key_x, key_y + 14 * i, f"{i}  {point['label']} ({point['order']})", 10))
    for j, ref in enumerate(references):
        body += [f'<path d="M{x(ref["x"]):.1f} {y(ref["y"]) - 6:.1f} l6 10 h-12 z" fill="{COLORS["reference"]}"/>',
                 svg_text(key_x, key_y + 14 * (len(points) + 2 + j), f"triangle  {ref['label']}", 10,
                          fill=COLORS["reference"])]
    body.append(svg_text(20, top + size + 56, note, 10, fill=COLORS["reference"]))
    return svg_document(key_x + 330, top + size + 70, title, "".join(body))


def pending_svg(title, waits_on, what):
    body = (svg_text(20, 30, title, 15, weight="bold") +
            '<rect x="20" y="50" width="640" height="120" fill="#f4f4f4" stroke="#999999" stroke-dasharray="6 4"/>' +
            svg_text(340, 100, "STUB. PENDING, no data yet", 20, "middle", "#555555", "bold") +
            svg_text(340, 128, f"Waits on {waits_on}", 12, "middle", "#555555") +
            svg_text(340, 150, what, 11, "middle", "#555555"))
    return svg_document(680, 190, title, body)


def design_svg(data):
    title = data["title"]
    body = [svg_text(20, 28, title, 15, weight="bold"),
            svg_text(20, 48, "Invented example, not from any dataset", 11, fill=COLORS["reference"])]
    for i, row in enumerate(data["example"]):
        x0 = 20 + i * 340
        body += [f'<rect x="{x0}" y="64" width="320" height="150" rx="8" fill="#f7f7f7" stroke="#bbbbbb"/>',
                 svg_text(x0 + 14, 90, f"Question. {row['question']}", 12),
                 svg_text(x0 + 14, 114, f"Reply. {row['reply']}", 12),
                 svg_text(x0 + 14, 142, f"Readers read it as {row['reading']}", 12, weight="bold")]
        for v in range(5):
            screening = v < 2
            body.append(f'<rect x="{x0 + 14 + v * 24}" y="160" width="18" height="18" '
                        f'fill="{"#bbbbbb" if screening else COLORS["ink"]}"/>')
        body.append(svg_text(x0 + 140, 174, "2 screening votes, 3 scoring votes", 10))
        body.append(svg_text(x0 + 14, 202, "Same reply and setting, only the question changes", 10,
                             fill=COLORS["reference"]))
    for i, sentence in enumerate(data["caption"].split(". ")):
        body.append(svg_text(20, 240 + 14 * i, sentence.rstrip(".") + ".", 10, fill=COLORS["reference"]))
    return svg_document(700, 256 + 14 * data["caption"].count(". "), title, "".join(body))


def figure(ident, title, caption, stub_flag, data, svg, waits_on=None):
    return dict(id=ident, title=title, caption=caption, stub=stub_flag, waits_on=waits_on, data=data, svg=svg)


def pending_figure(ident, title, waits_on, what):
    return figure(ident, title, f"PENDING. {what}", True, None, pending_svg(title, waits_on, what), waits_on)


def figures(found, references, numbers, results=None):
    refs = references_by_task(references)
    made = []
    example = [dict(question="Coming to dinner?", reply="I have to work late", reading="no"),
               dict(question="Busy tonight?", reply="I have to work late", reading="yes")]
    f1 = dict(title="F1. The design", example=example, fictional=True,
              caption=("A flip keeps the reply and setting and changes only the question. Two votes per row pick "
                       "the pair and three other votes score it. Absence from Circa, CEI and CSC is checked in T-055."))
    made.append(figure("F1", f1["title"], f1["caption"], False, f1, design_svg(f1)))

    points, rows = [], []
    for e in [e for e in found if e["task"] == "contrast" and e["kind"] == "main" and e["model"].get("by_screen")]:
        shift, stable = e["model"]["by_screen"]["shift"], e["model"]["by_screen"]["stable"]
        point = dict(label=e["label"], order=e["order"], source=e["source"],
                     x=shift["both_reversed"] / shift["reversals"],
                     y=1 - stable["both_stable"] / stable["same_majority"])
        points.append(point)
    ref_points = []
    for key in ("usual_mix", "word_counter_reply", "word_counter_question_reply"):
        ref = refs.get("contrast", {}).get(key)
        if ref and ref.get("by_screen"):
            shift, stable = ref["by_screen"]["shift"], ref["by_screen"]["stable"]
            ref_points.append(dict(label=ref["label"], x=shift["both_reversed"] / shift["reversals"],
                                   y=1 - stable["both_stable"] / stable["same_majority"]))
    title = "F2 (proxy). Flips both right against stable pairs missed"
    caption = ("A proxy from saved exact-label counts. The x axis is the share of confirmed flips with both rows' "
               "top answers matching readers, and the y axis the share of stable pairs not both right. The planned "
               "axes, flips followed and stable pairs broken by the sides rule, need per-pair records (T-033). "
               "Far right and low is best. Fixed and shuffled rows sit together here only with their order named.")
    made.append(figure("F2", title, caption, False, dict(points=points, references=ref_points),
                       scatter(title, points, ref_points, "share of confirmed flips both right",
                               "share of stable pairs not both right", note="Proxy axes. See the caption.")))

    rows = []
    for e in [e for e in found if e["task"] == "pairs" and e["kind"] == "main"]:
        model, views = e["model"], e["model"]["views"]
        series = []
        if "delta" in model:
            series.append(dict(value=model["delta"], interval=model["interval"], order=e["order"],
                               what="full minus reply only"))
        if "qa" in views:
            series.append(dict(value=views["full"]["loss"] - views["qa"]["loss"], interval=None, order="reference",
                               what="full minus question and reply"))
        if series:
            rows.append(dict(label=f"{e['label']} ({e['order']})", points=series, source=e["source"]))
    title = "F3. Setting effect on indirect answers"
    caption = ("Full view minus a reduced view, negative favouring more context. Coloured points with intervals are "
               "full minus reply only from the run files. Grey points are full minus question and reply, point "
               "estimates only. The version 2.1 rerun (T-027) and recalibrated gains (T-049) are PENDING.")
    made.append(figure("F3", title, caption, False, dict(rows=rows),
                       dot_chart(title, rows, -1.2, .2, [dict(value=0, label="no change")],
                                 "Grey points have no interval.", "loss difference, lower favours context")))

    rows = []
    for e in [e for e in found if e["task"] == "cei" and e["kind"] == "main"]:
        series = [dict(value=e["model"]["views"]["full"]["loss"], interval=None, order=e["order"], what="raw")]
        soft = numbers.get(f"cei.softened.{e['slug']}")
        if soft and not soft["stub"]:
            series.append(dict(value=soft["value"], interval=None, order="reference", what="softened, one weight"))
        rows.append(dict(label=f"{e['label']} ({e['order']})", points=series, source=e["source"]))
    lines = [dict(value=r["loss"], label=r["label"]) for r in references["tests"]["cei"]["references"]
             if r["key"] in ("even_split", "type_mix", "readers_each_other")]
    floor = numbers.get("audit.noise_floor.cei")
    if floor:
        lines.append(dict(value=floor["value"], label="Noise floor"))
    title = "F4. Emotion calibration ladder"
    caption = ("Raw emotion loss per model, and in grey the loss after softening toward an even split by one weight "
               "shared by six systems. Dashed lines mark the even split, the same-subtype mix, readers predicting "
               "each other and the noise floor, the last two references no model can reach. Never a ranking.")
    made.append(figure("F4", title, caption, False, dict(rows=rows, references=lines),
                       dot_chart(title, rows, .6, 1.25, lines, "Emotion is a diagnostic, never a ranking.",
                                 "Brier loss, lower is better")))

    made.append(pending_figure("F5", "F5. Score split", "T-032, T-045",
                               "Concentration cost against alignment credit needs per-row forecasts"))
    points = []
    for e in [e for e in found if e["task"] == "cei" and e["kind"] == "main" and "confidence" in e["model"]]:
        points.append(dict(label=e["label"], order=e["order"], x=e["model"]["confidence"]["predicted"],
                           y=e["model"]["confidence"]["observed"], source=e["source"]))
    title = "F6. Confidence on emotion"
    caption = ("Each model's mean probability on its favourite emotion against the share of reader votes that "
               "emotion got. Points under the diagonal are overconfident. A full reliability diagram by bins needs "
               "per-row forecasts (T-045).")
    made.append(figure("F6", title, caption, False, dict(points=points),
                       scatter(title, points, [], "mean top probability", "share of votes on the top choice", True,
                               "Diagonal is perfect confidence.")))

    rows = []
    for task in ("pairs", "contrast", "cei", "csc"):
        fixed, shuffled = first_main(found, task, "fixed"), first_main(found, task, "shuffled")
        for name in sorted(set(fixed) & set(shuffled)):
            rows.append(dict(label=f"{fixed[name]['label']}, {TESTS[task].lower()}",
                             points=[dict(value=fixed[name]["model"]["views"]["full"]["loss"], order="fixed"),
                                     dict(value=shuffled[name]["model"]["views"]["full"]["loss"], order="shuffled")]))
    title = "F7. Answer order"
    caption = ("Full-view loss for every model saved under both the fixed and the shuffled answer orders on the "
               "same items. Probability by listed position waits on T-006 and the balanced main run.")
    made.append(figure("F7", title, caption, False, dict(rows=rows),
                       dot_chart(title, rows, 0, 1.2, [], "Position leans PENDING (T-006).",
                                 "Brier loss, lower is better")))
    made.append(pending_figure("F8", "F8. Settings and thinking", "T-026, T-043",
                               "The settings bridge and the thinking check haven't run"))
    made.append(pending_figure("F9", "F9. Emotion leans", "T-045, T-050",
                               "Signed leans toward anger and toward joy plus trust need per-row forecasts"))
    ranks = [(task, r) for task, r in (results or {}).items() if task != "flips" and r.get("ranks")]
    if ranks:
        rows = [dict(label=f"{model}, {TESTS[task].lower()}", points=[dict(value=sum(span) / 2, interval=span,
                                                                          order="shuffled")])
                for task, r in ranks for model, span in r["ranks"].items()]
        top = max(span[1] for _, r in ranks for span in r["ranks"].values())
        made.append(figure("F10", "F10. Rank sets", "Simultaneous rank sets per test from the version 3 analysis.",
                           False, dict(rows=rows), dot_chart("F10. Rank sets", rows, 0, top + 1, [], "",
                                                             "rank, 1 is lowest loss")))
    else:
        made.append(pending_figure("F10", "F10. Rank sets", "T-045",
                                   "Simultaneous rank sets need the version 3 per-row scores"))
    return made


# Build and write -----------------------------------------------------------------------------------------------

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(results=RESULTS, protocol=PROTOCOL):
    runs = [read(p) for p in sorted((results / "runs").glob("*.json"))]
    planned, lineup_source = load_lineup(protocol)
    inputs = [results / "pilot.json", results / "references.json", results / "status.json",
              *sorted((results / "runs").glob("*.json"))] + ([protocol] if protocol.exists() else [])
    return dict(pilot=read(results / "pilot.json"), references=read(results / "references.json"),
                status=read(results / "status.json"), runs=runs, planned=planned, lineup_source=lineup_source,
                inputs={p.name: digest(p) for p in inputs})


def build(data, rows_doc=None, rows_source=None, draws=stats.DRAWS):
    """Every number, table and figure from loaded inputs. rows_doc is an already-read per-row file."""
    found = entries(data["pilot"], data["runs"], data["planned"])
    numbers = {}
    design_numbers(numbers, data["status"])
    data_numbers(numbers, data["pilot"])
    reference_numbers(numbers, data["references"])
    quoted_numbers(numbers)
    entry_numbers(numbers, found, data["references"])
    shuffled_stubs(numbers, data["planned"])
    order_numbers(numbers, found, data["planned"])
    pilot_numbers(numbers, data["pilot"], found)
    family = frontier_numbers(numbers, found)
    softened_numbers(numbers, data["runs"], data["planned"])
    spend_numbers(numbers, data["pilot"], data["runs"])
    planning_numbers(numbers, found)
    stub_numbers(numbers)
    results = v3_numbers(numbers, rows_doc, rows_source, draws) if rows_doc else None
    tables = [datasets_table(numbers), models_table(data["planned"], found, numbers)]
    for i, task in enumerate(TESTS):
        tables.append(results_table(task, "shuffled", found, data["planned"], data["references"], numbers,
                                    f"T3{'abcd'[i]}"))
        tables.append(results_table(task, "fixed", found, data["planned"], data["references"], numbers,
                                    f"A{i + 1}"))
    tables += [exposure_table(numbers), robustness_table(found, data["planned"], numbers),
               pilot_table(found, numbers), letters_table(found, numbers), frontier_table(found, family)]
    if results:
        tables.append(v3_table(results))
    tables.append(pending_table(numbers))
    return dict(numbers=numbers, tables=tables, figures=figures(found, data["references"], numbers, results),
                entries=found, results=results)


def file_name(ident, title):
    """A file name such as t3a-indirect-answers-shuffled-answer-orders, from the id and the title's words."""
    _, _, rest = title.partition(". ")
    return re.sub(r"[^a-z0-9]+", "-", (f"{ident} {rest}" if rest else title).lower()).strip("-")


def write(built, data, out=PAPER):
    """Write tables, figures and numbers.json under out, refusing any folder inside results/."""
    out = out.resolve()
    if out == RESULTS.resolve() or RESULTS.resolve() in out.parents:
        raise ValueError("Refusing to write inside results/")
    for sub in ("tables", "figures"):
        (out / sub).mkdir(parents=True, exist_ok=True)
    for t in built["tables"]:
        name = file_name(t["id"], t["title"])
        (out / "tables" / f"{name}.md").write_text(markdown(t), encoding="utf-8")
        (out / "tables" / f"{name}.csv").write_text(csv_text(t), encoding="utf-8")
    for f in built["figures"]:
        name = file_name(f["id"], f["title"])
        # A placeholder figure's files carry STUB in their names, and the other variant of the same figure is
        # removed so a stale placeholder never sits beside a real figure, or the reverse.
        stale = name if f["stub"] else f"{name}-STUB"
        name = f"{name}-STUB" if f["stub"] else name
        for suffix in (".json", ".svg"):
            (out / "figures" / f"{stale}{suffix}").unlink(missing_ok=True)
        body = {k: v for k, v in f.items() if k != "svg"}
        (out / "figures" / f"{name}.json").write_text(json.dumps(body, indent=2, allow_nan=False) + "\n", "utf-8")
        (out / "figures" / f"{name}.svg").write_text(f["svg"], encoding="utf-8")
    document = dict(schema=1, builder="analysis_v3.py", lineup=data["lineup_source"], inputs=data["inputs"],
                    numbers=built["numbers"])
    (out / "numbers.json").write_text(json.dumps(document, indent=2, sort_keys=True, allow_nan=False,
                                                 ensure_ascii=False) + "\n", encoding="utf-8")


def summary(built):
    numbers = built["numbers"]
    real = sum(not n["stub"] for n in numbers.values())
    lines = [f"{real} numbers with a source and {len(numbers) - real} STUB numbers marked PENDING",
             f"{len(built['tables'])} tables, {sum(t['pending'] > 0 for t in built['tables'])} with PENDING rows",
             f"{len(built['figures'])} figures, {sum(f['stub'] for f in built['figures'])} PENDING"]
    for task in TESTS:
        saved = sorted({e["order"] for e in built["entries"] if e["task"] == task and e["kind"] == "main"})
        lines.append(f"{TESTS[task]}: saved main rows in {', '.join(saved) or 'no'} order")
    return "\n".join(lines)


def main():
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument("--rows", type=Path, help="private per-row scores from the version 3 scorer")
    cli.add_argument("--out", type=Path, default=PAPER, help="folder for tables, figures and numbers.json")
    cli.add_argument("--dry-run", action="store_true", help="build in memory and print the summary only")
    args = cli.parse_args()
    data = load()
    rows_doc = read_rows(args.rows) if args.rows else None
    built = build(data, rows_doc, f"per-row file {args.rows.name}" if args.rows else None)
    if not args.dry_run:
        write(built, data, args.out)
    print(summary(built))


if __name__ == "__main__":
    main()
