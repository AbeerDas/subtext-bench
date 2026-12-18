"""Frontier check. Four frontier models plus one pilot anchor on the Circa pairs and challenge rows, full view,
with balanced answer orders from answer_order.py. One record per attempt in round4/<name>-<task>.jsonl.
A ledger stops the round at $15 of estimated spend, and a round4/STOP file halts new requests.

W=... TSV=... PYTHONPATH=../outputs/subtext-bench python3.12 frontier.py pairs,contrast 20 astra opus55 carbon fable52 haiku45
The number is how many prompts per task to run, so 20 is the trial and 0 means all.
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

import answer_order
from access import query
from study_cases import cases, stamp

ROOT = Path(__file__).parent / "round4"
os.umask(0o077)
ROOT.mkdir(exist_ok=True)
CEILING_USD = 15
SPECS = {
    "astra": dict(route="openai", model="gpt-6.3-astra", rates=(8, 40), cap=4096, timeout=180,
                  settings="Reasoning effort low, up to 4,096 output tokens, provider default sampling"),
    "opus55": dict(route="anthropic", model="claude-opus-5-5", rates=(4, 20), cap=4096, timeout=180,
                   settings="Effort low, thinking always on, up to 4,096 output tokens, provider default sampling"),
    "fable52": dict(route="anthropic", model="claude-fable-5-2", rates=(10, 50), cap=4096, timeout=240,
                    settings="Effort low, thinking always on, up to 4,096 output tokens, provider default sampling. "
                             "Price assumed equal to Claude Fable 5.1"),
    "carbon": dict(route="google", model="gemini-4-carbon", rates=(4, 20), cap=4096, timeout=180,
                   settings="Thinking level low, its lowest, up to 4,096 output tokens, temperature not sent"),
    "haiku45": dict(route="anthropic", model="claude-haiku-4-5-20251001", rates=(1, 5), cap=128, timeout=40,
                    settings="Pilot settings. Thinking off, temperature 0, 128 output tokens"),
}


def reserve(label, amount, settle=False):
    with (ROOT / "ledger").open("a+") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        f.seek(0)
        if not settle and (sum(float(line.split()[0]) for line in f) + amount > CEILING_USD or (ROOT / "STOP").exists()):
            raise RuntimeError("Budget or stop flag")
        f.write(f"{amount:.9f} {time.time()} {label}\n")
        f.flush()


def request(name, text):
    spec = SPECS[name]
    msgs = [dict(role="user", content=text)]
    if spec["route"] == "openai":
        return "/v1/chat/completions", dict(model=spec["model"], messages=msgs, store=False,
                                            max_completion_tokens=spec["cap"], reasoning_effort="low")
    if spec["route"] == "anthropic":
        body = dict(model=spec["model"], messages=msgs, max_tokens=spec["cap"])
        if name == "haiku45":
            body.update(temperature=0)
        else:
            body.update(output_config={"effort": "low"})
        return "/v1/messages", body
    return f"/v1beta/models/{spec['model']}:generateContent", dict(
        contents=[dict(role="user", parts=[dict(text=text)])],
        generationConfig=dict(maxOutputTokens=spec["cap"], thinkingConfig=dict(thinkingLevel="low")))


def read(route, r):
    """Reply text, stop reason, input, visible output, reasoning tokens, resolved model and response id."""
    if route == "openai":
        c = r["choices"][0]
        u = r["usage"]
        hidden = (u.get("completion_tokens_details") or {}).get("reasoning_tokens", 0)
        return c["message"]["content"] or "", c["finish_reason"], u["prompt_tokens"], u["completion_tokens"] - hidden, hidden, r["model"], r.get("id")
    if route == "anthropic":
        text = "".join(x["text"] for x in r["content"] if x["type"] == "text")
        u = r["usage"]
        return text, r["stop_reason"], u["input_tokens"], u["output_tokens"], 0, r["model"], r.get("id")
    cand = r["candidates"][0]
    text = "".join(p.get("text", "") for p in cand.get("content", {}).get("parts", []) if not p.get("thought"))
    u = r["usageMetadata"]
    return (text, cand.get("finishReason"), u["promptTokenCount"], u.get("candidatesTokenCount", 0),
            u.get("thoughtsTokenCount", 0), r.get("modelVersion"), r.get("responseId"))


def call(name, text, order):
    spec = SPECS[name]
    rate, out_rate = spec["rates"]
    addr, body = request(name, text)
    label = name + "-" + stamp(text)
    ceiling = ((len(text.encode()) + 300) * rate + spec["cap"] * out_rate) * 1e-6
    reserve(label, ceiling)
    start = time.time()
    status, r = query(spec["route"], addr, body, timeout=spec["timeout"])
    entry = dict(hash=stamp(text), model=spec["model"], order=list(order), status=status, started=start,
                 elapsed=time.time() - start, utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(start)),
                 request_sha=hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest())
    if status != 200:
        reserve(label, -ceiling, settle=True)
        entry.update(error=str(r.get("error", ""))[:300])
        return entry
    try:
        text_out, finish, a, b, hidden, resolved, rid = read(spec["route"], r)
        usd = (a * rate + (b + hidden) * out_rate) * 1e-6
        entry.update(text=text_out, finish=finish, input=a, output=b, reasoning=hidden, resolved=resolved,
                     response_id=rid, usd=usd, cut=str(finish).lower() in ("length", "max_tokens"))
        reserve(label, usd - ceiling, settle=True)
    except (KeyError, TypeError, IndexError) as error:
        entry.update(status=-1, error=type(error).__name__)
    return entry


def jobs_for(task):
    rows = cases(task, os.environ["TSV"])
    assigned = answer_order.assign(task, rows)
    jobs = {}
    for row in rows:
        text = answer_order.ordered_prompt(task, row, "full", assigned[row.key])
        jobs.setdefault(stamp(text), (text, assigned[row.key]))
    return dict(sorted(jobs.items()))


def evaluate(name, task, jobs, limit):
    path = ROOT / f"{name}-{task}.jsonl"
    with path.open("a+") as f:
        fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        f.seek(0)
        old = [json.loads(s) for s in f]
        if any(r["hash"] not in jobs or r["model"] != SPECS[name]["model"] for r in old):
            raise RuntimeError("Existing records do not match this plan")
        done = {r["hash"] for r in old if r["status"] == 200}
        fails = Counter(r["hash"] for r in old if r["status"] != 200)
        todo = [k for k in list(jobs)[:limit or None] if k not in done]
        invalid = sum(answer_order.decode(r["text"], r["order"]) is None for r in old if r["status"] == 200)
        workers = 3
        pending, next_start, wait_until, halt = {}, 0, 0, False
        with ThreadPoolExecutor(max_workers=workers) as pool:
            while todo or pending:
                if (ROOT / "STOP").exists():
                    halt = True
                if not halt and todo and len(pending) < workers and time.monotonic() >= max(next_start, wait_until):
                    key = todo.pop(0)
                    pending[pool.submit(call, name, *jobs[key])] = key
                    next_start = time.monotonic() + 0.45
                if not pending:
                    if halt:
                        break
                    time.sleep(0.05)
                    continue
                for fut in wait(pending, timeout=0.08, return_when=FIRST_COMPLETED)[0]:
                    key = pending.pop(fut)
                    r = fut.result()
                    f.write(json.dumps(r) + "\n")
                    f.flush()
                    if r["status"] != 200:
                        fails[key] += 1
                        print(task, name, len(done), "failed", r["status"], r.get("error", "")[:160], flush=True)
                        if r["status"] in (0, 408, 429, 500, 502, 503, 504, 529) and fails[key] < 3 and sum(fails.values()) <= 15:
                            todo.append(key)
                            wait_until = time.monotonic() + (15 if r["status"] == 429 else 3) * fails[key]
                        else:
                            halt = True
                    else:
                        done.add(key)
                        invalid += answer_order.decode(r["text"], r["order"]) is None
                        if len(done) % 50 == 0 or len(done) in (1, 5, 10, 20):
                            print(task, name, len(done), "invalid", invalid, r["finish"], r["input"], r["output"], r["reasoning"],
                                  round(r["usd"], 5), round(r["elapsed"], 1), flush=True)
                        if len(done) >= 10 and invalid > len(done) * 0.4:
                            print(task, name, "stopping, too many unusable answers", flush=True)
                            halt = True
        return not halt


if __name__ == "__main__":
    tasks, limit, names = sys.argv[1].split(","), int(sys.argv[2]), sys.argv[3:]
    plans = {t: jobs_for(t) for t in tasks}

    def run(name):
        for task in tasks:
            if not evaluate(name, task, plans[task], limit):
                print(name, "stopped at", task, flush=True)
                return

    with ThreadPoolExecutor(max_workers=len(names)) as pool:
        list(pool.map(run, names))
