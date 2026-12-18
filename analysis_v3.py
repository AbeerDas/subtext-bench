"""Build the paper's tables, figures and number file from the committed aggregate results.

python3.12 analysis_v3.py                  write paper/tables, paper/figures and paper/numbers.json
python3.12 analysis_v3.py --rows FILE      also run the version 3 statistics on per-row scores kept outside git
python3.12 analysis_v3.py --dry-run        build everything in memory and print the summary, writing nothing

It reads results/pilot.json, every results/runs/*.json, every results/diagnostics/*.json, results/references.json,
the budget in results/status.json and the lineup table in section 5 of docs/protocol-v3.md. It never reads model
answers, prompts or source rows. Run files are read generically, so a run that lands later joins the tables on
the next build, and a run that states no answer order is read as the pilot's fixed order unless its setting note
says shuffled.

Every number the paper cites goes into paper/numbers.json with the file and field it came from. A number that
can't exist yet, such as a version 3 score or a gate's outcome, is a STUB entry with "stub": true, no value and
the ticket that fills it. Tables and figures show those as PENDING. No STUB carries a value, a run, diagnostics
or per-row file marked as a stub is refused, and nothing here writes inside results/.

The per-row file for --rows is written by the version 3 scorer (T-033) and stays outside git, since it holds a
score for every item. Its shape is
  {"schema": 1, "anchor": NAME, "smallest_gap": {TASK: GAP},
   "groups": {"frontier": [...], "older": [...], "anchors": [...], "opus45": NAME},
   "tests": {TASK: {"rows": [{"key", "unit", "group", "situation"}], "scores": {NAME: {ROW KEY: LOSS}},
                    "strict": {NAME: {ROW KEY: LOSS}}},
             "flips": {"pairs": [{"key", "group"}], "values": {NAME: {PAIR KEY: 0 or 1}},
                       "strict": {NAME: {PAIR KEY: 0 or 1}}}}}
where TASK is pairs, cei or csc, a NAME starting "ref:" is a yardstick from references.py, a NAME ending
"~softened" is a model's softened forecast, a NAME ending "~qa" is a model's question-and-reply view on pairs for
RQ2, and model names may be blinding codes. Only sarcasm rows carry a situation, which the two-way interval
needs. "strict" holds the same names scored with every arithmetic slip charged as unusable, the strict row of
protocol section 11. In "flips" a pair's group is "flip" or "stable", and its value is 1 when the model followed a
confirmed flip or broke a stable pair, by the sides rule of protocol section 7. smallest_gap is each test's
smallest gap worth reporting from the freeze document, and RQ2 uses the pairs gap.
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
import grade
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
# Gate G18's five story legs, each one side's mean d minus the other's (protocol section 15).
LEGS = {"S1": ("frontier", "counter"), "S2": ("frontier", "opus45"), "S3": ("frontier", "older"),
        "S4": ("older", "counter"), "S5": ("anchors", "counter")}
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
# T-031 plans the lead's power around about 50 fresh flips, matched by as many stable pairs.
PLANNED_FRESH_FLIPS = 50
# Gate G6 in TICKETS.md: listener wording moves paired loss by more than .02, interval clear of zero, for at least
# two of the models run. The follow-up protocol's wording for the same round asks instead for a shift of .02 or
# more on both of the two models it planned, so both readings are computed and the owner settles which governs.
LISTENER_SHIFT = .02
LISTENER_MODELS_NEEDED = 2
LISTENER_ROUND_MODELS = ("gpt-4.1-mini", "claude-haiku-4.5")
# The position-lean rule for gate G2 in the follow-up protocol: a slot's average excess of at least .05, interval
# clear of zero. Read as written, it counts leans toward a slot only.
LEAN_EXCESS = .05
# Gate G5 asks about the six fixed-order models besides this one, whose order effect was already known.
ORDER_BRIDGE_KNOWN = "claude-haiku-4.5"
# An invented two-option forecast in percent and invented reader votes, scored for the paper's worked example.
WORKED_EXAMPLE = ((70, 30), (3, 1))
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
    ("protocol.lineup_planned", 22, "22", "docs/protocol-v3.md", "section 5"),
    ("protocol.lineup_without_fable", 21, "21", "docs/protocol-v3.md", "section 5"),
    ("protocol.flips_by_sides", 48, "48", "docs/protocol-v3.md", "section 7"),
    ("protocol.alpha", .05, ".05", "docs/protocol-v3.md", "Appendix A, familywise_alpha"),
    ("protocol.material_order", .02, ".02", "docs/protocol-v3.md", "section 15, G5"),
    ("precedent.circa_answer_only", 81.7, "81.7%", "docs/precedents.md", "P3"),
    ("story.circa_answers", 34268, "34,268", "docs/research-story.md", "chapter 2"),
    ("story.i_guess", 12, "12", "docs/research-story.md", "chapter 2"),
    ("story.whatever", 24, "24", "docs/research-story.md", "chapter 2"),
    ("story.audit_agents", 45, "45", "docs/research-story.md", "chapter 5"),
    ("story.ledger_usd", 30.82, "$30.82", "docs/research-story.md", "Running ledger"),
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
    ("lead.S2_equivalent", "T-048", "Whether two one-sided tests place S2 within the flip margin"),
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


def percent(share):
    """A planning chance in whole percent, never printed as a certain 100%."""
    return ">99%" if share >= .995 else f"{100 * share:.0f}%"


def interval_number(interval, source, field, kind="computed", note=""):
    return number(list(interval), source, field, show_interval(interval), kind, note)


# Inputs ------------------------------------------------------------------------------------------------

def read(path):
    try:
        return json.loads(path.read_text("utf-8"))
    except (OSError, ValueError) as error:
        raise ValueError(f"{path.name}: {error}") from None


def refuse_stub(doc, path):
    """The document, unless it is marked as a placeholder by a "stub": true field or STUB in its file name, so
    simulated numbers can never become paper numbers."""
    if (isinstance(doc, dict) and doc.get("stub")) or "stub" in path.name.lower():
        raise ValueError(f"Refusing {path.name}, a STUB file can't feed the paper's numbers")
    return doc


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


def make_entry(task, run_id, source, field, model, planned, order, kind, comparison=None):
    ident = model.get("run", {}).get("model", "")
    match = find(planned, ident, model.get("label"))
    label = match["label"] if match else (model.get("label") or ident)
    return dict(task=task, run=run_id, source=source, field=field, model=model, label=label,
                slug=match["slug"] if match else slug(label), planned=match, order=order, kind=kind,
                comparison=comparison or {}, usd=model.get("run", {}).get("usd", 0))


def entries(pilot, runs, planned):
    """One entry per model, run and test, the flat list every table and number reads. Pilot rows come first,
    then run files in name order, so the first entry for a model, test and order is the earliest saved."""
    expected = {task: pilot["tasks"][task]["rows"] for task in TESTS}
    found = []
    for task in TESTS:
        for provider, model in pilot["tasks"][task]["direct"].items():
            found.append(make_entry(task, "pilot", "results/pilot.json", f"tasks.{task}.direct.{provider}", model,
                                    planned, "fixed", "main"))
    for run in runs:
        if run.get("task") not in TESTS:
            continue
        for key, model in run["models"].items():
            comparison = run.get("comparison", {}).get(key)
            found.append(make_entry(run["task"], run["id"], f"results/runs/{run['id']}.json", f"models.{key}",
                                    model, planned,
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
    """Method constants read from the code that sets them, so the paper's draw count or order count can't drift."""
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


def data_numbers(numbers, pilot, references):
    """Each test's rows, units, votes and option count, and the flipped-meaning set's screened and confirmed pairs.
    Confirmed pairs are counted by the primary yardstick, which answers every row, so a model's unusable pair never
    shrinks the count."""
    for task in TESTS:
        test, field = pilot["tasks"][task], f"tasks.{task}"
        for name in ("rows", "units", "votes"):
            put(numbers, f"data.{task}.{name}", number(test[name], "results/pilot.json", f"{field}.{name}"))
        options = round(1 / (1 - test["uniform"]))
        put(numbers, f"data.{task}.options", number(options, "results/pilot.json", f"{field}.uniform",
                                                    note="An even split scores 1 - 1/k on k options"))
        put(numbers, f"data.{task}.votes_per_row", number(round(test["votes"] / test["rows"]), "results/pilot.json",
                                                          f"{field}.votes over rows"))
    provider, model = next(iter(pilot["tasks"]["contrast"]["direct"].items()))
    field = f"tasks.contrast.direct.{provider}.by_screen"
    for key, part in (("screened_shifts", "shift"), ("screened_stable", "stable")):
        value = model["by_screen"][part]["complete"] + model["by_screen"][part]["excluded"]
        put(numbers, f"data.contrast.{key}", number(value, "results/pilot.json", f"{field}.{part}.complete"))
    i, ref = next((i, r) for i, r in enumerate(references["tests"]["contrast"]["references"])
                  if r["key"] == PRIMARY["contrast"])
    field = f"tests.contrast.references[{i}].by_screen"
    for key, part, count in (("confirmed_flips", "shift", "reversals"), ("confirmed_stable", "stable", "same_majority")):
        put(numbers, f"data.contrast.{key}", number(ref["by_screen"][part][count], "results/references.json",
                                                    f"{field}.{part}.{count}"))


def example_numbers(numbers):
    """The paper's worked score, an invented forecast and invented votes scored by grade.loss."""
    forecast, votes = WORKED_EXAMPLE
    source, kind = "analysis_v3.WORKED_EXAMPLE", "constant"
    for name, value in (("forecast_yes", forecast[0]), ("forecast_no", forecast[1]), ("votes_yes", votes[0]),
                        ("votes_no", votes[1])):
        put(numbers, f"example.{name}", number(value, source, name, kind=kind, note="Invented"))
    loss = grade.loss([x / 100 for x in forecast], votes)
    put(numbers, "example.loss", number(loss, source, "grade.loss", kind=kind, note="Invented"))
    put(numbers, "example.even_split", number(grade.loss([.5, .5], votes), source, "grade.loss of an even split",
                                              kind=kind, note="Invented"))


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
    """The first pilot's cost, response count and range of flips both right."""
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


