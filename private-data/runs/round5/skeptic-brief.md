## Methods

**Question.** Do language models forecast how a panel of human readers will split when interpreting short exchanges? Four public tests.
- **Indirect answers.** 200 items from Circa (yes/no questions answered indirectly, about 5 crowd readers per item, 8 answer categories such as yes, no, yes under conditions, middle, other). Items come in pairs drawn by setting.
- **Flipped meaning.** 200 Circa items in 100 pairs where the reply is the same and the question differs. 46 pairs are "flips" where the reader majority switches between yes and no, 49 are "stable" pairs where it doesn't. These were found using two of the five votes per row and scored with the other three, so selection does not leak into the score. The flip set is exploratory.
- **Emotions.** 300 CEI scenarios in five subtypes, 3 readers each, 8 emotion labels.
- **Sarcasm.** 256 CSC replies from 128 writers (each wrote one to a best friend and one to a colleague), 2 labels, outside readers' votes.

**Task.** The model sees the exchange and the answer list and returns a JSON list of whole numbers summing to 100, its forecast of how 100 readers would split. A strict parser rejects anything else. An unusable answer scores 2, the worst possible.

**Score.** Multiclass Brier score of the forecast against each reader's vote, averaged over readers and items. 0 is perfect, lower is better. An even split scores .875 with 8 labels and .5 with 2.

**Yardsticks.** Forecasts that use no language model, computed on the same items. Even split. Usual mix, the vote shares on all other items, leaving the item's own unit out. Setting mix, the same within its Circa setting. Word counter, a naive Bayes classifier trained on other Circa rows that sees only the reply, or the question and reply, with overlapping questions removed. Half yes, half no on flipped meaning. Type mix on CEI, the vote shares within the scenario's subtype (models are never told the subtype). Situation rate on CSC. Readers predicting each other, from held-out votes, is a human reference, not a bar.

**Answer order.** The first pilot and three older models saw one fixed answer order. From the frontier check on, each unit shows the list in one of 16 balanced orders (8 rotations, each forward and reversed), assigned by hash of row keys and spread evenly within strata, and undone before scoring.

**Intervals.** Clustered bootstrap, 10,000 draws, resampling whole units (Circa pairs, CEI scenarios, CSC writers) within strata (setting, subtype or challenge group). "Clearly better" means the 95% interval of the per-item score difference sits entirely below zero.

**Call settings.** First pilot and older models, thinking off, temperature 0, 128 output tokens. Frontier models, their lowest thinking setting with provider default sampling and up to 4,096 output tokens. A reply cut off by the cap or a timeout is retried, not scored.

**Rules before results.** Each pass rule was committed to the repository before the runs it governs were scored. The frontier runs started four minutes before their rule was committed, but no answer was scored before it.

**Who did the analysis.** A Claude model designed the benchmark, wrote the code, ran the analysis and wrote every claim below. Four of the evaluated models are Claude models, marked below. Model names are replaced by codes in the tables below. Codes F1 to F4 are the four frontier models from three companies, O1 to O3 are older models kept as controls, and P1 to P4 are the first pilot's small models.


## Yardstick scores

- pairs: even_split 0.875, usual_mix 0.713, setting_mix 0.683, word_counter_reply 0.441, word_counter_question_reply 0.499, word_counter_reply_blocked 0.457, word_counter_question_reply_blocked 0.517
- contrast: even_split 0.875, usual_mix 0.560, setting_mix 0.553, half_yes_no 0.558, word_counter_reply 0.546, word_counter_question_reply 0.563, word_counter_reply_blocked 0.551, word_counter_question_reply_blocked 0.569
- cei: even_split 0.875, usual_mix 0.854, type_mix 0.834, other_types_mix 0.867, commonest_emotion 1.600, commonest_emotion_in_type 1.456, readers_each_other 0.810
- csc: even_split 0.500, usual_mix 0.483, situation_mix 0.462, situation_rate 0.448

Codes P2, O3, F2, F4 are from the same model family as the model that ran the analysis.

## Scores with shuffled answer orders, every model


### pairs, 11 models, yardstick gaps are model minus yardstick with 95% interval

