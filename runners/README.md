# Runners

These are the exact scripts that called the model providers and turned their saved answers into the results files. They were run from the private workspace beside this checkout, with this repository on `PYTHONPATH`. Keys stay in an owner-only file outside the repository and are never printed. Raw answers stay in the private workspace.

| Script | What it did |
| --- | --- |
| `service.py`, `batches.py`, `launch.py` | The first pilot's four hosted models |
| `second.py` | GPT-6.3 Astra and Claude Opus 5.5 on the emotion test |
| `older.py` | GPT-4o mini, GPT-4o and Claude Opus 4.5 on the pilot's settings |
| `frontier.py` | The frontier check with shuffled answer orders |
| `round2_aggregate.py`, `older_aggregate.py`, `frontier_aggregate.py` | Scored the saved answers into `results/runs` |
| `access.py`, `keys.py`, `add_key.py`, `get_model.py` | Provider access, hidden key entry and verified local model downloads |