def counter_family_numbers(numbers, found):
    """How many of the models first run in a fixed order trail the reply-only word counter under shuffled orders,
    tested together in one Holm family rather than counted from point estimates. Each p-value is read back from the
    run file's saved interval, as in the restated frontier check."""
    picked = [e for e in first_main(found, "pairs", "shuffled").values()
              if e["planned"] and e["planned"]["family"] in ("anchors", "older")
              and "word_counter_reply" in e["comparison"]]
    if not picked:
        return
    gaps = {e["slug"]: e["comparison"]["word_counter_reply"] for e in picked}
    family = stats.holm("Fixed-order models against the reply-only counter, shuffled orders",
                        {name: approximate_p(gap["delta"], gap["interval"]) for name, gap in gaps.items()})["tests"]
    sources = " and ".join(sorted({e["source"] for e in picked}))
    note = "Normal approximation from saved intervals. Bootstrap p-values from per-row scores replace it (T-045)"
    put(numbers, "pairs.shuffled.counter_family_size", number(len(gaps), sources, "comparisons in the family"))
    for group in ("anchors", "older"):
        trails = sum(family[e["slug"]]["reject"] and gaps[e["slug"]]["delta"] > 0
                     for e in picked if e["planned"]["family"] == group)
        put(numbers, f"pairs.shuffled.{group}.trails_counter", number(
            trails, sources, "Holm rejections at .05 with the model's loss above comparison.*.word_counter_reply",
            note=note))


def softened_numbers(numbers, runs, planned):
    """Each system's emotion loss softened by one shared weight, from any emotion run whose comparison carries it,
    keyed by the run's answer order, such as cei.fixed.softened.gpt-6.3-astra, so a fixed-order value never stands
    for a shuffled one. The first run to carry a system in an order wins."""
    values = {}
    for run in runs:
        if run.get("task") != "cei":
            continue
        order, source = order_of(run, {}), f"results/runs/{run['id']}.json"
        base = f"cei.{order}.softened"
        for key, row in run.get("comparison", {}).items():
            if isinstance(row, dict) and "softened_one_weight" in row:
                match = find(planned, "", row.get("label"))
                name = match["slug"] if match else slug(row.get("label", key))
                if f"{base}.{name}" not in numbers:
                    put(numbers, f"{base}.{name}", number(row["softened_one_weight"], source,
                                                          f"comparison.{key}.softened_one_weight"))
                    values.setdefault(order, []).append((row["softened_one_weight"], source))
        prior = run.get("references", {}).get("usual_mix")
        if prior is not None and run.get("shared_rows") and f"{base}.prior" not in numbers:
            put(numbers, f"{base}.prior", number(prior, source, "references.usual_mix"))
            put(numbers, f"{base}.shared_rows", number(run["shared_rows"], source, "shared_rows"))
    for order, found in values.items():
        sources, base = " and ".join(sorted({s for _, s in found})), f"cei.{order}.softened"
        put(numbers, f"{base}.lowest", number(min(v for v, _ in found), sources,
                                              "min of comparison.*.softened_one_weight"))
        put(numbers, f"{base}.highest", number(max(v for v, _ in found), sources,
                                               "max of comparison.*.softened_one_weight"))
        put(numbers, f"{base}.systems", number(len(found), sources, "count of softened systems"))


def spend_numbers(numbers, pilot, runs, diagnostics=()):
    """Model spend the result files record. A rescored model records nothing, so nothing is counted twice."""
    total = sum(t["cost"] for t in pilot["totals"].values())
    total += sum(m.get("run", {}).get("usd", 0) for run in runs for m in run["models"].values())
    total += sum(d.get("usd", 0) for d in diagnostics)
    put(numbers, "spend.in_run_files_usd", number(total, "results/pilot.json, results/runs and results/diagnostics",
                                                  "totals.*.cost plus models.*.run.usd plus usd",
                                                  f"${total:.2f}",
                                                  note="Excludes trial and format calls kept only in the ledger"))


def success_shares(rates):
    """The chance of each share of a group's models succeeding on one pair, each model succeeding independently at
    its own rate, as {share: chance}."""
    chances = {0: 1.}
    for rate in rates:
        step = {}
        for hits, chance in chances.items():
            step[hits + 1] = step.get(hits + 1, 0.) + chance * rate
            step[hits] = step.get(hits, 0.) + chance * (1 - rate)
        chances = step
    return {hits / len(rates): chance for hits, chance in chances.items()}


def leg_differences(first, second, scale=1000):
    """Per-pair score differences for one story leg under the planning assumptions, each value repeated in
    proportion to its chance. first and second hold each side's (follow rate, break rate) per model. A flip pair
    scores twice the gap in mean follows and a stable pair minus twice the gap in mean breaks, as flip_scores scores
    equal numbers of each, so the differences average to the gap in d."""
    values = []
    for part, sign in ((0, 2), (1, -2)):
        for x, p in success_shares([r[part] for r in first]).items():
            for y, q in success_shares([r[part] for r in second]).items():
                values += [sign * (x - y)] * round(scale * p * q)
    return values


