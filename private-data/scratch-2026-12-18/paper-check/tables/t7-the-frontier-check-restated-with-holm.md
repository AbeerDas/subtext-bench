# T7. The frontier check, restated with Holm

The frontier check's eight comparisons of 18 December restated in one Holm family, a sensitivity check (T-005, T-045). The p-values are read back from each saved 95% interval under a normal approximation, since the per-row draws stay private. The version 3 analysis replaces them with bootstrap p-values.

| Comparison | Approximate p | Holm-adjusted p | Passes at .05 |
| --- | --- | --- | --- |
| claude-fable-5.2 vs half_yes_no | <.001 | <.001 | yes |
| claude-fable-5.2 vs word_counter_reply | <.001 | <.001 | yes |
| claude-opus-5.5 vs half_yes_no | <.001 | <.001 | yes |
| claude-opus-5.5 vs word_counter_reply | <.001 | <.001 | yes |
| gemini-4-carbon vs half_yes_no | <.001 | <.001 | yes |
| gemini-4-carbon vs word_counter_reply | <.001 | <.001 | yes |
| gpt-6.3-astra vs half_yes_no | <.001 | <.001 | yes |
| gpt-6.3-astra vs word_counter_reply | <.001 | <.001 | yes |
