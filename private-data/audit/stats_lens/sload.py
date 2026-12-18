"""Load saved forecasts for every model and task. Aggregates only."""
import json, os, pickle
from pathlib import Path
import grade, external
from forecast_task import plan
from study_cases import cases

W = Path('/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work')
HOME = Path.home()
SRC = dict(pairs=HOME/'Downloads/circa-data.tsv', cei=W/'cei', csc=HOME/'Downloads/data_part2.csv',
           contrast=HOME/'Downloads/circa-data.tsv')
VIEWS = dict(pairs=['answer','qa','full'], cei=['answer','full'], csc=['answer','full'], contrast=['full'])
PILOT = ['openai','anthropic','sail','ollama']
NAMES = dict(openai='GPT-4.1 mini', anthropic='Haiku 4.5', sail='DeepSeek V4.1 Flash', ollama='Gemma 4 31B',
             astra='GPT-6.3 Astra', opus='Opus 5.5')
CACHE = Path(__file__).with_name('stats_cache.pkl')

def load():
    if CACHE.exists():
        return pickle.loads(CACHE.read_bytes())
    out = {}
    for task, src in SRC.items():
        rows = cases(task, src)
        inputs = plan(task, rows, VIEWS[task])
        preds = {}
        for p in PILOT:
            raw = external.import_responses(W/'normalized'/f'{p}-{task}.jsonl', inputs)
            preds[p] = grade.explicit(task, rows, raw, VIEWS[task])
        if task == 'cei':
            jobs = plan('cei', rows, ['full'])
            for name in ('astra','opus'):
                log = [json.loads(l) for l in (W/'round2'/f'{name}-cei.jsonl').open()]
                raw = {r['hash']: r['text'] for r in log if r['status']==200}
                assert set(raw) == set(jobs)
                preds[name] = grade.explicit('cei', rows, raw, ['full'])
        out[task] = dict(rows=rows, preds=preds)
    os.umask(0o077)
    CACHE.write_bytes(pickle.dumps(out))
    return out