def planning_numbers(numbers, found, references, sims=stats.DRAWS):
    """Planning power for each of gate G18's five story legs from flip counts saved under shuffled orders, the
    order the main run's balanced lists resemble, as T-031 asks.

    Saved counts are by exact label, so following a flip is read as getting both rows right and breaking a stable
    pair as not getting both right, a proxy for the sides rule of protocol section 7, and an unusable pair counts as
    a miss. Each model is assumed to succeed on each pair independently at its own measured rate. Both are planning
    assumptions, so these numbers are kind planning and never a result. Power is the chance of finding the planned
    gap in its own direction on PLANNED_FRESH_FLIPS flips and as many stable pairs, at Holm's first step in the
    family of five legs, a floor on what Holm gives, and alone for S2.
    """
    shuffled = first_main(found, "contrast", "shuffled")
    counter = references_by_task(references)["contrast"][PRIMARY["contrast"]]["by_screen"]
    flips, stable = counter["shift"]["reversals"], counter["stable"]["same_majority"]

    def rates(screen):
        return screen["shift"]["both_reversed"] / flips, 1 - screen["stable"]["both_stable"] / stable

    picked = {g: [e for e in shuffled.values() if e["planned"] and e["planned"]["family"] == g]
              for g in ("frontier", "older", "anchors")}
    picked["opus45"] = [shuffled["claude-opus-4.5"]] if "claude-opus-4.5" in shuffled else []
    if not all(picked.values()):
        return
    groups = {g: [rates(e["model"]["by_screen"]) for e in members] for g, members in picked.items()}
    groups["counter"] = [rates(counter)]
    sources = " and ".join(sorted({e["source"] for members in picked.values() for e in members}
                                  | {"results/references.json"}))
    note = ("Planning only. Exact-label counts stand in for the sides rule, an unusable pair counts as a miss, and "
            "each model succeeds on each pair independently at its own shuffled-order rate")
    for group, values in groups.items():
        for i, name in enumerate(("follow", "break")):
            put(numbers, f"planning.{group}.{name}", number(fmean(r[i] for r in values), sources,
                                                            f"mean {name} rate by exact label", kind="planning",
                                                            note=note))
    units = 2 * PLANNED_FRESH_FLIPS
    for leg, (first, second) in LEGS.items():
        gap = (fmean(r[0] for r in groups[first]) - fmean(r[0] for r in groups[second])
               - fmean(r[1] for r in groups[first]) + fmean(r[1] for r in groups[second]))
        differences = leg_differences(groups[first], groups[second])
        put(numbers, f"planning.{leg}.gap", number(gap, sources, f"planned gap in d, {first} minus {second}",
                                                   show(gap, signed=True), kind="planning", note=note))
        sizes = ((5, "power"), (1, "power_alone")) if leg == "S2" else ((5, "power"),)
        for family_size, name in sizes:
            value = stats.power(differences, gap, units, family_size=family_size, sims=sims)
            put(numbers, f"planning.{leg}.{name}", number(
                value, sources, f"stats.power on {PLANNED_FRESH_FLIPS} flips and {PLANNED_FRESH_FLIPS} stable pairs, "
                                f"family of {family_size}", percent(value), kind="planning", note=note))


def range_numbers(numbers, found, references):
    """Per test and order, how many planned models have a full run, their lowest and highest loss, and how many
    score worse than an even split. Point estimates only, used to describe a set of rows without naming a winner."""
    refs = references_by_task(references)
    for task in TESTS:
        for order in ("fixed", "shuffled"):
            every = [e for e in first_main(found, task, order).values() if e["planned"]]
            groups = [("", every)] + [(f".{family}", [e for e in every if e["planned"]["family"] == family])
                                      for family in ("anchors", "older", "frontier")]
            for suffix, picked in groups:
                if picked:
                    describe(numbers, f"{task}.{order}{suffix}", picked, refs[task], PRIMARY[task])


def describe(numbers, base, picked, refs, primary):
    """Count, lowest and highest loss, how many sit above the even split and the primary yardstick, and on
    flipped meaning the fewest and most flips both right, for one set of entries."""
    losses = [e["model"]["views"]["full"]["loss"] for e in picked]
    source = " and ".join(sorted({e["source"] for e in picked}))
    field = "views.full.loss of each planned model's earliest full run"
    put(numbers, f"{base}.models", number(len(picked), source, f"count of {field}"))
    put(numbers, f"{base}.loss_lowest", number(min(losses), source, f"min of {field}"))
    put(numbers, f"{base}.loss_highest", number(max(losses), source, f"max of {field}"))
    for name, ref in (("even", "even_split"), ("primary", primary)):
        put(numbers, f"{base}.worse_than_{name}", number(
            sum(loss > refs[ref]["loss"] for loss in losses), f"{source} and results/references.json",
            f"count of {field} above {ref}", note="Point estimates, no interval"))
    flips = [e["model"]["by_screen"]["shift"]["both_reversed"] for e in picked if e["model"].get("by_screen")]
    if flips:
        put(numbers, f"{base}.flips_fewest", number(min(flips), source, "min of by_screen.shift.both_reversed"))
        put(numbers, f"{base}.flips_most", number(max(flips), source, "max of by_screen.shift.both_reversed"))


def yes_no(flag):
    return "yes" if flag else "no"


def clear_of_zero(interval):
    return interval[0] > 0 or interval[1] < 0


def met(flag):
    return "met" if flag else "not met"


def diagnostic_numbers(numbers, diagnostics, planned):
    """Numbers from the order, wording and position checks in results/diagnostics, read by the fields each carries
    rather than by file name, so a later check of the same shape joins in. Files come in name order, which starts
    with the date, so a model checked twice keeps its latest result, while the counts a file makes of its own
    records, mismatched prompts and reversed orderings, add up across files. Gate outcomes stay stubs, since the
    story records them, and the counts here only say how many models met each committed rule."""
    listener, bridge, position, mismatched, reversed_pairs = {}, {}, {}, {}, {}
    for diagnostic in diagnostics:
        source, names = f"results/diagnostics/{diagnostic['id']}.json", {}
        for key, model in diagnostic.get("models", {}).items():
            match = find(planned, model.get("run", {}).get("model", ""), model.get("label"))
            name = names[key] = match["slug"] if match else slug(model.get("label", key))
            field = f"models.{key}"
            if "listener_minus_speaker" in model and "interval" in model:
                listener[name] = (model["listener_minus_speaker"], model["interval"], source, field)
            for task, check in model.get("tasks", {}).items():
                if "shuffled_minus_fixed" in check:
                    bridge[task, name] = (check, source, f"{field}.tasks.{task}")
            if "slots" in model:
                position[name] = (model["slots"], source, f"{field}.slots")
        if "mismatched_records" in diagnostic:
            mismatched[source] = diagnostic["mismatched_records"]
        if "reversed_pairs" in diagnostic:
            reversed_pairs[source] = sum(ORDER_BRIDGE_KNOWN not in (names.get(a), names.get(b))
                                         for pairs in diagnostic["reversed_pairs"].values() for a, b in pairs)
    listener_numbers(numbers, listener)
    bridge_numbers(numbers, bridge, reversed_pairs)
    position_numbers(numbers, position, mismatched)


