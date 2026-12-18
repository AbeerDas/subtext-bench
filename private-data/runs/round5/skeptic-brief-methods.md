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

**Who did the analysis.** A Claude model (Claude Opus 5.5) designed the benchmark, wrote the code, ran the analysis and wrote every claim below. Two of the evaluated models are Claude models. Model names are replaced by codes in the tables below. Codes F1 to F4 are the four frontier models from three companies, O1 to O3 are older models kept as controls, and P1 to P4 are the first pilot's small models.
