# T5. Robustness

Robustness and measurement checks, each a paired change on the same items. Answer-order rows are shuffled minus fixed loss, with the order bridge's interval, and read material when the change passes .02 with its interval clear of zero (gate G5). Position rows give a model's largest excess probability toward one listed slot over the readers' share there, on the 400 shuffled Circa items, and its largest excess away from a slot when that is larger. The rule committed for gate G2 counts a clear lean when a slot's excess is at least .05 toward it with the interval clear of zero. A lean away from a slot counts only under the either-direction reading set when this table was first built, a departure. PENDING rows wait on the ticket named.

| Check | Model | Before | After | Change | Interval | Source or ticket |
| --- | --- | --- | --- | --- | --- | --- |
| Answer order, indirect answers | GPT-4.1 mini | .591 | .714 | +.123 | [.058, .185] | material |
| Answer order, indirect answers | Claude Haiku 4.5 | .516 | .671 | +.154 | [.087, .220] | material |
| Answer order, indirect answers | DeepSeek V4.1 Flash | .534 | .702 | +.168 | [.115, .224] | material |
| Answer order, indirect answers | Gemma 4 31B | .464 | .602 | +.138 | [.068, .212] | material |
| Answer order, indirect answers | GPT-4o mini | .572 | .765 | +.193 | [.147, .242] | material |
| Answer order, indirect answers | GPT-4o | .491 | .614 | +.123 | [.046, .199] | material |
| Answer order, indirect answers | Claude Opus 4.5 | .429 | .507 | +.079 | [−.006, .158] | not material |
| Answer order, flipped meaning | GPT-4.1 mini | .635 | .752 | +.117 | [.058, .179] | material |
| Answer order, flipped meaning | Claude Haiku 4.5 | .444 | .702 | +.258 | [.186, .333] | material |
| Answer order, flipped meaning | DeepSeek V4.1 Flash | .542 | .706 | +.164 | [.102, .232] | material |
| Answer order, flipped meaning | Gemma 4 31B | .545 | .590 | +.045 | [−.055, .144] | not material |
| Answer order, flipped meaning | GPT-4o mini | .589 | .776 | +.187 | [.131, .244] | material |
| Answer order, flipped meaning | GPT-4o | .511 | .716 | +.205 | [.107, .304] | material |
| Answer order, flipped meaning | Claude Opus 4.5 | .299 | .423 | +.125 | [.044, .211] | material |
| Answer order, emotion | GPT-4.1 mini | .997 | .987 | −.010 | [−.041, .021] | not material |
| Answer order, emotion | Claude Haiku 4.5 | .920 | .934 | +.014 | [−.013, .041] | not material |
| Answer order, emotion | DeepSeek V4.1 Flash | .946 | .887 | −.060 | [−.080, −.039] | material |
| Answer order, emotion | Gemma 4 31B | 1.016 | 1.062 | +.047 | [.019, .075] | material |
| Answer order, emotion | GPT-4o mini | .892 | .892 | +.001 | [−.013, .015] | not material |
| Answer order, emotion | GPT-4o | .894 | .904 | +.009 | [−.010, .029] | not material |
| Answer order, emotion | Claude Opus 4.5 | 1.024 | 1.033 | +.009 | [−.029, .045] | not material |
| Answer order, emotion | GPT-6.3 Astra | 1.010 | 1.009 | −.001 | PENDING | T-021 |
| Answer order, emotion | Claude Opus 5.5 | .937 | .949 | +.012 | PENDING | T-021 |
| Answer order, sarcasm | GPT-4.1 mini | .572 | .546 | −.026 | [−.067, .014] | not material |
| Answer order, sarcasm | Claude Haiku 4.5 | .512 | .490 | −.022 | [−.056, .012] | not material |
| Answer order, sarcasm | DeepSeek V4.1 Flash | .442 | .444 | +.002 | [−.011, .016] | not material |
| Answer order, sarcasm | Gemma 4 31B | .471 | .476 | +.004 | [−.023, .032] | not material |
| Answer order, sarcasm | GPT-4o mini | .463 | .487 | +.024 | [−.008, .057] | not material |
| Answer order, sarcasm | GPT-4o | .588 | .518 | −.071 | [−.103, −.040] | material |
| Answer order, sarcasm | Claude Opus 4.5 | .429 | .444 | +.015 | [−.002, .035] | not material |
| Reversed answer list on 10 pilot items | Pilot four, pooled |  |  | +.093 | [.008, .201] | M05 |
| Listener wording on emotion | GPT-4.1 mini |  |  | −.046 | [−.064, −.029] | results/diagnostics/2026-12-18-listener.json |
| Listener wording on emotion | Claude Haiku 4.5 |  |  | −.019 | [−.042, .002] | results/diagnostics/2026-12-18-listener.json |
| Listener wording on emotion | GPT-6.3 Astra |  |  | −.254 | [−.292, −.216] | results/diagnostics/2026-12-18-listener.json |
| Listener wording on emotion | Claude Opus 5.5 |  |  | −.134 | [−.174, −.094] | results/diagnostics/2026-12-18-listener.json |
| Settings bridge | Claude Opus 4.5 |  |  | PENDING | PENDING | T-026 |
| Settings bridge | gpt-5.4 |  |  | PENDING | PENDING | T-026 |
| Thinking effort on flipped meaning | GPT-6 Luna |  |  | PENDING | PENDING | T-043 |
| Thinking effort on flipped meaning | Claude Haiku 5.5 |  |  | PENDING | PENDING | T-043 |
| Thinking effort on flipped meaning | Gemini 4 Hydrogen |  |  | PENDING | PENDING | T-043 |
| Drift across the main run | Claude Haiku 4.5 |  |  | PENDING | PENDING | T-041 |
| Drift across the main run | GPT-4.1 mini |  |  | PENDING | PENDING | T-041 |
| Position lean toward slot 2 | GPT-4.1 mini |  |  | +.041 | [.014, .067] | no clear lean |
| Position lean away from slot 8 | GPT-4.1 mini |  |  | −.062 | [−.097, −.028] | past the bar away from the slot, outside the committed rule |
| Position lean toward slot 2 | Claude Haiku 4.5 |  |  | +.029 | [.005, .052] | no clear lean |
| Position lean away from slot 8 | Claude Haiku 4.5 |  |  | −.059 | [−.095, −.025] | past the bar away from the slot, outside the committed rule |
| Position lean toward slot 2 | DeepSeek V4.1 Flash |  |  | +.029 | [.004, .053] | no clear lean |
| Position lean toward slot 6 | Gemma 4 31B |  |  | +.021 | [−.008, .050] | no clear lean |
| Position lean away from slot 1 | Gemma 4 31B |  |  | −.047 | [−.075, −.020] | no clear lean |
| Position lean toward slot 2 | GPT-4o mini |  |  | +.071 | [.043, .098] | clear lean |
| Position lean away from slot 8 | GPT-4o mini |  |  | −.079 | [−.117, −.044] | no clear lean |
| Position lean toward slot 3 | GPT-4o |  |  | +.041 | [.009, .072] | no clear lean |
| Position lean toward slot 2 | Claude Opus 4.5 |  |  | +.046 | [.022, .072] | no clear lean |
| Position lean toward slot 2 | GPT-6.3 Astra |  |  | +.016 | [.006, .026] | no clear lean |
| Position lean toward slot 2 | Claude Opus 5.5 |  |  | +.013 | [.004, .023] | no clear lean |
| Position lean away from slot 4 | Claude Opus 5.5 |  |  | −.017 | [−.032, −.002] | no clear lean |
| Position lean toward slot 2 | Gemini 4 Carbon |  |  | +.010 | [.002, .019] | no clear lean |
| Position lean away from slot 4 | Gemini 4 Carbon |  |  | −.013 | [−.026, −.001] | no clear lean |
| Position lean toward slot 6 | Claude Fable 5.2 |  |  | +.013 | [.002, .024] | no clear lean |
| Repeat noise, indirect answers | Five models of T-022 |  |  | PENDING | PENDING | T-022 |
| Repeat noise, flipped meaning | Five models of T-022 |  |  | PENDING | PENDING | T-022 |
| Repeat noise, emotion | Five models of T-022 |  |  | PENDING | PENDING | T-022 |
| Repeat noise, sarcasm | Five models of T-022 |  |  | PENDING | PENDING | T-022 |
