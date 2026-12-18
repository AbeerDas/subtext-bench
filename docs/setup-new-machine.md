# Setting up on a new Mac

> **For the owner, moving to a new Mac with Claude Code.** It covers what to check before the old Mac goes, then the order to rebuild everything on the new one. Each command was read against its script on 18 December 2026, and the ones that need no keys, large downloads or private replies were run. Commands run from the checkout's root unless a step says otherwise.

Almost everything comes back from this repository or from a pinned public address. Three things don't. The provider keys live only in a file on the old Mac, and Claude Code's own notes live in its home folder. Anything a Claude Code session left in its temporary folder is gone once the Mac restarts, and the second audit's results sit there until step 2 of the next list saves them.

## Before the old Mac goes

1. **Save any run that finished after the last save.** Most of the round of 18 December is already committed in `private-data/runs/round5`. Runs and checks still going keep writing to `../../work/round5`, so copy the folder again once they finish. The copy replaces saved files with their newer versions, such as a spending ledger, and adds new ones. The second line lists what changed.

   ```sh
   cp -R ../../work/round5 private-data/runs/
   git status --short private-data/runs/round5
   ```

2. **Save the second audit.** Its findings, its verdict write-up and the scripts that checked them sit only in a Claude Code session's temporary folder, which macOS empties when it restarts, so do this before any restart. The `echo` line should print one folder whose name ends in `scratchpad`. If it prints `.` or more than one line, stop and ask Claude Code where `audit2_result.json` is.

   ```sh
   audit2=$(dirname "$(find /private/tmp/claude-$(id -u) -maxdepth 4 -name audit2_result.json)")
   echo "$audit2"
   mkdir -p private-data/audit2
   cp "$audit2/audit2_result.json" private-data/audit2/
   rsync -a --exclude /repo --exclude /merge_repo --exclude /n07/clean --exclude /n07/refbuild --exclude /n07/worktree --exclude /n10 --exclude /n21 --exclude /n27_web --exclude /trace --exclude /tmp "$audit2/audit2/" private-data/audit2/
   ```

   The copy leaves out five copies of this checkout, which git already holds, and the web pages and papers the audit downloaded. One of those is a copy of the Circa paper that quotes dataset rows. A scan on 18 December 2026 compared what the copy keeps, about 130 files and 1.7 MB, with every Circa, CEI and CSC text field of 30 characters or more. It found no dataset text apart from one stock phrase that two committed test files already hold. If the folder changed after that, have Claude Code scan it again before committing.

3. **Save the writer replies.** This copies the game's private file into `private-data/writer/writer.jsonl` for the next commit.

   ```sh
   python3.12 writer_sync.py save
   ```

4. **Commit, read the list, then push.** The working rhythm in [AGENTS.md](../AGENTS.md) says never to stage raw records. `private-data` is the one exception, by the owner's decision of 18 December 2026, so tell a new Claude Code session that if it refuses. Add any other finished work by name the same way.

   ```sh
   git add private-data/runs/round5 private-data/audit2 private-data/writer/writer.jsonl
   git commit -m "Save the last runs, the second audit and writer replies"
   git show --stat
   ```

   If step 2 found nothing, leave `private-data/audit2` out of the `git add` line, since git refuses the whole line over a missing folder. The list `git show --stat` prints should name only files you meant to save. Then push.

   ```sh
   git push
   ```

5. **Check nothing is left.** `git status --short` and the `git log` line both print nothing when every change is committed and pushed.

   ```sh
   git status --short
   git fetch origin
   git log --oneline origin/study/circa-context..HEAD
   ```

6. **Make sure you can get every key again.** The keys file isn't in git. Have each key in a password manager, or plan to make a new one in that provider's console. The providers are OpenAI, Anthropic, Ollama, Sail Research, Google AI Studio and xAI, whichever of them you use.
7. **Copy Claude Code's notes if you want them.** Your global notes in `~/.claude/CLAUDE.md` and personal skills in `~/.claude/skills` sit outside this repository.
8. **Erase the old Mac.** Use System Settings, General, Transfer or Reset, Erase All Content and Settings. The keys file and the private workspace are ordinary files, so erasing is what removes them.

The rest of the old workspace stays behind on purpose. The Python environments, model weights, dataset copies and download caches are rebuilt below. The reproduction tables come back from the commands in [the reproduction notes](reproduction.md), the letter-score logs are already in `private-data/runs/local-letters`, and the scratch copies of the repository are older versions of this checkout.

## 1. The folder layout

```
~/subtext/
├── outputs/
│   └── subtext-bench/     the git checkout
└── work/                  the private workspace, never in git
```

