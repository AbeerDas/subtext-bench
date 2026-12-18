"""Shuffled reruns and order checks for every model tested so far. Rules in docs/followup-protocol.md,
"Shuffled reruns and order checks, fixed before running". One record per attempt in round5/<model>-<task>-<arm>.jsonl.
A ledger stops the round at $20 of estimated spend, and a round5/STOP file halts new requests.

W=... TSV=... CSC=... PYTHONPATH=../outputs/subtext-bench python3.12 lineup.py ARM TASKS LIMIT MODEL [MODEL ...]
ARM is main, main2, repeat, repeat2, reverse, fixed, listener or listener-shuffled. main2 is a second draw of main. TASKS is a comma list. LIMIT is prompts per task, 0 for all.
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
import emotion_design
import order_subset
from access import query
from forecast_task import prompt
from study_cases import cases, stamp

ROOT = Path(__file__).parent / "round5"
os.umask(0o077)
ROOT.mkdir(exist_ok=True)
# The owner lifted the $100 cap on 18 December. The stop rose to $40 for T-112, $100 for the settings bridge and $200
# for the rest of the lineup.
CEILING_USD = 200
PILOT = "Pilot settings. Thinking off, temperature 0, 128 output tokens"
LOW = "Lowest thinking setting, provider default sampling, up to 4,096 output tokens"
POLICY = "Thinking off, provider default sampling, up to 4,096 output tokens"
NONE = "Reasoning effort none, provider default sampling, up to 4,096 output tokens"
THINK = "Extended thinking with a 1,024-token budget, provider default sampling, up to 4,096 output tokens"
SPECS = {
    "gpt41mini": dict(route="openai", model="gpt-4.1-mini-2025-04-14", rates=(.40, 1.60), cap=128, timeout=40, mode="pilot", settings=PILOT),
    "haiku45": dict(route="anthropic", model="claude-haiku-4-5-20251001", rates=(1, 5), cap=128, timeout=40, mode="pilot", settings=PILOT),
    "deepseek": dict(route="sail", model="deepseek-ai/DeepSeek-V4.1-Flash-1214", rates=(.09, .30), cap=128, timeout=60, mode="pilot", settings=PILOT),
    "gemma": dict(route="ollama", model="gemma4:31b", rates=(.14, .40), cap=128, timeout=60, mode="pilot", settings=PILOT),
    "4omini": dict(route="openai", model="gpt-4o-mini-2024-07-18", rates=(.15, .60), cap=128, timeout=40, mode="pilot", settings=PILOT),
    "4o": dict(route="openai", model="gpt-4o-2024-08-06", rates=(2.5, 10), cap=128, timeout=40, mode="pilot", settings=PILOT),
    "opus45": dict(route="anthropic", model="claude-opus-4-5-20251101", rates=(5, 25), cap=128, timeout=60, mode="pilot", settings=PILOT),
    "astra": dict(route="openai", model="gpt-6.3-astra", rates=(8, 40), cap=4096, timeout=180, mode="low", settings=LOW),
    "opus55": dict(route="anthropic", model="claude-opus-5-5", rates=(4, 20), cap=4096, timeout=180, mode="low", settings=LOW),
    "carbon": dict(route="google", model="gemini-4-carbon", rates=(4, 20), cap=4096, timeout=180, mode="low", settings=LOW),
    "fable52": dict(route="anthropic", model="claude-fable-5-2", rates=(8, 40), cap=4096, timeout=240, mode="low",
                    settings=LOW),
    # The settings bridge, gate G8. Policy is thinking off at default sampling, thinking is a 1,024-token budget.
    "opus45-policy": dict(route="anthropic", model="claude-opus-4-5-20251101", rates=(5, 25), cap=4096, timeout=120,
                          mode="policy", settings=POLICY),
    "opus45-think": dict(route="anthropic", model="claude-opus-4-5-20251101", rates=(5, 25), cap=4096, timeout=240,
                         mode="think", settings=THINK),
    "haiku45-policy": dict(route="anthropic", model="claude-haiku-4-5-20251001", rates=(1, 5), cap=4096, timeout=120,
                           mode="policy", settings=POLICY),
    "haiku45-think": dict(route="anthropic", model="claude-haiku-4-5-20251001", rates=(1, 5), cap=4096, timeout=240,
                          mode="think", settings=THINK),
    # The rest of the draft lineup. Where price lists disagree, the higher listed rate.
    "sol62": dict(route="openai", model="gpt-6.2-sol", rates=(2, 10), cap=4096, timeout=180, mode="low", settings=LOW),
    "luna6": dict(route="openai", model="gpt-6-luna", rates=(.2, 1), cap=4096, timeout=120, mode="none", settings=NONE),
    "sonnet55": dict(route="anthropic", model="claude-sonnet-5-5", rates=(2, 10), cap=4096, timeout=180, mode="low", settings=LOW),
    "haiku55": dict(route="anthropic", model="claude-haiku-5-5", rates=(.1, .5), cap=4096, timeout=120, mode="policy", workers=4,
                    settings=POLICY),
    "hydrogen": dict(route="google", model="gemini-4-hydrogen", rates=(1.5, 7.5), cap=4096, timeout=180, mode="low", settings=LOW),
    "kimi31": dict(route="sail", model="moonshotai/Kimi-K3.1-Pro", rates=(1.5, 10), cap=4096, timeout=180, mode="none", settings=NONE),
    "qwen36": dict(route="sail", model="Qwen/Qwen3.6-35B-A3B", rates=(.5, 2), cap=4096, timeout=600, mode="none",
                   extra={"service_tier": "flex"}, settings=NONE + ". Sail's flex tier, the only one it serves"),
    "glm53flash": dict(route="sail", model="zai-org/GLM-5.3-Flash", rates=(.5, 2), cap=4096, timeout=120, mode="none",
                       extra={"reasoning_effort": "minimal"},
                       settings="Reasoning effort minimal, the lowest it accepts, provider default sampling, up to 4,096 output tokens"),
    "glm54": dict(route="ollama", model="glm-5.4", rates=(1.4, 4.4), cap=4096, timeout=180, mode="none", settings=POLICY),
    # These two write long reasoning around each answer, so they get more requests in flight.
    "mistral4": dict(route="ollama", model="mistral-large-4", rates=(.7, 2.1), cap=4096, timeout=240, mode="none", workers=4,
                     settings=POLICY),
    "muse": dict(route="ollama", model="muse-spark-open", rates=(1.25, 4.25), cap=4096, timeout=240, mode="none", workers=4,
                 settings=POLICY),
}
SOURCES = dict(pairs=os.environ["TSV"], contrast=os.environ["TSV"], cei=os.environ["W"] + "/cei", csc=os.environ["CSC"])


def reserve(label, amount, settle=False):
    with (ROOT / "ledger").open("a+") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        f.seek(0)
        if not settle and (sum(float(line.split()[0]) for line in f) + amount > CEILING_USD or (ROOT / "STOP").exists()):
            raise RuntimeError("Budget or stop flag")
        f.write(f"{amount:.9f} {time.time()} {label}\n")
        f.flush()


def request(name, text):
    s = SPECS[name]
    msgs = [dict(role="user", content=text)]
    if s["route"] == "google":
        return f"/v1beta/models/{s['model']}:generateContent", dict(
            contents=[dict(role="user", parts=[dict(text=text)])],
            generationConfig=dict(maxOutputTokens=s["cap"], thinkingConfig=dict(thinkingLevel="low")))
    if s["route"] == "ollama":
        options = dict(num_predict=s["cap"], **({"temperature": 0} if s["mode"] == "pilot" else {}))
        return "/api/chat", dict(model=s["model"], messages=msgs, stream=False, think=False, options=options)
    if s["route"] == "anthropic":
        body = dict(model=s["model"], messages=msgs, max_tokens=s["cap"])
        if s["mode"] == "pilot":
            body.update(temperature=0)
        elif s["mode"] == "think":
            body.update(thinking={"type": "enabled", "budget_tokens": 1024})
        elif s["mode"] == "low":
            body.update(output_config={"effort": "low"})
        return "/v1/messages", body
    body = dict(model=s["model"], messages=msgs)
    if s["mode"] == "low":
        body.update(max_completion_tokens=s["cap"], reasoning_effort="low")
    elif s["mode"] == "none" and s["route"] == "openai":
        body.update(max_completion_tokens=s["cap"], reasoning_effort="none")
    elif s["mode"] == "none":
        body.update(max_tokens=s["cap"])
    else:
        body.update(temperature=0, max_tokens=s["cap"])
    if s["route"] == "openai":
        body.update(store=False)
    if s["route"] == "sail":
        body.update(reasoning_effort="none")
    # A model that refuses its listed setting in the trial carries the next lowest it accepts here.
    body.update(s.get("extra", {}))
    return "/v1/chat/completions", body


def read(route, r):
    """Reply text, stop reason, input, visible output, hidden reasoning tokens, resolved model and response id."""
    if route in ("openai", "sail"):
        c, u = r["choices"][0], r["usage"]
        hidden = (u.get("completion_tokens_details") or {}).get("reasoning_tokens", 0) or 0
        return c["message"]["content"] or "", c["finish_reason"], u["prompt_tokens"], u["completion_tokens"] - hidden, hidden, r["model"], r.get("id")
    if route == "anthropic":
        u = r["usage"]
        return "".join(x["text"] for x in r["content"] if x["type"] == "text"), r["stop_reason"], u["input_tokens"], u["output_tokens"], 0, r["model"], r.get("id")
    if route == "ollama":
        return r["message"]["content"] or "", r.get("done_reason"), r["prompt_eval_count"], r["eval_count"], 0, r["model"], None
    cand, u = r["candidates"][0], r["usageMetadata"]
    text = "".join(p.get("text", "") for p in cand.get("content", {}).get("parts", []) if not p.get("thought"))
    return text, cand.get("finishReason"), u["promptTokenCount"], u.get("candidatesTokenCount", 0), u.get("thoughtsTokenCount", 0), r.get("modelVersion"), r.get("responseId")


def call(name, text, order, arm):
    s = SPECS[name]
    rate, out_rate = s["rates"]
    addr, body = request(name, text)
    label = f"{name}-{arm}-{stamp(text)}"
    ceiling = ((len(text.encode()) + 300) * rate + s["cap"] * out_rate) * 1e-6
    reserve(label, ceiling)
    start = time.time()
    status, r = query(s["route"], addr, body, timeout=s["timeout"])
    entry = dict(hash=stamp(text), model=s["model"], arm=arm, order=list(order), status=status, started=start,
                 elapsed=time.time() - start, utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(start)),
                 request_sha=hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest())
    if status != 200:
        # A failed call keeps its reservation, since a timeout may still have been billed.
        entry.update(error=str(r.get("error", ""))[:300])
        return entry
    try:
        out, finish, a, b, hidden, resolved, rid = read(s["route"], r)
        usd = (a * rate + (b + hidden) * out_rate) * 1e-6
        entry.update(text=out, finish=finish, input=a, output=b, reasoning=hidden, resolved=resolved, response_id=rid,
                     usd=usd, cut=str(finish).lower() in ("length", "max_tokens"))
        reserve(label, usd - ceiling, settle=True)
    except (KeyError, TypeError, IndexError) as error:
        entry.update(status=-1, error=type(error).__name__)
    return entry


def jobs_for(task, arm):
    """Prompt fingerprint to (prompt, order) for one task and arm."""
    rows = cases(task, SOURCES[task])
    jobs = {}
    if arm in ("main", "main2"):
        assigned = answer_order.assign(task, rows)
        for row in rows:
            text = answer_order.ordered_prompt(task, row, "full", assigned[row.key])
            jobs.setdefault(stamp(text), (text, assigned[row.key]))
    elif arm in ("repeat", "repeat2", "reverse"):
        # repeat2 asks the repeat arm's identical prompts again, saved to its own file.
        n = len(rows[0].options)
        order = order_subset.reversed_order(n) if arm == "reverse" else tuple(range(n))
        for row in order_subset.subset(task, rows):
            text = order_subset.arm_prompt(task, row, "reverse" if arm == "reverse" else "repeat")
            jobs.setdefault(stamp(text), (text, order))
    elif arm == "fixed" and task in ("pairs", "contrast"):
        for row in rows:
            text = prompt(task, row, "full")
            jobs.setdefault(stamp(text), (text, tuple(range(len(row.options)))))
    elif arm == "listener-shuffled" and task == "cei":
        # The morning's shuffled prompts with only the person asked about changed, so each pairs with its speaker twin.
        assigned = answer_order.assign(task, rows)
        for row in rows:
            base = answer_order.ordered_prompt(task, row, "full", assigned[row.key])
            if base.count("to the speaker?") != 1:
                raise ValueError("Expected the speaker named once in the instruction")
            text = base.replace("to the speaker?", "to the listener?")
            jobs.setdefault(stamp(text), (text, assigned[row.key]))
    elif arm == "listener" and task == "cei":
        for row in rows:
            text = emotion_design.control_prompt(row, "listener")
            jobs.setdefault(stamp(text), (text, tuple(range(len(row.options)))))
    else:
        raise ValueError("Unknown arm for this task")
    return dict(sorted(jobs.items()))


def evaluate(name, task, arm, jobs, limit):
    path = ROOT / f"{name}-{task}-{arm}.jsonl"
    with path.open("a+") as f:
        fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        f.seek(0)
        old = [json.loads(s) for s in f]
        if any(r["hash"] not in jobs or r["model"] != SPECS[name]["model"] for r in old):
            raise RuntimeError("Existing records do not match this plan")
        done = {r["hash"] for r in old if r["status"] == 200 and not r.get("cut")}
        fails = Counter(r["hash"] for r in old if r["status"] != 200 or r.get("cut"))
        todo = [k for k in list(jobs)[:limit or None] if k not in done]
        invalid = sum(answer_order.decode(r["text"], r["order"]) is None for r in old if r["status"] == 200 and not r.get("cut"))
        workers = SPECS[name].get("workers") or (3 if SPECS[name]["route"] in ("openai", "anthropic", "google") else 2)
        pending, next_start, wait_until, halt = {}, 0, 0, False
        with ThreadPoolExecutor(max_workers=workers) as pool:
            while todo or pending:
                if (ROOT / "STOP").exists():
                    halt = True
                if not halt and todo and len(pending) < workers and time.monotonic() >= max(next_start, wait_until):
                    key = todo.pop(0)
                    pending[pool.submit(call, name, *jobs[key], arm)] = key
                    next_start = time.monotonic() + 0.45
                if not pending:
                    if halt:
                        break
                    time.sleep(0.05)
                    continue
                for fut in wait(pending, timeout=0.08, return_when=FIRST_COMPLETED)[0]:
                    key = pending.pop(fut)
                    try:
                        r = fut.result()
                    except RuntimeError as error:
                        print(task, name, arm, "stopped:", error, flush=True)
                        halt = True
                        continue
                    f.write(json.dumps(r) + "\n")
                    f.flush()
                    retry = r["status"] in (0, 408, 429, 500, 502, 503, 504, 529) or r.get("cut")
                    if r["status"] != 200 or r.get("cut"):
                        fails[key] += 1
                        print(task, name, arm, len(done), "failed", r["status"], "cut" if r.get("cut") else "", r.get("error", "")[:120], flush=True)
                        if retry and fails[key] < 3 and sum(fails.values()) <= 20:
                            todo.append(key)
                            wait_until = time.monotonic() + (15 if r["status"] == 429 else 3) * fails[key]
                        else:
                            halt = True
                    else:
                        done.add(key)
                        invalid += answer_order.decode(r["text"], r["order"]) is None
                        if len(done) % 100 == 0 or len(done) in (1, len(jobs)):
                            print(task, name, arm, len(done), len(jobs), "invalid", invalid, r["finish"], r["input"], r["output"], r["reasoning"], round(r["usd"], 5), flush=True)
                        if len(done) >= 20 and invalid > len(done) * float(os.environ.get("INVALID_STOP", ".4")):
                            print(task, name, arm, "stopping, too many unusable answers", flush=True)
                            halt = True
        return not halt


if __name__ == "__main__":
    arm, tasks, limit, names = sys.argv[1], sys.argv[2].split(","), int(sys.argv[3]), sys.argv[4:]
    plans = {t: jobs_for(t, arm) for t in tasks}

    def run(name):
        for task in tasks:
            if not evaluate(name, task, arm, plans[task], limit):
                print(name, "stopped at", task, arm, flush=True)
                return

    with ThreadPoolExecutor(max_workers=len(names)) as pool:
        list(pool.map(run, names))
