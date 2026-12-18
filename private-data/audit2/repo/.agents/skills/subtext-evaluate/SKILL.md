---
name: subtext-evaluate
description: Validate a Subtext Bench task, run offline baselines and check an authorized Inspect run for leaks, bad scoring or unfair comparisons.
---

# Evaluation review

Read [the public task](../../../docs/circa-inspect.md) and [run record](../../../docs/run-record.md) from the repository root.

1. Choose one dataset, target, unit, split and version. Confirm the data digest and record a frozen sample list privately. Circa's eight answer choices and the proposed three-axis task require different scorers.
2. Run the offline tests and relevant baseline. Check a hand-scored split vote, a deliberately invalid answer, an absent answer and a correct answer. Investigate skips separately from failures.
3. Inspect the exact model-visible input. Exclude votes, condition keys, future turns, reviewer notes and model identities. Keep related examples together. Ensure the intended comparison changes just the planned input.
4. Use a mock first. For an authorized provider run, start with one sample, inspect the saved log and check coverage before scaling. Record settings, failed attempts, spend and deviations. Leave credentials in the user's environment.
5. Return an audit with passed checks, failed checks, untested paths and the smallest fix for each issue. Compare only matching samples with the same label space and loss. Keep failure rates visible.

Never infer willingness from an indirect-answer label. Treat any hosted evaluation of source text as a separate data-use decision.