The checkout and the workspace must sit two levels apart, because the code reaches the workspace as `../../work` from the checkout. The writer game and `writer_sync.py` keep replies at `../../work/human/writer.jsonl`, the saved commands read the emotion data from `../../work/cei`, and each runner writes its records in the folder beside itself in the workspace. Any base folder works in place of `~/subtext` as long as that shape holds.

Keep the base folder out of Desktop and Documents if iCloud syncs them, since the workspace holds raw model answers and your replies.

## 2. Install the tools

```sh
xcode-select --install
curl -LsSf https://astral.sh/uv/install.sh | sh
source $HOME/.local/bin/env
uv python install 3.12
python3.12 --version
```

The first line installs git. The second installs uv, and the `source` line lets this Terminal window find it without opening a new one. uv then installs Python 3.12 as `python3.12` in `~/.local/bin`. If `python3.12` still isn't found, run `uv python update-shell` and open a new Terminal window.

**Always type `python3.12`.** The Mac's own `python3` is version 3.9, and the test suite fails under it. Where a note in this repository says `python3`, type `python3.12` instead.

Install the GitHub CLI with `brew install gh`, or from its website if Homebrew isn't installed. Then sign in.

```sh
gh auth login
gh auth status
```

Choose GitHub.com and HTTPS, say yes when it offers to sign git in too, and finish in the browser. Git then pushes with the same sign-in. `gh auth status` should list `workflow` among the token scopes, which pushing a change to `.github/workflows` needs. If it doesn't, run `gh auth refresh -s workflow`.

Node 22 is optional. A few tests check the dashboard and writer game page scripts with Node and skip without it. The test run on GitHub covers them either way.

## 3. Clone the repository

```sh
mkdir -p ~/subtext/outputs ~/subtext/work
chmod 700 ~/subtext/work
cd ~/subtext/outputs
gh repo clone AbeerDas/subtext-bench -- --branch study/circa-context
cd subtext-bench
git status -sb
```

The last line should print `## study/circa-context...origin/study/circa-context`. The repository's default branch is `main`, which holds only the original pilot, so the `--branch` part matters.

## 4. Check the checkout offline

```sh
python3.12 check_project.py
python3.12 -B -m unittest
```

The project check confirms every local link resolves and the source index is current. Every test should pass, with the Inspect checks skipped until step 7 installs Inspect. Neither command needs data, keys or the network.

## 5. Download the public data again

The study reads three public datasets at exact versions. Circa and CSC Part 2 go in Downloads, where every saved command looks for them. CEI's five files go in the workspace.

```sh
curl -fL -o ~/Downloads/circa-data.tsv https://raw.githubusercontent.com/google-research-datasets/circa/eaeeea4bcfbe38d1a66aa4028b31e06a8c366c7f/circa-data.tsv
curl -fL -o ~/Downloads/data_part2.csv https://raw.githubusercontent.com/CoPsyN/CSC/3a57046acc10ddc82d9992f7f858b72e8f266ced/data_part2.csv
mkdir -p ../../work/cei
for name in deflection-misdirection mixed-signals passive-aggression sarcasm-irony strategic-politeness; do
  curl -fL -o ../../work/cei/data_$name.csv https://raw.githubusercontent.com/jon-chun/cei-tom-dataset-base/ef39daebccc0012cef7fc6970c96fbaac7808050/data/human-gold/data_$name.csv
done
shasum -a 256 ~/Downloads/circa-data.tsv ~/Downloads/data_part2.csv ../../work/cei/data_*.csv
```

The hashes should match this table. The Circa and CSC values are the ones in [the data card](data-card.md). The CEI values are pinned in [the case builder](../study_cases.py), which refuses any other file.

| File | SHA-256 |
| --- | --- |
| `circa-data.tsv` | `98454df6b716dd7ff5f83a3db298849f05414688e81c2ee21b8e5a548ed897aa` |
| `data_part2.csv` | `612f37785daf7968cfa7cb62302af51d22c2856bcce249477bd579bdfb8904d7` |
| `data_deflection-misdirection.csv` | `fd81867b7d73ccd515a57e823c0b009efb76f174278854fe7f06ede50fcc6eee` |
| `data_mixed-signals.csv` | `88458510d2824be6d968960fc321343d5e4c2ba30c2549db7b9c8876ee6a0911` |
| `data_passive-aggression.csv` | `ecf19d3f50e6cd867129f7bb096f9fb7edb899bec5164ea3cb176dba9d4b0028` |
| `data_sarcasm-irony.csv` | `366041db55f12bcd004a530e766fd12eea6840e4d6b1a34da0b9ed14e556b9f6` |
| `data_strategic-politeness.csv` | `76c270f9556e1b933394a5db48ec53f8ca87d538f24718cf12e789b86e13974b` |

Then check all seven files end to end.

```sh
python3.12 -B references.py ~/Downloads/circa-data.tsv ../../work/cei ~/Downloads/data_part2.csv | diff -q - results/references.json && echo "Yardsticks match the saved file."
```