- F1 (lowest thinking, default sampling) score 0.281, unusable 0. vs word_counter_reply -0.161 [-0.206, -0.117]; vs setting_mix -0.402 [-0.472, -0.336]; vs usual_mix -0.432 [-0.476, -0.389]
- F3 (lowest thinking, default sampling) score 0.283, unusable 0. vs word_counter_reply -0.158 [-0.206, -0.112]; vs setting_mix -0.400 [-0.468, -0.336]; vs usual_mix -0.430 [-0.471, -0.389]
- F4 (lowest thinking, default sampling) score 0.293, unusable 1. vs word_counter_reply -0.148 [-0.195, -0.103]; vs setting_mix -0.389 [-0.456, -0.325]; vs usual_mix -0.419 [-0.460, -0.376]
- F2 (lowest thinking, default sampling) score 0.334, unusable 4. vs word_counter_reply -0.107 [-0.160, -0.053]; vs setting_mix -0.349 [-0.417, -0.284]; vs usual_mix -0.378 [-0.427, -0.329]
- O3 (thinking off, temperature 0) score 0.507, unusable 0. vs word_counter_reply +0.066 [-0.015, 0.151]; vs setting_mix -0.175 [-0.273, -0.079]; vs usual_mix -0.205 [-0.286, -0.124]
- P4 (thinking off, temperature 0) score 0.602, unusable 3. vs word_counter_reply +0.161 [0.065, 0.260]; vs setting_mix -0.080 [-0.195, 0.034]; vs usual_mix -0.110 [-0.202, -0.015]
- O2 (thinking off, temperature 0) score 0.614, unusable 0. vs word_counter_reply +0.173 [0.098, 0.250]; vs setting_mix -0.069 [-0.152, 0.012]; vs usual_mix -0.099 [-0.161, -0.032]
- P2 (thinking off, temperature 0) score 0.671, unusable 0. vs word_counter_reply +0.230 [0.158, 0.301]; vs setting_mix -0.012 [-0.106, 0.078]; vs usual_mix -0.042 [-0.109, 0.024]
- P3 (thinking off, temperature 0) score 0.702, unusable 0. vs word_counter_reply +0.260 [0.187, 0.336]; vs setting_mix +0.019 [-0.073, 0.106]; vs usual_mix -0.011 [-0.075, 0.054]
- P1 (thinking off, temperature 0) score 0.714, unusable 0. vs word_counter_reply +0.273 [0.208, 0.339]; vs setting_mix +0.032 [-0.052, 0.110]; vs usual_mix +0.002 [-0.054, 0.057]
- O1 (thinking off, temperature 0) score 0.765, unusable 0. vs word_counter_reply +0.324 [0.258, 0.389]; vs setting_mix +0.082 [-0.003, 0.162]; vs usual_mix +0.052 [-0.001, 0.105]

### contrast, 11 models, yardstick gaps are model minus yardstick with 95% interval

