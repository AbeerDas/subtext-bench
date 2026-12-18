# Private data

The owner asked on 18 December 2026 for everything that existed only on one laptop to be saved here. On 18 December 2026 the owner chose to make this repository public, their own writer replies and the raw model answers included. Full-text copies of other people's papers and web pages, which the audit tools had saved, were removed first in commit `d6e27c1`, because they aren't ours to republish. A copy for anonymous peer review still leaves this folder out.

| Folder | What it holds |
| --- | --- |
| `writer/writer.jsonl` | The owner's writer-game replies and self-labels. Sync with `python3.12 writer_sync.py save` or `restore`. |
| `runs/hosted`, `runs/round2`, `runs/round3`, `runs/round4`, `runs/round5`, `runs/normalized` | Every raw model answer from the pilot, the newer emotion models, the older models, the frontier check and the shuffled reruns with their order and wording checks. Each record holds a prompt fingerprint and the model's reply, not the prompt or any dataset row. |
| `runs/local-letters` | The local MLX letter scores for Qwen3, GPT-2 and Mistral. |
| `runs/*/ledger`, `runs/hosted/reservations` | The spending ledgers. |
| `audit`, `validity` | The two audits' analysis scripts and verified results. |
| `scripts` | Every script from the private workspace, including the early Codex ones. |
| `audit2` | The second audit's scripts and full verified result, `audit2_result.json`, which the paper draft's lead-number intervals come from. |
| `scratch-2026-12-18` | Working notes from 18 December's checks, kept so nothing lives only on the old laptop. Copies of published papers and web pages were left out. |

The public datasets are not here. Re-download them with the hashes in [the data card](../docs/data-card.md). Provider keys are never stored anywhere in git.