This rebuilds the free reference forecasts from the downloads, writes nothing, and compares them with the saved copy, in about ten seconds. A wrong file stops it with "Input digest mismatch". If the hashes match and it still reports a difference, `references.py` changed after the saved file was built, which is a question about the code rather than the download.

## 6. Re-enter the provider keys

**Where keys live.** Keys sit in `~/Library/Application Support/EQ-Evals-local/keys.json`, in a folder only your account can open, and the scripts refuse to read it if that changes. The file is outside every checkout, so a key can't be committed by accident, and the ignore list also blocks `.env`, `*.key`, `credentials*` and `secrets*` files. The keys are stored as plain text, which is why the old Mac gets erased.

**Run these yourself in the Terminal app, not through Claude Code.** Each refuses to run without a real terminal, so the key you paste stays hidden. Never paste a key into a Claude conversation.

```sh
python3.12 runners/keys.py
python3.12 runners/add_key.py google
python3.12 runners/add_key.py xai
```

`keys.py` asks for four keys in turn, OpenAI, Anthropic, Ollama and Other. Other is Sail Research, which served DeepSeek in the pilot. Press Return to skip one or to keep a key already saved. `add_key.py` saves one Google AI Studio or xAI key and leaves the others alone.

To check the keys work, `python3.12 runners/access.py` lists up to 40 models each key can reach. For OpenAI it shows only the GPT-4.1 and GPT-5 mini and nano models, so GPT-4o or a newer GPT missing from its list is expected and doesn't mean the key lacks access. It contacts each provider but asks only for its model list, which costs nothing. It stops with an error at the first provider with no saved key, in the order OpenAI, Anthropic, Sail Research, Ollama and Google, and it doesn't check xAI.

A working key is not a reason to run anything. A paid round starts only with a budget, a ledger with a dollar ceiling and a stop file, as the working rhythm in [AGENTS.md](../AGENTS.md) sets out.

## 7. Optional environments

**Inspect**, for the optional Inspect tests and the scripted replay.

```sh
python3.12 -m venv ../../work/venv
../../work/venv/bin/python -m pip install -r requirements.txt
../../work/venv/bin/python -B -m unittest
../../work/venv/bin/python subtext_demo.py --inspect
../../work/venv/bin/inspect view
```

With Inspect installed, the Inspect checks run instead of skipping. The replay uses invented forecasts and Inspect's mock model, so it needs no key. Its log goes to `logs/` in the checkout, which git ignores.

**MLX**, for scoring local models by answer letter. It needs an Apple Silicon Mac. `requirements.txt` lists only Inspect, so these two versions come from the old Mac's environment, the one the letter runs used.

```sh
python3.12 -m venv ../../work/mlx
../../work/mlx/bin/python -m pip install mlx==0.32.5 mlx-lm==0.32.2
```

**Matplotlib**, only for `figure.py`, which redraws the confirmed-pair figure. This is the version the old Mac used.

```sh
python3.12 -m venv ../../work/plots
../../work/plots/bin/python -m pip install matplotlib==3.11.2
```

## 8. Optional local models

```sh
cp runners/get_model.py ../../work/
python3.12 ../../work/get_model.py gpt2
python3.12 ../../work/get_model.py mistral
```

GPT-2 is about 480 MB and Mistral 7B Instruct about 4 GB. The script saves each model in a folder beside itself, so it runs from the workspace copy. Run from `runners/` it would put the weights inside the checkout, and the ignore list doesn't cover weight files. It checks every file against the size and hash Hugging Face lists, and refuses if either model changed since the owner approved it. Both were still at their approved versions on 18 December 2026.

The Qwen3 letter runs used two more models, whose exact versions are in [the manifest](../study.toml). `get_model.py` doesn't list them, so fetching them again is a code change for a later session.

To check the MLX environment and a model together, score one Circa pair with GPT-2. It prints `1/1, 6 distinct prompts` and a time. Leave out `--plain` for Mistral, since only GPT-2 lacks a chat format.

```sh
../../work/mlx/bin/python -B local_probe.py pairs ~/Downloads/circa-data.tsv ../../work/gpt2 ../../work/probe-check.jsonl --first --plain
rm ../../work/probe-check.jsonl
```

## 9. Put the raw runs back in the workspace

This is needed only before re-scoring a saved run or resuming a paid one. Each runner and scorer reads and writes in a folder beside itself in the workspace, such as `../../work/round4`. A runner resumes from the answers and the spending ledger in that folder. Started without them, it would pay again for every answer already saved and count its dollar ceiling from zero.

```sh
cp -Rn private-data/runs/hosted private-data/runs/normalized private-data/runs/round2 private-data/runs/round3 private-data/runs/round4 private-data/runs/round5 ../../work/
cp -Rn private-data/validity private-data/audit private-data/audit2 ../../work/
cp -n runners/*.py ../../work/
```

