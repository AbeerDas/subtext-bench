# Writing a benchmark report

**Start with the comparison the evidence can answer.** A working title for this pilot is *Does seeing the question improve forecasts of how readers interpret an indirect reply?* Put the most consequential limitation beside the main result. Keep the same claim and denominator in the abstract, figure caption, README and conclusion.

## Paper structure

| Section | What the reader needs |
| --- | --- |
| Abstract | Identify the work as an exploratory secondary analysis. Name the judgment, language, comparison, number of pairs and model versions tested. Give the paired difference, interval, valid coverage and one limit. |
| Introduction | Use one clearly fictional exchange with two plausible readings. State what would count against the hypothesis. A model could exploit reply wording, or change its answers whenever any context appears. |
| Related work | Compare the closest methods by what stays fixed, who judged the exchange and how disagreement enters scoring. Cite the actual release alongside the paper where they differ. [Methods comparison](comparison.md) |
| Data and design | Follow the sample from source rows through exclusions to retained pairs, prompts and votes. Distinguish prompted human text from constructed scenarios. List what readers saw, what each model saw and what remained hidden. [Constructs](constructs.md) |
| Systems and analysis | Record the frozen revision, prompt, model snapshot, settings and all development changes. Give one worked score. State weighting, failure handling, resampling unit and preselected comparisons. [Protocol](pilot-protocol.md) |
| Results | Report coverage first. Show absolute losses and **full minus answer-only loss** for each system. Negative favors full context. Give the swapped and pooled controls their own direction labels. Explain any reversal under common valid rows. [Figure guidance](figures.md) |
| Discussion and limits | Give the strongest competing explanation and one test that distinguishes it. Explain the narrower scope of public, repeated English replies, prior training exposure and small panels. End with the question that remains open. |
| Ethics and reproducibility | Credit creators, state permitted use and uncertainties, describe external processing, costs and AI assistance. Supply commands, input hashes, settings, exclusions and aggregate tables. Keep credentials, identities and raw logs private. [Run record](run-record.md) |

## Checks before making a claim

- **Sensitivity.** Did the forecast fit its own question better than its partner’s? Did keeping the two predictions separate outperform averaging them? Show stable cases even when a dramatic reversal illustrates the point.
- **Selection.** Label the enriched challenge exploratory. Show the number screened, retained and confirmed. Two votes select candidates and three other votes score each row. Keep disconfirming cases. The selection rate cannot estimate population prevalence.
- **Uncertainty.** Resample intact pairs within settings. Explain that readers and runs remain fixed. Claims about two models need a direct paired comparison. A small difference with a wide interval leaves the direction unresolved.
- **Scope.** Keep emotion attribution, perceived sarcasm and indirect answers separate. Preserve ties. Show format failures alongside valid-only and penalized results. Distinguish generated percentages from restricted letter scores. Human judgments of reply quality require their own evidence.

These recommendations adapt [APA JARS–Quant, Table 1](https://apastyle.apa.org/jars/quant-table-1.pdf) for secondary data, [ACL Rolling Review’s responsible NLP checklist](https://aclrollingreview.org/responsibleNLPresearch/) for artifacts and disclosure, and [NeurIPS reporting guidance](https://neurips.cc/public/guides/PaperChecklist) for claims and uncertainty. [Dodge et al.](https://aclanthology.org/D19-1224.pdf) motivate reporting development choices and resources. Recheck the intended venue’s current instructions before submission.
