# Prompt for an outside review of the whole study

The owner gave this to a second model on 18 December 2026 to check everything the Claude sessions built. It can be reused for any later review. Update the results paragraph first.

```text
Hey. I need a full run-through of my research project, and I want you to tell me plainly whether it's going right.

THE PROJECT
It's called Subtext Bench. It lives in the private GitHub repo AbeerDas/subtext-bench on the branch study/circa-context. Pull the latest first. If you're on my old laptop the checkout is at outputs/subtext-bench and the private workspace sits two folders up at work/. Otherwise follow docs/setup-new-machine.md steps 3, 5 and 9 to get the code, the public data and the saved model answers.

The question is whether language models read subtext the way people do. My starting example is a friend texting "oh i can do it i guess". I read that as a yes with some reluctance and no irritation. I want to know if models hear the same thing, and if they notice when context changes the meaning.

WHAT I'M DOING RIGHT NOW
Two paths. Path P is a paper on public datasets. Path H is a new dataset for the reluctant-yes question.

Path P uses four public tests. Circa indirect answers. A flipped-meaning set built from Circa, where the reply stays the same and the question changes. CEI emotions. CSC sarcasm. Every model forecasts how 100 human readers would split across the answer labels. I score that forecast with the Brier score against the real readers' votes. Every score sits beside yardsticks that use no language model at all, like an even split, the usual mix of answers, and a simple word counter that only sees the reply. Answer lists are shown in 16 balanced orders and the order is undone before scoring. Intervals come from a clustered bootstrap. Every pass rule was committed to the repo before the runs it governs were scored.

Path H started with a writer game. It's my home dataset, and here's why I'm doing it. Circa has only 12 "I guess" answers in 34,268 and no label for reluctance. I couldn't find any public dataset that rates agreement, reluctance and irritation separately on the same message. A proper human study needs consent, an ethics review, weeks and about $4,400. So for now I'm the data. The game shows me an invented texting situation, assigns a stance like reluctant yes or dodge, I type what I'd really send, and I label what I meant. My own labels are the answer key. This copies the writer-intent design of iSarcasm and deISEAR. I know the limits. It's one writer, the replies are performed rather than spontaneous, and a Claude model wrote the 120 situations. I have 9 replies so far. The pilot target is 40.

RESULTS SO FAR
Four frontier models, GPT-6.3 Astra, Gemini 4 Carbon, Claude Fable 5.2 and Claude Opus 5.5, beat the reply-only word counter on indirect answers by .107 to .161 and got 40 to 43 of 46 flipped pairs right on both sides. So the public tests can tell strong readers from weak ones.

When I reran the seven older and pilot models with shuffled answer orders, every one got clearly worse on at least one Circa test, by roughly .1 to .26. All seven now score worse than the word counter on indirect answers, six of them clearly. A free check found no scoring bug. All 4,400 saved shuffled answers match the order they were shown in. Read as the committed rule was written, only one model leans toward particular listed slots. A looser reading chosen after the fact finds three models putting 6 to 8 points too little on the last-listed answer. Either way position alone doesn't explain the drop.

On emotions no model beats the mix of emotions readers chose within each scenario type, mostly because models bet too much on one emotion. So emotion is treated as a diagnostic, not a ranking.

The shuffled emotion and sarcasm reruns, a repeat-and-reversed-order check, a speaker-or-listener wording check and an outside review by a GPT and a Gemini model were finishing on 18 December. If their files are in results/ and the research story when you read this, review them too.

A lot of the road to the paper was built ahead of the data on 18 December. That's stats.py, analysis_v3.py, paper/, docs/protocol-v3.md, writer_eval.py, exposure.py and study/. Anything not backed by a real run is marked STUB, and the protocol and study kit are marked DRAFT.

WHERE TO LOOK
Start with docs/handoff.md, docs/repo-map.md, CONTEXT.md and TICKETS.md, which is the plan of record with its decision gates. The repo map and docs/benchmark-landscape.md were still being written on 18 December, so pull again if they're missing. Then docs/research-story.md for what happened and why, docs/followup-protocol.md for every rule written before results, docs/precedents.md and docs/benchmark-landscape.md for prior work, and docs/methods-audit.md for two earlier audits. Code is in grade.py, references.py, answer_order.py, order_subset.py, study_cases.py and forecast_task.py, with the provider runners in runners/. Scores are in results/runs and the order and wording checks in results/diagnostics. The dashboard runs with python3.12 dashboard.py. Raw model answers and my writer replies are in private-data/.

WHAT I WANT FROM YOU
Do a full run-through and tell me if everything's going right. Be adversarial. A Claude model designed this, ran it and wrote every claim, and four of the eleven models tested are Claude models, so look hard for framing that flatters Claude or flatters the project. In particular,
1. Is the scoring code correct, including how shuffled orders are undone? Rescore something from the saved answers if you can.
2. Do the results support each claim in the story, the dashboard and the handoff? Check the numbers against the files.
3. Are the yardsticks fair and strong enough? Is anything missing that a reviewer would expect?
4. Is the answer-order finding real, and is it framed right against the published work on option-order bias?
5. Is the Brier score against 3 to 5 readers per item a sound target? What would you change?
6. Is the writer game a valid way to start Path H, and is its planned model test fair?
7. Is every STUB and DRAFT clearly separated from real results?
8. Is the roadmap in TICKETS.md realistic, and what would you cut or reorder?
9. Is anything private at risk? private-data/ must never go public.
10. Compared with how other benchmarks are built, what's the biggest thing I'm doing wrong or missing?

RULES
Don't call any model provider or spend money without asking me first. Never open the keys folder in ~/Library/Application Support/EQ-Evals-local. Don't print dataset rows, prompts or my replies. Read AGENTS.md and follow it.

Both your session and the Claude session will be gone soon, and I'm giving away this laptop today. So nothing can live only in chat. Write your whole review into the repo at docs/reviews/2026-12-18-outside-review.md. Rank findings by how much they matter. For each one give the evidence with file and line, say whether you checked it by running something or only by reading, and give the fix and the ticket in TICKETS.md it touches. End with a short plain-language verdict for me, since I'm a product person rather than a researcher, and the three things you'd do next.

Another Claude session may still be pushing to the same branch today. Don't edit files that are already in the repo. Commit only your review file, run git pull --rebase before you push, and never force-push.
```
