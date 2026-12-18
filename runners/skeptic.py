"""Ticket T-107. Two models from other families each try to refute the study's current claims.

W=... TSV=... CSC=... PYTHONPATH=../outputs/subtext-bench python3.12 skeptic.py BRIEF.md
The brief holds only aggregate numbers and method descriptions, never a dataset row, prompt or model answer.
Spend is reserved in the same $20 ledger as the shuffled reruns. Replies land in round5/skeptic/<model>.json.
"""
import json
import sys
import time
from pathlib import Path

from access import query
from lineup import ROOT, reserve

OUT = ROOT / "skeptic"
CAP = 16000
SKEPTICS = {
    "astra": dict(route="openai", model="gpt-6.3-astra", rates=(8, 40)),
    # Gemini's first try at high thinking spent all 16,000 tokens thinking and wrote nothing.
    "carbon": dict(route="google", model="gemini-4-carbon", rates=(4, 20), cap=32000, thinking="medium"),
}
ASK = """You are an independent methods reviewer from outside the model family that ran this analysis. A Claude model
designed the benchmark, ran it and wrote the claims below, and four Claude models are among those evaluated, so look
hard for self-serving framing as well as ordinary errors. For every numbered claim, try to refute it from the methods
and numbers given. Say whether it stands, is weakened or is refuted, why, and the cheapest concrete check that would
settle it. Then list anything important the study has not measured or has framed too strongly. Be specific and brief.
Return only a JSON object with keys "claims" (a list of objects with "id", "verdict" one of stands, weakened or
refuted, "why" and "check") and "missing" (a list of strings). No Markdown fences.

BRIEF
"""


def body(spec, text):
    if spec["route"] == "google":
        return f"/v1beta/models/{spec['model']}:generateContent", dict(
            contents=[dict(role="user", parts=[dict(text=text)])],
            generationConfig=dict(maxOutputTokens=spec.get("cap", CAP), thinkingConfig=dict(thinkingLevel=spec.get("thinking", "high"))))
    return "/v1/chat/completions", dict(model=spec["model"], messages=[dict(role="user", content=text)],
                                        max_completion_tokens=CAP, reasoning_effort="high", store=False)


def reply(spec, r):
    if spec["route"] == "google":
        parts = r["candidates"][0].get("content", {}).get("parts", [])
        u = r["usageMetadata"]
        return ("".join(p.get("text", "") for p in parts if not p.get("thought")), u["promptTokenCount"],
                u.get("candidatesTokenCount", 0) + u.get("thoughtsTokenCount", 0), r.get("modelVersion"))
    u = r["usage"]
    return r["choices"][0]["message"]["content"] or "", u["prompt_tokens"], u["completion_tokens"], r["model"]


def main(brief_path):
    OUT.mkdir(exist_ok=True)
    text = ASK + Path(brief_path).read_text("utf-8")
    for name, spec in SKEPTICS.items():
        target = OUT / f"{name}.json"
        if target.exists():
            print(name, "already answered")
            continue
        rate, out_rate = spec["rates"]
        ceiling = (len(text.encode()) * rate + spec.get("cap", CAP) * out_rate) * 1e-6
        reserve(f"skeptic-{name}", ceiling)
        start = time.time()
        addr, payload = body(spec, text)
        status, r = query(spec["route"], addr, payload, timeout=600)
        if status != 200:
            print(name, "failed", status, str(r.get("error", ""))[:200])
            continue
        answer, a, b, resolved = reply(spec, r)
        usd = (a * rate + b * out_rate) * 1e-6
        reserve(f"skeptic-{name}", usd - ceiling, settle=True)
        target.write_text(json.dumps(dict(model=resolved, seconds=round(time.time() - start), input=a, output=b,
                                          usd=usd, answer=answer), indent=1))
        print(name, resolved, round(usd, 3), "dollars")


if __name__ == "__main__":
    main(sys.argv[1])