def listener_numbers(numbers, listener):
    """Each model's listener-minus-speaker change, and gate G6 under both written wordings. listener maps a model
    to its change, interval, source and field."""
    for name, (change, interval, source, field) in listener.items():
        put(numbers, f"listener.{name}", number(change, source, f"{field}.listener_minus_speaker",
                                                show(change, signed=True)), True)
        put(numbers, f"listener.{name}.interval", interval_number(interval, source, f"{field}.interval"))
    if not listener:
        return
    sources = " and ".join(sorted({source for _, _, source, _ in listener.values()}))
    past = sum(abs(change) > LISTENER_SHIFT and clear_of_zero(interval) for change, interval, *_ in listener.values())
    rule = "TICKETS.md G6, more than .02 with the interval clear of zero"
    put(numbers, "listener.rule_shift", number(LISTENER_SHIFT, "TICKETS.md", "G6", kind="constant"))
    put(numbers, "listener.rule_models_needed", number(LISTENER_MODELS_NEEDED, "TICKETS.md", "G6", kind="constant"))
    put(numbers, "listener.models", number(len(listener), sources, "models with a listener arm"))
    put(numbers, "listener.models_past_rule", number(past, sources, rule))
    put(numbers, "listener.g6_rule", number(met(past >= LISTENER_MODELS_NEEDED), sources, rule,
                                            met(past >= LISTENER_MODELS_NEEDED)))
    if all(name in listener for name in LISTENER_ROUND_MODELS):
        rule = "docs/followup-protocol.md, .02 or more with the interval clear of zero on both models"
        past = sum(abs(listener[n][0]) >= LISTENER_SHIFT and clear_of_zero(listener[n][1])
                   for n in LISTENER_ROUND_MODELS)
        put(numbers, "listener.round_models", number(len(LISTENER_ROUND_MODELS), "docs/followup-protocol.md",
                                                     "Shuffled reruns, speaker or listener", kind="constant"))
        put(numbers, "listener.round_models_past_rule", number(past, sources, rule))
        put(numbers, "listener.round_rule", number(met(past == len(LISTENER_ROUND_MODELS)), sources, rule,
                                                   met(past == len(LISTENER_ROUND_MODELS))))


def bridge_numbers(numbers, bridge, reversed_pairs):
    """Each model's shuffled-minus-fixed change with its interval and material flag, and gate G5's committed rule.
    bridge maps (test, model) to its check, source and field, and reversed_pairs maps a source to the orderings it
    reverses between two of the six models besides Claude Haiku 4.5."""
    for (task, name), (check, source, field) in bridge.items():
        base = f"order_change.{task}.{name}"
        if numbers.get(base, {"stub": True})["stub"]:
            put(numbers, base, number(check["shuffled_minus_fixed"], source, f"{field}.shuffled_minus_fixed",
                                      show(check["shuffled_minus_fixed"], signed=True)), True)
        put(numbers, f"{base}.interval", interval_number(check["interval"], source, f"{field}.interval"))
        put(numbers, f"{base}.material", number(yes_no(check["material"]), source, f"{field}.material",
                                                yes_no(check["material"])))
    if not bridge:
        return
    sources = " and ".join(sorted({source for _, source, _ in bridge.values()}))
    rule = "TICKETS.md G5, a change of more than .02 with its interval clear of zero"
    others = {name for _, name in bridge if name != ORDER_BRIDGE_KNOWN}
    material = {name for (_, name), (check, *_) in bridge.items() if check["material"] and name != ORDER_BRIDGE_KNOWN}
    put(numbers, "order.bridge_others", number(len(others), sources, "fixed-order models besides Haiku 4.5"))
    put(numbers, "order.material_models", number(len(material), sources, rule), True)
    put(numbers, "order.material_rows", number(sum(check["material"] for check, *_ in bridge.values()), sources,
                                               "models and tests with a material change"))
    put(numbers, "order.bridge_rows", number(len(bridge), sources, "models and tests in the bridge"))
    reversals = sum(reversed_pairs.values())
    if reversed_pairs:
        put(numbers, "order.reversed_pairs", number(
            reversals, " and ".join(sorted(reversed_pairs)), "count of reversed_pairs.* between two models other "
                                                             "than Claude Haiku 4.5",
            note="Orderings among the six other fixed-order models that the change reverses, by point estimate"))
    put(numbers, "order.g5_rule", number(met(material or reversals), sources, rule, met(material or reversals),
                                         note="Met when another fixed-order model passes or an ordering among them "
                                              "reverses"))


def position_numbers(numbers, position, mismatched):
    """Each model's largest position lean, and how many models lean under the committed rule and under the
    either-direction reading the position table's builder used. position maps a model to its slots, source and
    field, and mismatched maps a source to its saved prompts that failed to match their stored order."""
    toward, either = {}, {}
    for name, (slots, source, field) in position.items():
        toward[name] = any(s["excess"] >= LEAN_EXCESS and s["interval"][0] > 0 for s in slots)
        either[name] = any(abs(s["excess"]) >= LEAN_EXCESS and clear_of_zero(s["interval"]) for s in slots)
        base = f"position.{name}"
        put(numbers, f"{base}.clear_lean", number(yes_no(toward[name]), source, f"{field}, toward a slot",
                                                  yes_no(toward[name])))
        put(numbers, f"{base}.clear_lean_either", number(yes_no(either[name]), source, f"{field}, either direction",
                                                         yes_no(either[name])))
        for suffix, slot in (("largest", max(slots, key=lambda s: abs(s["excess"]))),
                             ("toward", max(slots, key=lambda s: s["excess"]))):
            put(numbers, f"{base}.{suffix}_excess", number(slot["excess"], source, f"{field}, {suffix} excess",
                                                           show(slot["excess"], signed=True)))
            put(numbers, f"{base}.{suffix}_slot", number(slot["slot"], source, f"{field}.slot"))
            put(numbers, f"{base}.{suffix}_interval", interval_number(slot["interval"], source, f"{field}.interval"))
    if mismatched:
        put(numbers, "position.mismatched_records", number(sum(mismatched.values()), " and ".join(sorted(mismatched)),
                                                           "mismatched_records"))
    if not position:
        return
    sources = " and ".join(sorted({source for _, source, _ in position.values()}))
    put(numbers, "position.rule_excess", number(LEAN_EXCESS, "docs/followup-protocol.md", "Position lean for gate G2",
                                                kind="constant"))
    put(numbers, "position.models", number(len(position), sources, "models in the position check"))
    put(numbers, "position.clear_lean_models", number(sum(toward.values()), sources,
                                                      "the committed rule, at least .05 toward a slot"))
    put(numbers, "position.clear_lean_either_models", number(
        sum(either.values()), sources, "at least .05 toward or away from a slot",
        note="A reading set when the position table was built, after the rule was committed"))


def stub_numbers(numbers):
    for key, waits_on, note in STUBS:
        if key not in numbers:
            put(numbers, key, stub(waits_on, note))


# Version 3 statistics on per-row scores ------------------------------------------------------------------------

def read_rows(path):
    """The private per-row file the version 3 scorer writes. A file marked as a stub is refused, so simulated
    scores can never become paper numbers."""
    doc = refuse_stub(read(path), path)
    if not isinstance(doc, dict) or doc.get("schema") != 1 or not isinstance(doc.get("tests"), dict):
        raise ValueError(f"{path.name} must hold schema 1 and its tests")
    return doc