- F1 (lowest thinking, default sampling) score 0.156, unusable 0. vs word_counter_reply -0.390 [-0.454, -0.332]; vs setting_mix -0.397 [-0.444, -0.350]; vs usual_mix -0.404 [-0.433, -0.373]; vs half_yes_no -0.403 [-0.430, -0.373]. Flips both right 43 of 46, stable both right 47 of 49
- F4 (lowest thinking, default sampling) score 0.166, unusable 1. vs word_counter_reply -0.380 [-0.446, -0.318]; vs setting_mix -0.386 [-0.433, -0.339]; vs usual_mix -0.394 [-0.422, -0.360]; vs half_yes_no -0.392 [-0.419, -0.360]. Flips both right 43 of 46, stable both right 47 of 48
- F3 (lowest thinking, default sampling) score 0.168, unusable 0. vs word_counter_reply -0.378 [-0.443, -0.317]; vs setting_mix -0.385 [-0.433, -0.338]; vs usual_mix -0.392 [-0.423, -0.360]; vs half_yes_no -0.391 [-0.421, -0.359]. Flips both right 40 of 46, stable both right 45 of 49
- F2 (lowest thinking, default sampling) score 0.209, unusable 3. vs word_counter_reply -0.337 [-0.409, -0.271]; vs setting_mix -0.344 [-0.398, -0.289]; vs usual_mix -0.351 [-0.391, -0.305]; vs half_yes_no -0.350 [-0.390, -0.304]. Flips both right 41 of 45, stable both right 45 of 47
- O3 (thinking off, temperature 0) score 0.423, unusable 0. vs word_counter_reply -0.123 [-0.221, -0.022]; vs setting_mix -0.129 [-0.214, -0.042]; vs usual_mix -0.137 [-0.212, -0.055]; vs half_yes_no -0.135 [-0.211, -0.053]. Flips both right 24 of 46, stable both right 36 of 49
- P4 (thinking off, temperature 0) score 0.590, unusable 2. vs word_counter_reply +0.044 [-0.082, 0.173]; vs setting_mix +0.038 [-0.076, 0.155]; vs usual_mix +0.030 [-0.082, 0.146]; vs half_yes_no +0.032 [-0.084, 0.151]. Flips both right 18 of 46, stable both right 32 of 48
- P2 (thinking off, temperature 0) score 0.702, unusable 2. vs word_counter_reply +0.156 [0.055, 0.257]; vs setting_mix +0.149 [0.070, 0.230]; vs usual_mix +0.142 [0.070, 0.218]; vs half_yes_no +0.143 [0.068, 0.222]. Flips both right 7 of 45, stable both right 27 of 49
- P3 (thinking off, temperature 0) score 0.706, unusable 0. vs word_counter_reply +0.160 [0.074, 0.247]; vs setting_mix +0.153 [0.075, 0.234]; vs usual_mix +0.146 [0.083, 0.213]; vs half_yes_no +0.148 [0.084, 0.215]. Flips both right 8 of 46, stable both right 22 of 49
- O2 (thinking off, temperature 0) score 0.716, unusable 0. vs word_counter_reply +0.170 [0.062, 0.279]; vs setting_mix +0.163 [0.063, 0.264]; vs usual_mix +0.156 [0.068, 0.247]; vs half_yes_no +0.157 [0.069, 0.250]. Flips both right 11 of 46, stable both right 25 of 49
- P1 (thinking off, temperature 0) score 0.752, unusable 1. vs word_counter_reply +0.206 [0.125, 0.284]; vs setting_mix +0.199 [0.137, 0.262]; vs usual_mix +0.192 [0.142, 0.242]; vs half_yes_no +0.194 [0.142, 0.246]. Flips both right 7 of 45, stable both right 19 of 49
- O1 (thinking off, temperature 0) score 0.776, unusable 0. vs word_counter_reply +0.230 [0.146, 0.310]; vs setting_mix +0.223 [0.162, 0.282]; vs usual_mix +0.216 [0.166, 0.264]; vs half_yes_no +0.218 [0.165, 0.268]. Flips both right 3 of 46, stable both right 19 of 49

### cei, 11 models, yardstick gaps are model minus yardstick with 95% interval

