"""Run older hosted models on the unchanged pilot battery (prompt version 2, temperature 0, 128 tokens).

Same request shape as service.py for each provider. One record per attempt in round3/<name>-<task>-v2.jsonl.
A ledger stops the round at $15 of estimated spend, and a round3/STOP file halts new requests.

W=... TSV=... CSC=... PYTHONPATH=../outputs/subtext-bench python3.12 older.py smoke,pairs,cei,csc,contrast 4omini 4o opus45
"""
import fcntl
import hashlib
import json
import os
import sys
import time
from collections import Counter
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from pathlib import Path

from access import query
from external import build_plan
from forecast_task import parse

ROOT = Path(__file__).parent / "round3"
os.umask(0o077)
ROOT.mkdir(exist_ok=True)
CEILING_USD = 15
# name: (provider, model id, $ per million input tokens, $ per million output tokens)
SPECS = {
    "4omini": ("openai", "gpt-4o-mini-2024-07-18", 0.15, 0.60),
    "4o": ("openai", "gpt-4o-2024-08-06", 2.50, 10.00),
    "opus45": ("anthropic", "claude-opus-4-5-20251101", 5.00, 25.00),
}
SOURCES = dict(contrast=os.environ["TSV"], smoke=os.environ["TSV"], pairs=os.environ["TSV"],
               cei=os.environ["W"] + "/cei", csc=os.environ["CSC"])
LIMIT = 128


def reserve(label, amount, settle=False):
    with (ROOT / "ledger").open("a+") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        f.seek(0)
        if not settle and (sum(float(line.split()[0]) for line in f) + amount > CEILING_USD or (ROOT / "STOP").exists()):
            raise RuntimeError("Budget or stop flag")
        f.write(f"{amount:.9f} {time.time()} {label}\n")
        f.flush()


def call(name, prompt):
    provider, model, rate, out_rate = SPECS[name]
    assert len(prompt.encode()) < 3000
    req = dict(model=model, messages=[dict(role="user", content=prompt)], temperature=0, max_tokens=LIMIT)
    addr = "/v1/chat/completions"
    if provider == "openai":
        req.update(store=False)
    if provider == "anthropic":
        addr = "/v1/messages"
    ceiling = ((len(prompt.encode()) + 300) * rate + LIMIT * out_rate) * 1e-6
    label = name + "-" + hashlib.sha256(prompt.encode()).hexdigest()
    reserve(label, ceiling)
    start = time.time()
    status, r = query(provider, addr, req)
    entry = dict(provider=provider, model=model, started=start, elapsed=time.time() - start, status=status,
                 input_sha=hashlib.sha256(prompt.encode()).hexdigest(),
                 request_sha=hashlib.sha256(json.dumps(req, sort_keys=True).encode()).hexdigest())
    if status != 200:
        reserve(label, -ceiling, settle=True)
        return entry
    try:
        if provider == "openai":
            c = r["choices"][0]
            text, end = c["message"]["content"], c["finish_reason"]
            a, b = r["usage"]["prompt_tokens"], r["usage"]["completion_tokens"]
            entry.update(fingerprint=r.get("system_fingerprint"), refusal=c["message"].get("refusal"))
        else:
            text = "".join(x["text"] for x in r["content"] if x["type"] == "text")
            end = r["stop_reason"]
            a, b = r["usage"]["input_tokens"], r["usage"]["output_tokens"]
        if type(a) != int or type(b) != int or not 0 < a < 4000 or not 0 <= b <= 500:
            raise ValueError("Unexpected usage")
        usd = (a * rate + b * out_rate) * 1e-6
        # A reply stopped by the token cap is a harness failure, reported apart from invalid answers.
        entry.update(text=text or "", input=a, output=b, resolved=r["model"], finish=end, usd=usd,
                     response_id=r.get("id"), cut=end in ("length", "max_tokens"),
                     utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(start)))
        reserve(label, usd - ceiling, settle=True)
    except (KeyError, TypeError, IndexError, ValueError):
        entry.update(status=-1)
    return entry


def evaluate(name, task, plans):
    jobs, size = plans[task]
    path = ROOT / f"{name}-{task}-v2.jsonl"
    with path.open("a+") as f:
        fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        f.seek(0)
        old = [json.loads(s) for s in f]
        if any(r["hash"] not in jobs or r["model"] != SPECS[name][1] for r in old):
            raise RuntimeError("Existing records do not match this plan")
        done = {r["hash"] for r in old if r["status"] == 200}
        fails = Counter(r["hash"] for r in old if r["status"] != 200)
        todo = [k for k in jobs if k not in done]
        invalid = sum(parse(r["text"], size) is None for r in old if r["status"] == 200)
        pending, next_start, wait_until, halt = {}, 0, 0, False
        with ThreadPoolExecutor(max_workers=2) as pool:
            while todo or pending:
                if (ROOT / "STOP").exists():
                    halt = True
                if not halt and todo and len(pending) < 2 and time.monotonic() >= max(next_start, wait_until):
                    key = todo.pop(0)
                    pending[pool.submit(call, name, jobs[key])] = key
                    next_start = time.monotonic() + 0.45
                if not pending:
                    if halt:
                        break
                    time.sleep(0.05)
                    continue
                for fut in wait(pending, timeout=0.08, return_when=FIRST_COMPLETED)[0]:
                    key = pending.pop(fut)
                    r = fut.result()
                    r["hash"] = key
                    f.write(json.dumps(r) + "\n")
                    f.flush()
                    if r["status"] != 200:
                        fails[key] += 1
                        print(task, name, len(done), "transport", r["status"], fails[key], flush=True)
                        if r["status"] in (0, 408, 429, 500, 502, 503, 504, 529) and fails[key] < 3 and sum(fails.values()) <= 22:
                            todo.append(key)
                            wait_until = time.monotonic() + (10 if r["status"] == 429 else 2) * fails[key]
                        else:
                            halt = True
                    else:
                        done.add(key)
                        invalid += parse(r["text"], size) is None
                        if len(done) % 100 == 0 or len(done) in (1, len(jobs)):
                            print(task, name, len(done), len(jobs), "invalid", invalid, r["finish"], r["input"], r["output"], flush=True)
                        if len(done) >= 20 and invalid > len(done) * 0.5:
                            print(task, name, "stopping, more than half invalid", flush=True)
                            halt = True
        return len(done) == len(jobs)


if __name__ == "__main__":
    plans = {t: build_plan(t, SOURCES[t]) for t in sys.argv[1].split(",")}

    def run(name):
        for task in plans:
            if not evaluate(name, task, plans):
                print(name, "paused at", task, flush=True)
                return

    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(run, sys.argv[2:]))