The `-n` never overwrites a file already in the workspace. Run each copied script from the workspace with the checkout on `PYTHONPATH`, as the usage lines at the top of each script show.

## 10. The writer game

Restore the replies before the first sitting, so the game carries on from where it stopped.

```sh
python3.12 writer_sync.py restore
python3.12 writer_game.py
```

Open the whole address the game prints, including the key after the `#`. It serves on port 8770, loads nothing from the internet and saves only to `../../work/human/writer.jsonl`. The [writer game protocol](writer-game.md) explains the stances and labels.

After each sitting, save the replies into the repository and push them.

```sh
python3.12 writer_sync.py save
git add private-data/writer/writer.jsonl
git commit -m "Save writer replies"
git show --stat
git push
```

Neither direction ever drops a reply. If you play on the new Mac before restoring, `save` refuses, because the repository copy holds replies the new file lacks, and the two files then need merging by hand.

## 11. The dashboard

```sh
python3.12 dashboard.py
```

It serves at http://127.0.0.1:8765 and redraws within ten seconds of a new results file. It reads only the committed aggregates in `results/`. `python3.12 dashboard.py --build subtext-dashboard.html` writes one offline copy instead, which git ignores.

## 12. What private-data holds

The owner asked on 18 December 2026 for everything that existed only on the old Mac to be saved in this private repository. [Its own README](../private-data/README.md) is the full list.

| Folder | What it holds |
| --- | --- |
| `writer/writer.jsonl` | The owner's writer-game replies and self-labels |
| `runs/hosted`, `runs/round2`, `runs/round3`, `runs/round4`, `runs/round5`, `runs/normalized` | Every raw model answer from the pilot, the newer emotion models, the older models, the frontier check and the shuffled reruns of 18 December with their order and wording checks. Each record holds a prompt fingerprint and the model's reply, never the prompt or a dataset row |
| `runs/local-letters` | The local MLX letter scores for Qwen3, GPT-2 and Mistral |
| `runs/*/ledger`, `runs/hosted/reservations` | The spending ledgers |
| `audit`, `validity` | The earlier audits' analysis scripts and verified results |
| `audit2` | The second audit's findings, verdict write-up and checking scripts, once step 2 of the list before the old Mac goes saves them |
| `scripts` | Every script from the old private workspace |

On 18 December 2026 the owner chose to make this repository public, their own writer replies and the raw model answers included. Full-text copies of other people's papers and web pages, which the audit tools had saved, were removed first in commit `d6e27c1`, because they aren't ours to republish. An anonymised copy for peer review still starts from a fresh history without this folder, as T-072 in [the tickets](../TICKETS.md) plans.

## 13. Tests on GitHub

[The test workflow](../.github/workflows/tests.yml) runs `python3.12 check_project.py` and then `python3.12 -B -m unittest -v` on GitHub's Linux machines for every push and pull request. It uses no data and no keys. The project check fails on a broken local link or a source index left stale, so run `python3.12 check_project.py --write` after editing Markdown and commit `SOURCES.md` with it. The tests run on small invented fixtures, and the Inspect checks skip because Inspect isn't installed there. The latest results show with this command.

```sh
gh run list --branch study/circa-context --limit 5
```

The repository is public, so these runs don't use the account's paid GitHub Actions minutes. The suite itself takes seconds, and most of a run is setting up Python and Node.

## 14. The first Claude Code session

Start Claude Code from the checkout. `CLAUDE.md` pulls in `AGENTS.md`, so the working rhythm loads on its own.

```sh
cd ~/subtext/outputs/subtext-bench
claude
```

A first message that works.

> Read CONTEXT.md, TICKETS.md and docs/setup-new-machine.md. Check the checkout matches GitHub, run the project check and the tests, and confirm the public data, the writer replies and the raw runs are restored. Tell me what's missing before starting any ticket. No paid runs.

The commands that session should run first, in this order.

```sh
git status -sb
git fetch origin
git log --oneline HEAD..origin/study/circa-context
python3.12 check_project.py
python3.12 -B -m unittest
python3.12 -B references.py ~/Downloads/circa-data.tsv ../../work/cei ~/Downloads/data_part2.csv | diff -q - results/references.json && echo "Yardsticks match the saved file."
wc -l private-data/writer/writer.jsonl ../../work/human/writer.jsonl
gh run list --branch study/circa-context --limit 3
```

An empty `git log` means nothing on GitHub is missing locally. The two writer line counts match once the replies are restored. Claude never runs `keys.py` or `add_key.py` and never opens the keys folder. After these checks, [the current context](../CONTEXT.md) and [the tickets](../TICKETS.md) say what comes next.