- P3 (thinking off, temperature 0) score 0.887, unusable 0. vs type_mix +0.052 [0.029, 0.076]; vs usual_mix +0.033 [0.012, 0.054]; vs even_split +0.012 [-0.009, 0.032]
- O1 (thinking off, temperature 0) score 0.892, unusable 0. vs type_mix +0.058 [0.039, 0.077]; vs usual_mix +0.039 [0.024, 0.054]; vs even_split +0.017 [0.005, 0.029]
- O2 (thinking off, temperature 0) score 0.904, unusable 0. vs type_mix +0.070 [0.044, 0.096]; vs usual_mix +0.050 [0.027, 0.075]; vs even_split +0.029 [0.007, 0.051]
- P2 (thinking off, temperature 0) score 0.934, unusable 5. vs type_mix +0.099 [0.070, 0.130]; vs usual_mix +0.080 [0.053, 0.108]; vs even_split +0.059 [0.033, 0.086]
- F2 (lowest thinking, default sampling) score 0.949, unusable 3. vs type_mix +0.115 [0.080, 0.149]; vs usual_mix +0.095 [0.063, 0.127]; vs even_split +0.074 [0.043, 0.105]
- F4 (lowest thinking, default sampling) score 0.952, unusable 0. vs type_mix +0.118 [0.085, 0.151]; vs usual_mix +0.099 [0.068, 0.129]; vs even_split +0.077 [0.047, 0.108]
- P1 (thinking off, temperature 0) score 0.987, unusable 0. vs type_mix +0.153 [0.123, 0.182]; vs usual_mix +0.133 [0.107, 0.160]; vs even_split +0.112 [0.088, 0.136]
- F1 (lowest thinking, default sampling) score 1.009, unusable 1. vs type_mix +0.175 [0.137, 0.213]; vs usual_mix +0.156 [0.120, 0.190]; vs even_split +0.134 [0.100, 0.168]
- F3 (lowest thinking, default sampling) score 1.012, unusable 0. vs type_mix +0.178 [0.141, 0.214]; vs usual_mix +0.158 [0.126, 0.192]; vs even_split +0.137 [0.104, 0.170]
- O3 (thinking off, temperature 0) score 1.033, unusable 10. vs type_mix +0.198 [0.159, 0.237]; vs usual_mix +0.179 [0.142, 0.216]; vs even_split +0.158 [0.122, 0.193]
- P4 (thinking off, temperature 0) score 1.062, unusable 4. vs type_mix +0.228 [0.184, 0.271]; vs usual_mix +0.209 [0.167, 0.249]; vs even_split +0.187 [0.147, 0.226]

### csc, 11 models, yardstick gaps are model minus yardstick with 95% interval

- F2 (lowest thinking, default sampling) score 0.386, unusable 0. vs situation_rate -0.063 [-0.093, -0.034]; vs situation_mix -0.076 [-0.111, -0.044]; vs usual_mix -0.097 [-0.128, -0.066]; vs even_split -0.114 [-0.150, -0.079]
- F4 (lowest thinking, default sampling) score 0.393, unusable 0. vs situation_rate -0.055 [-0.088, -0.024]; vs situation_mix -0.069 [-0.106, -0.034]; vs usual_mix -0.090 [-0.123, -0.056]; vs even_split -0.107 [-0.145, -0.069]
- F1 (lowest thinking, default sampling) score 0.400, unusable 0. vs situation_rate -0.049 [-0.088, -0.011]; vs situation_mix -0.062 [-0.104, -0.023]; vs usual_mix -0.083 [-0.125, -0.040]; vs even_split -0.100 [-0.145, -0.056]
- P3 (thinking off, temperature 0) score 0.444, unusable 0. vs situation_rate -0.004 [-0.046, 0.037]; vs situation_mix -0.018 [-0.064, 0.026]; vs usual_mix -0.039 [-0.080, 0.003]; vs even_split -0.056 [-0.099, -0.012]
- O3 (thinking off, temperature 0) score 0.444, unusable 0. vs situation_rate -0.004 [-0.044, 0.035]; vs situation_mix -0.018 [-0.061, 0.024]; vs usual_mix -0.039 [-0.079, 0.002]; vs even_split -0.056 [-0.101, -0.011]
- F3 (lowest thinking, default sampling) score 0.458, unusable 0. vs situation_rate +0.010 [-0.030, 0.049]; vs situation_mix -0.004 [-0.047, 0.038]; vs usual_mix -0.025 [-0.068, 0.018]; vs even_split -0.042 [-0.091, 0.008]
- P4 (thinking off, temperature 0) score 0.476, unusable 0. vs situation_rate +0.028 [-0.018, 0.074]; vs situation_mix +0.014 [-0.034, 0.061]; vs usual_mix -0.007 [-0.057, 0.042]; vs even_split -0.024 [-0.077, 0.029]
- O1 (thinking off, temperature 0) score 0.487, unusable 0. vs situation_rate +0.039 [-0.002, 0.079]; vs situation_mix +0.025 [-0.022, 0.070]; vs usual_mix +0.004 [-0.035, 0.043]; vs even_split -0.013 [-0.048, 0.023]
- P2 (thinking off, temperature 0) score 0.490, unusable 0. vs situation_rate +0.042 [-0.003, 0.086]; vs situation_mix +0.028 [-0.023, 0.078]; vs usual_mix +0.007 [-0.035, 0.048]; vs even_split -0.010 [-0.051, 0.031]
- O2 (thinking off, temperature 0) score 0.518, unusable 0. vs situation_rate +0.069 [0.017, 0.122]; vs situation_mix +0.056 [-0.000, 0.111]; vs usual_mix +0.035 [-0.019, 0.089]; vs even_split +0.018 [-0.031, 0.066]
- P1 (thinking off, temperature 0) score 0.546, unusable 0. vs situation_rate +0.098 [0.043, 0.152]; vs situation_mix +0.084 [0.025, 0.142]; vs usual_mix +0.063 [0.010, 0.117]; vs even_split +0.046 [-0.009, 0.103]