def verdict(estimate, rejected, equivalent, smallest):
    """One of the protocol's four verdict words for a model against a comparator, lower loss being better.

    rejected is the comparison's Holm flag, an adjusted p at or below .05, and equivalent the same flag for its two
    one-sided tests against the smallest gap. A gap that passes Holm reads beats or trails even when it also sits
    within the smallest gap, since a difference the test found outranks closeness. Each test's equivalence tests
    form a Holm family of their own beside its difference tests, so the family sizes in protocol section 9 count
    the difference tests only.
    """
    if rejected:
        if estimate < 0:
            return "beats by a meaningful margin" if smallest and -estimate > smallest else "beats"
        return "trails"
    return "no meaningful difference" if equivalent else "can't tell"


def holds(main, strict):
    """Whether a claim survives the slip rule of protocol section 11, the main score and the strict row agreeing on
    whether a comparison passes Holm and, when it does, on its direction."""
    if main["reject"] != strict["reject"]:
        return False
    return not main["reject"] or (main["estimate"] > 0) == (strict["estimate"] > 0)


def two_way_holds(c, gaps, writers, situations, smallest):
    """Whether the two-way interval for writers crossed with situations agrees with a sarcasm comparison's verdict
    (protocol section 9). A difference needs the 95% two-way interval clear of zero on its side, and no meaningful
    difference needs the 90% two-way interval inside the smallest gap, as the two one-sided tests ask of the
    bootstrap. Can't tell asks nothing of it."""
    if c["reject"]:
        low, high = stats.two_way_interval(gaps, writers, situations)["interval"]
        return high < 0 if c["estimate"] < 0 else low > 0
    if c["equivalent"]:
        low, high = stats.two_way_interval(gaps, writers, situations, .90)["interval"]
        return -smallest < low and high < smallest
    return True


def model_names(scores):
    """The models among a test's score names, leaving out yardsticks and each model's softened or reduced view."""
    return [n for n in scores if not n.startswith("ref:") and not n.endswith(("~softened", "~qa"))]


def comparison_pairs(task, scores, anchor):
    """Each Holm family's (model, comparator) pairs on one test (protocol section 9). Indirect answers and sarcasm
    compare each model with two yardsticks and the anchor, emotion compares raw forecasts with the even split and
    softened ones with the same-subtype mix, and RQ2 compares each model's full view with its question-and-reply
    view on the pairs test, either direction counting."""
    pairs = []
    for model in model_names(scores):
        for comparator in COMPARATORS.get(task, ()):
            name = anchor if comparator == "anchor" else comparator
            if name and name in scores and name != model:
                pairs.append((model, name))
    pairs += [(n, SOFTENED_COMPARATOR) for n in scores if n.endswith("~softened") and SOFTENED_COMPARATOR in scores]
    families = {TESTS[task]: pairs}
    if task == "pairs":
        families["RQ2"] = [(m, f"{m}~qa") for m in model_names(scores) if f"{m}~qa" in scores]
    return {family: members for family, members in families.items() if members}


def compared_families(task, rows, scores, anchor, smallest, draws):
    """One score set's comparisons, each with its Holm flag and, given a smallest gap, its equivalence flag, from
    one resample of whole units within strata. The strict row runs through here too, on the same units and seed,
    so its draws pair with the main score's. Returns the resample and {family: {comparison: result}}."""
    boot = stats.resample(rows, scores, draws)
    families = {}
    for family, pairs in comparison_pairs(task, scores, anchor).items():
        compared = {f"{a} vs {b}": stats.compare(boot, a, b) for a, b in pairs}
        tested = stats.holm(family, {k: c["p"] for k, c in compared.items()})["tests"]
        same = {}
        if smallest:
            same = stats.holm(f"{family}, equivalence", {
                k: stats.equivalence(stats.difference(boot, c["a"], c["b"])[1], smallest)["p"]
                for k, c in compared.items()})["tests"]
        for k, c in compared.items():
            c.update(family=family, adjusted=tested[k]["adjusted"], reject=tested[k]["reject"],
                     equivalent=same.get(k, {}).get("reject", False))
        families[family] = compared
    return boot, families


def loss_test(task, test, anchor=None, smallest=None, draws=stats.DRAWS):
    """Every model's loss, its Holm families against the test's comparators, and rank sets, on one shared
    resample of whole units within strata (protocol section 9). A verdict stands only when the strict row agrees
    (section 11) and, on sarcasm, when the two-way interval agrees too. Otherwise it reads can't tell, and
    `failed` names the check it missed."""
    rows = [Row(r["key"], r["unit"], r["group"]) for r in test["rows"]]
    scores, strict = test["scores"], test.get("strict")
    if not isinstance(strict, dict) or set(strict) != set(scores):
        raise ValueError(f"{task} needs strict scores for every name it scores")
    if task == "csc" and any("situation" not in r for r in test["rows"]):
        raise ValueError("Every sarcasm row needs its situation for the two-way interval")
    boot, families = compared_families(task, rows, scores, anchor, smallest, draws)
    _, strict_families = compared_families(task, rows, strict, anchor, smallest, draws)
    writers = {r["key"]: r["unit"] for r in test["rows"]}
    situations = {r["key"]: r.get("situation") for r in test["rows"]}
    compared = {}
    for family, members in families.items():
        for key, c in members.items():
            failed = [] if holds(c, strict_families[family][key]) else ["strict row"]
            if task == "csc":
                gaps = {k: scores[c["a"]][k] - scores[c["b"]][k] for k in writers}
                c["two_way"] = stats.two_way_interval(gaps, writers, situations)["interval"]
                if not two_way_holds(c, gaps, writers, situations, smallest):
                    failed.append("two-way interval")
            word = verdict(c["estimate"], c["reject"], c["equivalent"], smallest)
            c.update(failed=failed, verdict="can't tell" if failed else word)
            compared[key] = c
    models = model_names(scores)
    ranks = None
    if task != "cei" and len(models) > 1:
        ranks = stats.rank_sets(dict(estimate={m: boot["estimate"][m] for m in models},
                                     draws={m: boot["draws"][m] for m in models}))["ranks"]
    return dict(task=task, estimate=boot["estimate"], compared=compared, ranks=ranks, models=models)


def flip_scores(pairs, values):
    """Per-pair scores whose mean over all pairs is F minus S, followed flips scaled up by all pairs over flips
    and broken stable pairs scaled down by all pairs over stable pairs. Resampling pairs within the flip and
    stable strata then gives each model's d on every draw. pairs and values are the per-row file's, or its strict
    values."""
    rows = [Row(p["key"], p["key"], p["group"]) for p in pairs]
    counts = {g: sum(p.group == g for p in rows) for g in ("flip", "stable")}
    if not all(counts.values()) or len(rows) != sum(counts.values()):
        raise ValueError("Expected flip and stable pairs only, at least one of each")
    total = len(rows)
    scores = {}
    for name, by_pair in values.items():
        if set(by_pair) != {p.key for p in rows} or any(v not in (0, 1) for v in by_pair.values()):
            raise ValueError(f"{name} needs a 0 or 1 for every pair")
        scores[name] = {p.key: by_pair[p.key] * total / counts["flip"] if p.group == "flip"
                        else -by_pair[p.key] * total / counts["stable"] for p in rows}
    return rows, scores, counts


def mean_draws(boot, names):
    return [fmean(column) for column in zip(*(boot["draws"][n] for n in names))]


