# Project decisions and open questions

> **Pilot update.** This page records earlier planning or source-specific checks. See the [completed results](results.md), [three-source protocol](pilot-protocol.md) and [run history](run-history.md) for current evidence.

Use this record when moving between conversations. It captures the project brief and rationale. The [handoff](../HANDOFF.md) gives the next executable steps.

## Brief

The project began with a question about reading the room, including indirect pressure, passive aggression and status in student organizations. Its scope expanded to ordinary texting across relationships. University and workplace politics remain useful examples, alongside friends, partners, family, housemates and people who barely know each other. The original discussion thread is unavailable. No examples here are attributed to that thread.

The motivating exchanges are mundane. Someone replies “oh i can do it i guess” or “oh whatever yeah.” A literal interpretation might miss reluctance. A suspicious interpretation could invent a grievance. An equally serious error is to hear reluctance and pressure the person anyway. The [example contrasts](situations.md) are hypotheses. There is no uniquely correct hidden emotion embedded in a string.

## Decisions and reasons

| Decision | Reason | Revisit when |
| --- | --- | --- |
| Prefer a small, robust benchmark that a beginner can understand and reproduce. | The reader should be able to verify one score by hand, run a baseline and inspect a failure. An elaborate environment makes early errors harder to locate. | A well-defined research question actually needs multi-turn actions or hidden state. |
| Begin with existing public human data. Defer recruitment. | Model-authored dialogue can lack casual rhythm and create circular grading. | An existing source supplies missing labels or a new study is separately approved. |
| Scope the first language to written English. | Text does not provide pitch, loudness or spoken timing. Punctuation and prior messages are evidence only when visible. | A new sample, language or medium has its own validation and comparable controls. |
| Organize cases around social actions. Keep relationship, authority direction, familiarity and burden as separate attributes. | A coworker can also be a friend. An unknown relationship cannot be filled in from a stereotype. | A larger design can vary one attribute while preserving the exact text and other facts. |
| Keep agreement, willingness and irritation distinct. | Saying yes can coexist with low enthusiasm and no irritation. Uncertainty about time is another possibility. | Readers systematically cannot distinguish the questions even after practice. |
| Measure how readers interpret the message, then separately evaluate the reply. | A writer, the recipient and outside observers may reasonably disagree. Good interpretation may still lead to a pushy reply. | A task explicitly targets the writer's own report or a measured interaction outcome. |
| Use fixed prompts, independent examples, private keys and repeatable scoring. | The useful analogy to a software benchmark is the repeatable run and auditable verifier. Social judgments have uncertainty that a unit test cannot resolve. | A live partner adds a measurable outcome that a fixed exchange misses. |
| Start with public evidence about shortcuts and disagreement. | Related work already varies histories, evaluates emotional situations and models distributions. The precise combination remains a hypothesis. | A closer publication changes the contribution. Update the [evidence review](related-work.md). |
| Maintain a private repository. | The owner requested private development. Raw third-party material and credentials stay out of history. | A release, license and permission review is explicitly requested. |

## What is operational today?

- Public analysis on two downloaded corpora, literal cue counts, label reconstruction, overlap analysis, simple held-out text baselines, a 100-answer development subset and a writer–observer comparison. See [the recorded outputs](reproduction.md).
- A scripted example, interactive quiz, tested scoring functions, optional Inspect adapters and separate proposed tools for assignment and reply review. The optional dependency was unavailable in the authoring environment.
- Four research reviews, a linked source catalogue, data and reporting notes and a draft plan for a future controlled study. The repo contains project-specific workflows informed by published guidance. It does not install external agents.

## What still needs a decision?

1. Which exact model IDs, provider endpoints and budget are available? The answer affects only future model calls. No secret values belong in a chat or commit. A local model is an option.
2. What individual-vote loss difference would change an actual decision? Use that to plan a larger blinded comparison after measuring variation among question groups. Ten groups can expose broken inputs, but give weak ranking evidence.
3. Which reader population and usage context would a future willingness study target? Keep this separate from existing public labels. Do not start participant collection in this phase.
4. What paper is justified by the evidence? A reproducibility and shortcut audit can proceed on public data. A claim about recognizing reluctant agreement needs direct, independent labels. Neither draft is ready for submission.

## Collaboration preferences

Use plain language, simple tables, direct citations and concrete examples. Keep claims proportionate to the evidence. Explain what is measured, why a test exists and what could fool it. For larger tasks, independent reviewers can cover code, source validation, sampling, scoring and prior art in parallel. Reconcile their findings against actual releases and rerun the checks. Save the decisions and evidence rather than private conversations.