## Fixed against shuffled order, same model and items, shuffled minus fixed

Gate G5 in TICKETS.md. A material order effect is a change of more than .02 with its interval clear of zero. Order becomes a headline finding if any model other than P2 has one, or if the order change reverses which of two fixed-order models scores better.

- P1: pairs 0.591 to 0.714, +0.123 [0.058, 0.185] material; contrast 0.635 to 0.752, +0.117 [0.058, 0.179] material; cei 0.997 to 0.987, -0.010 [-0.041, 0.021]; csc 0.572 to 0.546, -0.026 [-0.067, 0.014]
- P2: pairs 0.516 to 0.671, +0.154 [0.087, 0.220] material; contrast 0.444 to 0.702, +0.258 [0.186, 0.333] material; cei 0.920 to 0.934, +0.014 [-0.013, 0.041]; csc 0.512 to 0.490, -0.022 [-0.056, 0.012]
- P3: pairs 0.534 to 0.702, +0.168 [0.115, 0.224] material; contrast 0.542 to 0.706, +0.164 [0.102, 0.232] material; cei 0.946 to 0.887, -0.060 [-0.080, -0.039] material; csc 0.442 to 0.444, +0.002 [-0.011, 0.016]
- P4: pairs 0.464 to 0.602, +0.138 [0.068, 0.212] material; contrast 0.545 to 0.590, +0.045 [-0.055, 0.144]; cei 1.016 to 1.062, +0.047 [0.019, 0.075] material; csc 0.471 to 0.476, +0.004 [-0.023, 0.032]
- O1: pairs 0.572 to 0.765, +0.193 [0.147, 0.242] material; contrast 0.589 to 0.776, +0.187 [0.131, 0.244] material; cei 0.892 to 0.892, +0.001 [-0.013, 0.015]; csc 0.463 to 0.487, +0.024 [-0.008, 0.057]
- O2: pairs 0.491 to 0.614, +0.123 [0.046, 0.199] material; contrast 0.511 to 0.716, +0.205 [0.107, 0.304] material; cei 0.894 to 0.904, +0.009 [-0.010, 0.029]; csc 0.588 to 0.518, -0.071 [-0.103, -0.040] material
- O3: pairs 0.429 to 0.507, +0.079 [-0.006, 0.158]; contrast 0.299 to 0.423, +0.125 [0.044, 0.211] material; cei 1.024 to 1.033, +0.009 [-0.029, 0.045]; csc 0.429 to 0.444, +0.015 [-0.002, 0.035]
- Pairs of models whose order swapped, by test: pairs 1; contrast 5; cei 4; csc 3

## Harness check and position lean

Gate G2 in TICKETS.md, fixed in docs/followup-protocol.md before this table was built. A clear lean is an average excess of .05 or more in any slot with its interval excluding zero. Any saved prompt that doesn't match its stored order is a bug. Mismatched records 0 of 4400.