def pick_story(lead_passes, upper, passes, s2_equivalent, margin, settings_split=False):
    """Gate G18's story in protocol section 15's order. A and B need L to pass first, since no leg is tested when it
    fails. B needs S2's two one-sided tests to place the frontier's gap to Claude Opus 4.5 inside the margin, so a
    failed S2 alone never picks it. C needs L to fail with the upper end of its 90% interval below the margin. When
    gate G8 splits the settings, S2 and S3 are only described, so neither A nor B can be picked. passes maps S1 to S5
    to whether that leg read beats in the frontier's or the group's favour, and upper is L's 90% upper end."""
    if lead_passes and not settings_split:
        if passes["S1"] and passes["S2"] and passes["S3"]:
            return "A"
        if passes["S1"] and not passes["S2"] and s2_equivalent:
            return "B"
    if not lead_passes and upper < margin:
        return "C"
    return "D"


def tested(name, gaps):
    """Each gap's estimate, interval and Holm flag in one family. gaps maps a test to its estimate and draws."""
    family = stats.holm(name, {k: stats.p_value(draws) for k, (_, draws) in gaps.items()})["tests"]
    return {k: dict(estimate=estimate, interval=stats.interval(draws), adjusted=family[k]["adjusted"],
                    reject=family[k]["reject"]) for k, (estimate, draws) in gaps.items()}


def flip_family(pairs, scores, groups, margin, draws):
    """d per model, L with its interval, the per-model Holm family, rank sets on d and gate G18's legs from one
    score set. Rank sets read the highest d as rank 1. The five legs are one Holm family, and S2's two one-sided
    tests against the flip margin form an equivalence family of their own, as every test's do (see verdict)."""
    boot = stats.resample(pairs, scores, draws)
    models = [n for n in scores if not n.startswith("ref:")]
    estimate, counter = boot["estimate"], boot["draws"][COUNTER]
    per_model = {}
    for m in models:
        per_model[f"{m} vs no change"] = (estimate[m], boot["draws"][m])
        per_model[f"{m} vs counter"] = (estimate[m] - estimate[COUNTER],
                                        [x - c for x, c in zip(boot["draws"][m], counter)])
    lead_draws = [m - c for m, c in zip(mean_draws(boot, models), counter)]
    result = dict(d={m: estimate[m] for m in models}, d_interval={m: stats.interval(boot["draws"][m]) for m in models},
                  counter=estimate[COUNTER], lead=fmean(estimate[m] for m in models) - estimate[COUNTER],
                  lead_interval=stats.interval(lead_draws), lead_upper_90=stats.interval(lead_draws, .90)[1],
                  family=tested("RQ1, per model", per_model), ranks=None, legs=None)
    if len(models) > 1:
        result["ranks"] = stats.rank_sets(dict(estimate={m: -estimate[m] for m in models},
                                               draws={m: [-x for x in boot["draws"][m]] for m in models}))["ranks"]
    if groups:
        sides = {"counter": (estimate[COUNTER], counter),
                 "opus45": (estimate[groups["opus45"]], boot["draws"][groups["opus45"]])}
        for group in ("frontier", "older", "anchors"):
            sides[group] = (fmean(estimate[m] for m in groups[group]), mean_draws(boot, groups[group]))
        gaps = {leg: (sides[a][0] - sides[b][0], [x - y for x, y in zip(sides[a][1], sides[b][1])])
                for leg, (a, b) in LEGS.items()}
        result["legs"] = tested("RQ1, the stories", gaps)
        same = stats.holm("RQ1, the stories, equivalence", {"S2": stats.equivalence(gaps["S2"][1], margin)["p"]})
        result["legs"]["S2"]["equivalent"] = same["tests"]["S2"]["reject"]
    return result


def flip_test(test, groups=None, margin=.10, draws=stats.DRAWS, settings_split=False):
    """Flip discrimination d per model, the lead number L, the per-model Holm family, rank sets on d and gate
    G18's story (protocol sections 7, 9 and 15). L is the equal-weight mean of every model's d minus the counter's.

    The strict row, with every slip counted as unusable, runs the same way, and a claim stands only when the two
    agree (section 11). L passes when both intervals clear zero, and a per-model test or a leg passes only when the
    strict row passes it too in the same direction. No leg passes when L fails. Story B needs S2's two one-sided
    tests to place the frontier within the margin of Claude Opus 4.5 on both rows. settings_split says gate G8 fired.
    """
    if "strict" not in test:
        raise ValueError("The flip test needs strict values for every name it scores")
    pairs, scores, counts = flip_scores(test["pairs"], test["values"])
    _, strict_scores, _ = flip_scores(test["pairs"], test["strict"])
    if set(strict_scores) != set(scores):
        raise ValueError("The flip test needs strict values for every name it scores")
    if COUNTER not in scores:
        raise ValueError(f"The flip test needs {COUNTER}")
    if not (groups and all(groups.get(g) for g in ("frontier", "older", "anchors", "opus45"))):
        groups = None
    main = flip_family(pairs, scores, groups, margin, draws)
    strict = flip_family(pairs, strict_scores, groups, margin, draws)
    for key, t in main["family"].items():
        t["failed"] = [] if holds(t, strict["family"][key]) else ["strict row"]
    lead_passes = main["lead_interval"][0] > 0 and strict["lead_interval"][0] > 0
    result = dict(counts=counts, lead_passes=lead_passes, story=None,
                  **{k: main[k] for k in ("d", "d_interval", "counter", "lead", "lead_interval", "family", "ranks",
                                          "legs")})
    if main["legs"]:
        for leg, t in main["legs"].items():
            t["failed"] = [] if holds(t, strict["legs"][leg]) else ["strict row"]
            if not lead_passes:
                t["failed"].append("L failed, so no leg is tested")
            t["passes"] = t["reject"] and t["estimate"] > 0 and not t["failed"]
        s2 = main["legs"]["S2"]
        s2["equivalent"] = s2["equivalent"] and strict["legs"]["S2"]["equivalent"]
        upper = max(main["lead_upper_90"], strict["lead_upper_90"])
        result["story"] = pick_story(lead_passes, upper, {leg: t["passes"] for leg, t in main["legs"].items()},
                                     s2["equivalent"], margin, settings_split)
    return result


def flip_verdict(t):
    """A per-model flip test's reading, higher d being better, can't tell when Holm or the strict row says so."""
    if not t["reject"] or t["failed"]:
        return "can't tell"
    return "higher" if t["estimate"] > 0 else "lower"


