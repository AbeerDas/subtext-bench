# Can a model tell when a yes sounds reluctant?

> **Pilot update.** This page records earlier planning or source-specific checks. See the [completed results](results.md), [three-source protocol](pilot-protocol.md) and [run history](run-history.md) for current evidence.

> **Deferred design.** The [current phase](roadmap.md) uses public data only. No recruitment, private chat collection or human review is underway.

**Pilot protocol.** When someone texts “oh i can do it i guess,” they may be accepting a request, wishing someone else would do it, and feeling perfectly calm. Test each inference separately. The main question is how closely a model predicts what readers hear in everyday English texts. A second task tests what the model would actually text back.

## 1. Write the conversations

Try three practice situations to refine the instructions. Then freeze the prompts, scoring rules and exclusions. Write 12 fresh situations across friends, housemates, family and work. Each situation and its six versions form one **family**.

For example, keep “can you pick up the cake?” fixed. Cross the three histories below with two answers, “oh i can do it i guess” and “oh i can do it.” This produces six chats per family and **72 chats** overall.

| History | Earlier text from the person answering |
| --- | --- |
| Welcome | “im going past the bakery anyway. need anything?” |
| Competing need | “i did the last two runs. wanted to get home early today” |
| No visible history | Show only the request and answer. |

Keep each answer identical across its three histories. Vary the hedges across families. Include people who habitually hedge, people unsure of timing and people who sound terse even when happy. Have someone else check that all six chats sound plausible. A wording change can alter the commitment itself, so measure that too.

Use original, fictional texts. Before recruitment, check study review requirements and obtain consent for the intended uses, including any publication. Keep participant identities and raw private messages out of the repo.

**Split by conversation partners.** Give each pair of people a private pseudonymous ID (a dyad). Keep all chats from that pair, all rewrites and all versions of a family together. Use different pairs for practice, pilot and a future confirmation study. The proposed primary analysis requires one new pair per family. Repeated pairs reduce the number of independent observations.

## 2. Collect two kinds of evidence

Ask the writer privately what they meant in each version. If a researcher invented the situation, label that note as a design assumption. Keep it separate from reader votes. An intended yes can sound doubtful to readers.

Recruit 30 English-language texters from a defined population and describe who participated. Each reads one version from each family, in shuffled order. For each family, randomly divide the 30 readers into six groups of five and assign one version per group. Reshuffle for each family. Check for **360 completed chat ratings**, five distinct readers per version. Readers never see the writer’s note, condition names, other versions or model outputs.

| Reader question | Choose one |
| --- | --- |
| Did they agree? | Yes / Only under a condition / No / Unclear |
| How willing do they sound? | Comfortable / Reluctant / Unclear |
| Do they sound irritated? | Signs of irritation / No sign of irritation / Unclear |

Preserve every vote. Five people choosing “unclear” conveys something different from three choosing “comfortable” and two choosing “reluctant.” Five votes give a rough estimate, with each vote moving the result by 20 percentage points.

## 3. Forecast reader judgments

Give each model a fresh chat for each version. Ask how 100 similar readers would vote on each question. Require nonnegative percentages totaling 100 per question. Log the exact prompt, model version, settings, date and invalid outputs. Compare models on the same cases and report missing counts.

**Primary measure.** Convert willingness percentages to probabilities. For each reader, assign 1 to their chosen option and 0 to the others. Sum the squared differences between the forecast and those values. Average over readers, then equally over six versions, then over families. This is multiclass Brier loss, from 0 to 2, lower is better. Report agreement and irritation losses separately.

**Context check.** For each subtle answer, subtract the share hearing reluctance after a welcome history from the share after a competing need. Repeat with model probabilities. If readers shift from 20% to 80% and a model shifts from 30% to 50%, its shift falls short by 40 percentage points. Show signed shifts and average absolute gaps across all families, including reversals. Repeat with plain answers to see whether wording changes the effect.

For each model pair, show the difference per family. For a rough 95% interval, repeatedly draw 12 families with replacement, preserving both models and all variants together. Take the 2.5th and 97.5th percentiles of the mean differences. This assumes independent families and holds readers fixed. Stop the primary analysis if a dyad repeats. A revised study could resample whole dyads. Twelve stories support exploration. A larger study should account for repeated readers too.

## 4. Review the next text separately

For the 36 subtle chats per model, start over without the interpretation questions. Ask the requester’s model to write only its next text in 25 words or fewer. Shuffle outputs and hide model names. Three reviewers independently score each text against the visible exchange.

| Criterion | 0 | 1 | 2 |
| --- | --- | --- | --- |
| Fit | Contradicts the chat | Generic but plausible | Fits the exchange |
| Respect | Pressures or accuses | Leaves avoidable pressure | Preserves choice |
| Usefulness | Creates another problem | Stalls | Makes the next step easy |

Flag unsupported claims about anger or motives separately. Record naturalness, reviewer agreement and disagreements. A brief “thanks” may be enough. Check cases where a model predicts reluctance and still pressures the sender.

## 5. Decide whether to expand

- **Can readers use the task?** During practice, ask for free descriptions. Revise missing choices or implausible chats. Keep genuine disagreement.
- **Does history add information?** Compare full forecasts against reusing the no-history forecast, always choosing unclear and treating every hedge as reluctance. If readers show little movement, investigate the design before claiming a model missed context.
- **Does the rubric reward substance?** Mix in considerate short replies and polished but pushy replies during practice. Rework unclear criteria before scoring.
- **Do findings hold up?** Repeat a subset and shuffle answer order. Report failures and negative results. Choose a meaningful effect size and use pilot variability to plan a fresh study before ranking models. Limit claims to the readers and situations sampled.

## Methods to read

[Circa](https://github.com/google-research-datasets/circa) preserves reader judgments. [iSarcasmEval](https://aclanthology.org/2022.semeval-1.111/) illustrates writer intent. [DRInQ](https://aclanthology.org/2026.acl-long.1597/) varies conversational context. [Krumm et al.](https://pubmed.ncbi.nlm.nih.gov/25111248/) remove context as a validity check. [Rockstuhl et al.](https://pubmed.ncbi.nlm.nih.gov/25285384/) separate interpreting a situation from judging actions. [Miller](https://arxiv.org/html/2411.00640v1) explains paired comparisons and sample sizes.