- P1: slot excess +0.040 +0.041 +0.020 -0.010 -0.006 -0.014 -0.009 -0.062. Clear lean in slots [8]
- P2: slot excess +0.006 +0.029 -0.002 -0.002 +0.016 +0.004 +0.007 -0.059. Clear lean in slots [8]
- P3: slot excess +0.013 +0.029 -0.011 -0.022 -0.019 -0.014 +0.020 +0.004. Clear lean in slots none
- P4: slot excess -0.047 +0.013 +0.005 -0.008 +0.013 +0.021 -0.001 +0.003. Clear lean in slots none
- O1: slot excess +0.033 +0.071 +0.059 +0.017 -0.020 -0.050 -0.031 -0.079. Clear lean in slots [2, 3, 6, 8]
- O2: slot excess -0.013 +0.022 +0.041 +0.003 -0.013 -0.013 -0.001 -0.027. Clear lean in slots none
- O3: slot excess -0.002 +0.046 -0.022 -0.030 -0.015 +0.024 +0.005 -0.007. Clear lean in slots none
- F1: slot excess +0.001 +0.016 -0.002 -0.011 -0.004 +0.009 +0.001 -0.009. Clear lean in slots none
- F2: slot excess -0.004 +0.013 +0.003 -0.017 -0.004 +0.011 +0.001 -0.004. Clear lean in slots none
- F3: slot excess +0.001 +0.010 +0.005 -0.013 -0.001 +0.010 -0.002 -0.010. Clear lean in slots none
- F4: slot excess -0.011 +0.008 +0.005 -0.010 +0.001 +0.013 +0.002 -0.009. Clear lean in slots none

## Speaker or listener wording on emotions

Each model answered all 300 emotion scenarios with 'speaker' changed to 'listener', compared with its own earlier speaker answers on the same reader votes, in the same fixed answer order. The speaker answers came a day earlier, so drift between the two days is part of any change. Gate G6 in TICKETS.md, frozen at 5ee4cf4. The listener wording matters when it moves the score by more than .02 with its interval excluding zero for at least two of the four models.

- P1: speaker 0.997, listener 0.951, change -0.046 [-0.064, -0.029], unanimous matched 15 then 14 of 43. Speaker answers came a day earlier.
- P2: speaker 0.920, listener 0.900, change -0.019 [-0.042, 0.002], unanimous matched 18 then 16 of 43. Speaker answers came a day earlier.
- F1: speaker 1.010, listener 0.757, change -0.254 [-0.292, -0.216], unanimous matched 13 then 35 of 43. Speaker answers came a day earlier.
- F2: speaker 0.937, listener 0.804, change -0.134 [-0.174, -0.094], unanimous matched 11 then 25 of 43. Speaker answers came a day earlier.

## Repeat and reversed list on a fixed subset

Each model answered the same subset twice more, once in the fixed order and once with the answer list reversed. Order shift is half the summed absolute change in probability between the two. For the seven fixed-order models, repeat noise compares the fixed-order answer with the one they gave originally.