def key_name(name):
    """A per-row name as it appears in a number key, with the yardstick prefix written ref. rather than ref: and a
    view suffix such as ~qa written .qa, so every key can sit in a paper placeholder."""
    return name.replace("ref:", "ref.", 1).replace("~", ".")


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
            note = f"Downgraded to can't tell by the {' and '.join(c['failed'])}" if c["failed"] else ""
            put(numbers, base, number(c["estimate"], source, "paired bootstrap", show(c["estimate"], signed=True)))
            put(numbers, f"{base}.interval", interval_number(c["interval"], source, "paired bootstrap"))
            put(numbers, f"{base}.verdict", number(c["verdict"], source, f"Holm family {c['family']}", c["verdict"],
                                                   note=note))
            if "two_way" in c:
                put(numbers, f"{base}.two_way", interval_number(c["two_way"], source,
                                                                "two-way interval, writers crossed with situations"))
        for model, (low, high) in (result["ranks"] or {}).items():
            put(numbers, f"v3.{task}.{key_name(model)}.rank_set", number([low, high], source, "stats.rank_sets",
                                                                         rank_text(low, high)))
        put(numbers, f"v3.{task}.eligible", number(len(result["models"]), source, "models scored"), True)
        if task != "cei":
            primary = "ref:" + PRIMARY[task]
            beats = sum(c["b"] == primary and c["verdict"].startswith("beats") for c in result["compared"].values())
            put(numbers, f"v3.{task}.beats_primary", number(beats, source, "Holm verdicts that passed every check"),
                True)
    if "flips" in doc["tests"]:
        flips = flip_test(doc["tests"]["flips"], doc.get("groups"), QUOTED_VALUES["protocol.flip_margin"],
                          draws)
        results["flips"] = flips
        for model, value in flips["d"].items():
            base = f"v3.flips.{key_name(model)}"
            put(numbers, f"{base}.d", number(value, source, "flip discrimination", show(value, signed=True)))
            put(numbers, f"{base}.d_interval", interval_number(flips["d_interval"][model], source,
                                                               "flip discrimination"))
            if flips["ranks"]:
                low, high = flips["ranks"][model]
                put(numbers, f"{base}.rank_set", number([low, high], source, "stats.rank_sets on d, highest first",
                                                        rank_text(low, high)))
        put(numbers, "lead.L", number(flips["lead"], source, "L", show(flips["lead"], signed=True)), True)
        put(numbers, "lead.L_interval", interval_number(flips["lead_interval"], source, "L"), True)
        put(numbers, "lead.n_flips", number(flips["counts"]["flip"], source, "flip pairs"), True)
        put(numbers, "lead.n_stable", number(flips["counts"]["stable"], source, "stable pairs"), True)
        for leg, value in (flips["legs"] or {}).items():
            put(numbers, f"lead.{leg}", number(value["estimate"], source, f"G18 leg {leg}",
                                               show(value["estimate"], signed=True)), True)
        if flips["legs"]:
            equivalent = yes_no(flips["legs"]["S2"]["equivalent"])
            put(numbers, "lead.S2_equivalent", number(equivalent, source, "two one-sided tests of S2 against the flip "
                                                                          "margin", equivalent), True)
        if flips["story"]:
            put(numbers, "lead.story", number(flips["story"], source, "G18", flips["story"]), True)
    return results


def rank_text(low, high):
    return f"{low} to {high}" if low != high else str(low)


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


def model_row(e, numbers):
    """One saved run's row in a results table. Rank sets stay PENDING here and appear in the version 3 table."""
    base = f"{e['task']}.{e['order']}.{e['slug']}"
    full = e["model"]["views"]["full"]
    saved = [f"{ref}, {numbers[f'{base}.vs.{ref}']['display']} {numbers[f'{base}.vs.{ref}.interval']['display']}"
             for ref, c in e["comparison"].items() if isinstance(c, dict) and f"{base}.vs.{ref}" in numbers]
    row = [e["label"], "Model", e["order"], e["planned"]["cls"] if e["planned"] else "", e["source"], full["n"],
           full["invalid"], show(full["loss"]), cell(numbers, f"{base}.minus_primary"), "; ".join(saved),
           PENDING]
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
    picked = without_repeats([e for e in found if e["task"] == task and e["order"] == order and e["kind"] == "main"])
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
               f"{PRIMARY[task]}, and the minus column is a point difference from it on the same rows. A saved "
               "comparison is the run file's own paired bootstrap. A row rescored from answers an earlier file saved "
               "appears once, under that file. Rank sets need per-row scores and stay PENDING until the version 3 "
               "analysis runs, which lists them in its own table. PENDING rows are planned models with no saved row "
               "in this order and carry no value.")
    title = f"{ident}. {TESTS[task]}, {order} answer orders"
    return table(ident, title, caption, columns, rows)


def without_repeats(picked):
    """Drop a row that repeats an earlier file's score for the same model, as when a later run rescores answers
    an earlier run already saved. A genuine rerun scores differently and keeps its own row."""
    seen, kept = set(), []
    for e in picked:
        key = (e["slug"], e["task"], e["order"], e["model"]["views"]["full"]["loss"], e["model"]["views"]["full"]["n"])
        if key not in seen:
            seen.add(key)
            kept.append(e)
    return kept


def models_table(planned, found):
    """Table T2, the planned lineup with what each model has saved so far."""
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


def order_status(numbers, key):
    """The order bridge's word for one model and test, or the ticket that gives one."""
    flag = cell(numbers, f"{key}.material")
    return {"yes": "material", "no": "not material"}.get(flag, "T-021")


def position_rows(model, numbers):
    """A model's largest lean toward one listed slot, the only kind the committed rule counts, and its largest lean
    away from one when that is the larger, which counts only under the either-direction reading."""
    base = f"position.{model['slug']}"
    rows = [[f"Position lean toward slot {cell(numbers, base + '.toward_slot')}", model["label"], "", "",
             cell(numbers, f"{base}.toward_excess"), cell(numbers, f"{base}.toward_interval"),
             "clear lean" if cell(numbers, f"{base}.clear_lean") == "yes" else "no clear lean"]]
    if numbers[f"{base}.largest_excess"]["value"] < 0:
        either = cell(numbers, f"{base}.clear_lean_either") == "yes" and cell(numbers, f"{base}.clear_lean") == "no"
        rows.append([f"Position lean away from slot {cell(numbers, base + '.largest_slot')}", model["label"], "", "",
                     cell(numbers, f"{base}.largest_excess"), cell(numbers, f"{base}.largest_interval"),
                     "past the bar away from the slot, outside the committed rule" if either else "no clear lean"])
    return rows


def robustness_table(found, planned, numbers):
    """Table T5, every paired check of order, wording, settings, thinking, noise and drift, PENDING where unrun."""
    rows = []
    for task in TESTS:
        fixed, shuffled = first_main(found, task, "fixed"), first_main(found, task, "shuffled")
        for model in planned:
            key = f"order_change.{task}.{model['slug']}"
            if key in numbers:
                a, b = fixed.get(model["slug"]), shuffled.get(model["slug"])
                rows.append([f"Answer order, {TESTS[task].lower()}", model["label"],
                             show(a["model"]["views"]["full"]["loss"]) if a else "",
                             show(b["model"]["views"]["full"]["loss"]) if b else PENDING, cell(numbers, key),
                             cell(numbers, f"{key}.interval", PENDING), order_status(numbers, key)])
    rows.append(["Reversed answer list on 10 pilot items", "Pilot four, pooled", "", "",
                 cell(numbers, "audit.reverse.pooled"),
                 f"[{cell(numbers, 'audit.reverse.low')}, {cell(numbers, 'audit.reverse.high')}]", "M05"])
    labels = {m["slug"]: m["label"] for m in planned}
    listener = tuple(m["slug"] for m in planned if f"listener.{m['slug']}" in numbers)
    for key, label, models in (("listener", "Listener wording on emotion", listener),
                               ("settings_bridge", "Settings bridge", ("claude-opus-4.5", "gpt-5.4")),
                               ("thinking", "Thinking effort on flipped meaning",
                                ("gpt-6-luna", "claude-haiku-5.5", "gemini-4-hydrogen")),
                               ("drift", "Drift across the main run", ("claude-haiku-4.5", "gpt-4.1-mini"))):
        for name in models:
            entry = numbers[f"{key}.{name}"]
            rows.append([label, labels.get(name, name), "", "", cell(numbers, f"{key}.{name}"),
                         cell(numbers, f"{key}.{name}.interval", PENDING), entry.get("waits_on") or entry["source"]])
    for model in planned:
        if f"position.{model['slug']}.clear_lean" in numbers:
            rows += position_rows(model, numbers)
    for task in TESTS:
        rows.append([f"Repeat noise, {TESTS[task].lower()}", "Five models of T-022", "", "",
                     cell(numbers, f"repeat_noise.{task}"), PENDING, "T-022"])
    caption = ("Robustness and measurement checks, each a paired change on the same items. Answer-order rows are "
               "shuffled minus fixed loss, with the order bridge's interval, and read material when the change passes "
               f"{cell(numbers, 'protocol.material_order')} with its interval clear of zero (gate G5). Position rows "
               "give a model's largest excess probability toward one listed slot over the readers' share there, on "
               "the 400 shuffled Circa items, and its largest excess away from a slot when that is larger. The rule "
               f"committed for gate G2 counts a clear lean when a slot's excess is at least {show(LEAN_EXCESS, 2)} "
               "toward it with the interval clear of zero. A lean away from a slot counts only under the "
               "either-direction reading set when this table was first built, a departure. PENDING rows wait on the "
               "ticket named.")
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


