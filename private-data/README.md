# Private data

The owner asked on 18 December 2026 for everything that existed only on one laptop to be saved here, in this private repository. **Remove this whole folder before any public release or anonymised review copy.**

| Folder | What it holds |
| --- | --- |
| `writer/writer.jsonl` | The owner's writer-game replies and self-labels. Sync with `python3.12 writer_sync.py save` or `restore`. |
| `runs/hosted`, `runs/round2`, `runs/round3`, `runs/round4`, `runs/round5`, `runs/normalized` | Every raw model answer from the pilot, the newer emotion models, the older models, the frontier check and the shuffled reruns with their order and wording checks. Each record holds a prompt fingerprint and the model's reply, not the prompt or any dataset row. |
| `runs/local-letters` | The local MLX letter scores for Qwen3, GPT-2 and Mistral. |
| `runs/*/ledger`, `runs/hosted/reservations` | The spending ledgers. |
| `audit`, `validity` | The two audits' analysis scripts and verified results. |
| `scripts` | Every script from the private workspace, including the early Codex ones. |

The public datasets are not here. Re-download them with the hashes in [the data card](../docs/data-card.md). Provider keys are never stored anywhere in git.