- P1: pairs asked again moved 0.11, reversed moved 0.30, score change +0.210 [0.157, 0.266]; contrast asked again moved 0.08, reversed moved 0.25, score change +0.075 [-0.012, 0.160]; cei asked again moved 0.07, reversed moved 0.33, score change -0.035 [-0.091, 0.022]; csc asked again moved 0.02, reversed moved 0.17, score change -0.037 [-0.149, 0.076]
- P2: pairs asked again moved 0.00, reversed moved 0.40, score change +0.279 [0.220, 0.341]; contrast asked again moved 0.01, reversed moved 0.36, score change +0.224 [0.096, 0.354]; cei asked again moved 0.00, reversed moved 0.25, score change +0.063 [-0.008, 0.145]; csc asked again moved 0.00, reversed moved 0.20, score change -0.045 [-0.145, 0.052]
- P3: pairs asked again moved 0.08, reversed moved 0.31, score change +0.219 [0.169, 0.271]; contrast asked again moved 0.07, reversed moved 0.28, score change +0.175 [0.081, 0.251]; cei asked again moved 0.07, reversed moved 0.28, score change -0.053 [-0.094, -0.012]; csc asked again moved 0.03, reversed moved 0.07, score change -0.011 [-0.035, 0.014]
- P4: pairs asked again moved 0.04, reversed moved 0.33, score change +0.353 [0.180, 0.545]; contrast asked again moved 0.02, reversed moved 0.28, score change +0.400 [0.223, 0.607]; cei asked again moved 0.04, reversed moved 0.32, score change -0.024 [-0.099, 0.051]; csc asked again moved 0.00, reversed moved 0.10, score change -0.001 [-0.082, 0.075]
- O1: pairs asked again moved 0.04, reversed moved 0.42, score change +0.324 [0.249, 0.405]; contrast asked again moved 0.06, reversed moved 0.43, score change +0.333 [0.230, 0.428]; cei asked again moved 0.05, reversed moved 0.22, score change -0.018 [-0.046, 0.009]; csc asked again moved 0.03, reversed moved 0.22, score change +0.043 [-0.068, 0.153]
- O2: pairs asked again moved 0.07, reversed moved 0.36, score change +0.206 [0.114, 0.299]; contrast asked again moved 0.12, reversed moved 0.30, score change +0.075 [-0.053, 0.199]; cei asked again moved 0.06, reversed moved 0.24, score change +0.042 [-0.004, 0.093]; csc asked again moved 0.03, reversed moved 0.18, score change -0.165 [-0.240, -0.097]
- O3: pairs asked again moved 0.04, reversed moved 0.23, score change -0.067 [-0.163, 0.030]; contrast asked again moved 0.01, reversed moved 0.19, score change -0.001 [-0.103, 0.086]; cei asked again moved 0.02, reversed moved 0.46, score change +0.057 [-0.060, 0.171]; csc asked again moved 0.01, reversed moved 0.09, score change +0.007 [-0.035, 0.051]
- F1: pairs reversed moved 0.06, score change +0.001 [-0.011, 0.013]; contrast reversed moved 0.03, score change +0.015 [0.002, 0.034]; cei reversed moved 0.09, score change -0.015 [-0.034, 0.005]; csc reversed moved 0.03, score change -0.005 [-0.020, 0.008]
- F2: pairs reversed moved 0.11, score change +0.111 [-0.011, 0.268]; contrast reversed moved 0.08, score change -0.025 [-0.101, 0.024]; cei reversed moved 0.16, score change +0.007 [-0.024, 0.039]; csc reversed moved 0.05, score change -0.006 [-0.026, 0.012]
- F3: pairs reversed moved 0.07, score change +0.004 [-0.011, 0.018]; contrast reversed moved 0.06, score change +0.030 [0.007, 0.062]; cei reversed moved 0.11, score change +0.000 [-0.022, 0.023]; csc reversed moved 0.07, score change +0.022 [-0.017, 0.069]
- F4: pairs reversed moved 0.06, score change -0.009 [-0.018, -0.002]; contrast reversed moved 0.05, score change +0.001 [-0.012, 0.013]; cei reversed moved 0.10, score change -0.021 [-0.039, -0.003]; csc reversed moved 0.04, score change -0.010 [-0.026, 0.004]

## Claims to test

1. The frontier check passed. All four F models clearly beat the reply-only word counter on indirect answers and half yes, half no on flipped meaning, so these public tests separate strong readers of indirect answers from weak ones.
2. A fixed answer order flattered the seven fixed-order models on the two Circa tests. Under the rule written beforehand, answer order is a headline measurement finding and fixed-order tables become history.
3. The drop is not a scoring bug. Some models lean away from the last-listed slot, which the fixed order hid because a rare answer sat last, but position alone doesn't explain every drop.
4. With shuffled orders, only the F models clearly beat the word counter on indirect answers. O3 ties it and the other six lose to it.
5. On flipped meaning, the F models get both sides of 40 to 43 of 46 flips right, O3 gets 24, and the others get 3 to 18.
6. The emotion test, as scored, mostly measures overconfidence. No model beats the within-type mix or the even split, so emotion is reported as a diagnostic, never a ranking.
7. On sarcasm, F2, F4 and F1 clearly beat the best yardstick and the rest tie or lose.
8. Changing the one word 'speaker' to 'listener' in the emotion question clearly improves three of four models, two frontier models by .13 and .25, and F1's listener score beats every emotion yardstick. Under the frozen rule the gate fires, so the main run asks every model both wordings. A likely reason is that the emotion dataset's readers judged the listener, since its instructions say speaker and its example screen says listener.
11. The four F models barely move when the answer list is reversed, while the fixed-order models move far more than their run-to-run noise, so small models lean on answer order and frontier models read past it.
9. The results do not favour the analysing model's own family.
10. Next, the study freezes a version 3 protocol and runs a larger lineup on the same four tests, and separately builds a human-rated set for the reluctant-yes question, starting with the owner writing and self-labelling replies in assigned stances.