def frontier_table(family):
    """Table T7, the frontier check's comparisons restated in one Holm family."""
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
    """Table T3v3, every version 3 comparison with its checks. Before the per-row file exists it holds one PENDING
    row per test, so a rebuild without that file overwrites any earlier real table instead of leaving it on disk."""
    columns = ["Family", "Comparison", "Estimate", "95% interval", "Two-way 95% interval", "Verdict",
               "Checks failed", "Rank set"]
    rows = []
    for task, result in (results or {}).items():
        ranks = result["ranks"] or {}
        if task == "flips":
            for key, t in result["family"].items():
                model = key.rsplit(" vs ", 1)[0]
                rows.append(["RQ1, per model", key, show(t["estimate"], signed=True), show_interval(t["interval"]), "",
                             flip_verdict(t), ", ".join(t["failed"]),
                             rank_text(*ranks[model]) if model in ranks else ""])
            continue
        for c in result["compared"].values():
            rows.append([c["family"], f"{c['a']} vs {c['b']}", show(c["estimate"], signed=True),
                         show_interval(c["interval"]), show_interval(c["two_way"]) if "two_way" in c else "",
                         c["verdict"], ", ".join(c["failed"]),
                         rank_text(*ranks[c["a"]]) if c["a"] in ranks else ""])
    if not results:
        rows = [[name, PENDING, PENDING, PENDING, PENDING, PENDING, PENDING, PENDING]
                for name in (*(TESTS[t] for t in COMPARATORS), "RQ1, per model", "RQ2")]
    caption = ("Version 3 comparisons from the per-row file, each family Holm-corrected on its own and rank sets "
               "simultaneous by the step-down max-t method, rank 1 being the lowest loss or the highest flip "
               "discrimination d. A verdict stands only when the strict row, which charges every arithmetic slip as "
               "unusable, agrees on whether it passes Holm and in which direction, and on sarcasm only when the "
               "two-way interval for writers crossed with situations agrees too. Otherwise it reads can't tell and "
               "names the check it failed. PENDING rows wait on the per-row scores of T-033 and T-045.")
    return table("T3v3", "T3. Version 3 comparisons", caption, columns, rows)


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
        letter = "abcdefgh"[j]
        body += [f'<path d="M{x(ref["x"]):.1f} {y(ref["y"]) - 6:.1f} l6 10 h-12 z" fill="{COLORS["reference"]}"/>',
                 svg_text(x(ref["x"]) + 8, y(ref["y"]) - 6, letter, 10, fill=COLORS["reference"]),
                 svg_text(key_x, key_y + 14 * (len(points) + 2 + j), f"{letter}  {ref['label']}, a yardstick", 10,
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
    """Figures F1 to F10 from the planned list in the paper outline, a STUB placeholder where data don't exist."""
    refs = references_by_task(references)
    made = []
    example = [dict(question="Coming to dinner?", reply="I have to work late", reading="no"),
               dict(question="Busy tonight?", reply="I have to work late", reading="yes")]
    f1 = dict(title="F1. The design", example=example, fictional=True,
              caption=("A flip keeps the reply and setting and changes only the question. Two votes per row pick "
                       "the pair and three other votes score it. Absence from Circa, CEI and CSC is checked in T-055."))
    made.append(figure("F1", f1["title"], f1["caption"], False, f1, design_svg(f1)))

    points, rows = [], []
    for e in without_repeats([e for e in found if e["task"] == "contrast" and e["kind"] == "main"
                              and e["model"].get("by_screen")]):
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
    for e in without_repeats([e for e in found if e["task"] == "pairs" and e["kind"] == "main"]):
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
    for e in without_repeats([e for e in found if e["task"] == "cei" and e["kind"] == "main"]):
        series = [dict(value=e["model"]["views"]["full"]["loss"], interval=None, order=e["order"], what="raw")]
        soft = numbers.get(f"cei.{e['order']}.softened.{e['slug']}")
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
    for e in without_repeats([e for e in found if e["task"] == "cei" and e["kind"] == "main"
                              and "confidence" in e["model"]]):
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
    """Every input the build reads, refusing any run or diagnostics file marked as a STUB."""
    runs = [refuse_stub(read(p), p) for p in sorted((results / "runs").glob("*.json"))]
    diagnostics = [refuse_stub(read(p), p) for p in sorted((results / "diagnostics").glob("*.json"))]
    planned, lineup_source = load_lineup(protocol)
    inputs = [results / "pilot.json", results / "references.json", results / "status.json",
              *sorted((results / "runs").glob("*.json")), *sorted((results / "diagnostics").glob("*.json"))]
    inputs += [protocol] if protocol.exists() else []
    return dict(pilot=read(results / "pilot.json"), references=read(results / "references.json"),
                status=read(results / "status.json"), runs=runs, diagnostics=diagnostics, planned=planned,
                lineup_source=lineup_source, inputs={p.name: digest(p) for p in inputs})


def build(data, rows_doc=None, rows_source=None, draws=stats.DRAWS):
    """Every number, table and figure from loaded inputs. rows_doc is an already-read per-row file."""
    found = entries(data["pilot"], data["runs"], data["planned"])
    numbers = {}
    design_numbers(numbers, data["status"])
    example_numbers(numbers)
    data_numbers(numbers, data["pilot"], data["references"])
    reference_numbers(numbers, data["references"])
    quoted_numbers(numbers)
    entry_numbers(numbers, found, data["references"])
    shuffled_stubs(numbers, data["planned"])
    order_numbers(numbers, found, data["planned"])
    pilot_numbers(numbers, data["pilot"], found)
    family = frontier_numbers(numbers, found)
    counter_family_numbers(numbers, found)
    softened_numbers(numbers, data["runs"], data["planned"])
    spend_numbers(numbers, data["pilot"], data["runs"], data.get("diagnostics", []))
    planning_numbers(numbers, found, data["references"], draws)
    range_numbers(numbers, found, data["references"])
    stub_numbers(numbers)
    diagnostic_numbers(numbers, data.get("diagnostics", []), data["planned"])
    results = v3_numbers(numbers, rows_doc, rows_source, draws) if rows_doc else None
    tables = [datasets_table(numbers), models_table(data["planned"], found)]
    for i, task in enumerate(TESTS):
        tables.append(results_table(task, "shuffled", found, data["planned"], data["references"], numbers,
                                    f"T3{'abcd'[i]}"))
        tables.append(results_table(task, "fixed", found, data["planned"], data["references"], numbers,
                                    f"A{i + 1}"))
    tables += [exposure_table(numbers), robustness_table(found, data["planned"], numbers),
               pilot_table(found, numbers), letters_table(found, numbers), frontier_table(family), v3_table(results),
               pending_table(numbers)]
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
    """Build from the committed results, write unless asked for a dry run, and print the summary."""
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
