"""Local MLX diagnostic. No provider calls. Restricted letter scores are proxies, not votes."""
import argparse
import json
import os
import time
from pathlib import Path

from study_cases import TASKS, cases, stamp


def permutations(n):
    return (tuple(range(n)), tuple(reversed(range(n))))


def unpermute(prob, order):
    if sorted(order) != list(range(len(prob))):
        raise ValueError("Invalid label order")
    return [prob[order.index(i)] for i in range(len(prob))]


def predictor(folder, plain=False):
    """plain is for base models with no chat template, such as GPT-2. The prompt ends in
    "Answer:" and the letters are scored with their leading space, as the text would continue."""
    if not folder.is_dir() or not (folder / "model.safetensors").is_file():
        raise ValueError("Use a local, verified MLX model directory")
    os.environ["HF_HUB_OFFLINE"] = "1"
    import mlx.core as mx
    from mlx_lm import load
    model, tokenizer = load(str(folder.resolve()), tokenizer_config={"trust_remote_code": False})
    letters = [tokenizer.encode((" " if plain else "") + chr(65 + i), add_special_tokens=False) for i in range(8)]
    if any(len(ids) != 1 for ids in letters) or len({ids[0] for ids in letters}) != 8:
        raise ValueError("Each letter must be a distinct single token")

    def predict(prompt, n):
        if plain:
            tokens = tokenizer.encode(prompt + "\nAnswer:", add_special_tokens=False)
        else:
            tokens = tokenizer.apply_chat_template(
                [{"role": "user", "content": prompt}], add_generation_prompt=True,
                tokenize=True, enable_thinking=False, return_dict=False)
        logits = model(mx.array([tokens]))[0, -1, :].astype(mx.float32)
        idx = mx.array([v[0] for v in letters[:n]])
        allowed = logits[idx]
        return mx.softmax(allowed).tolist(), mx.softmax(logits)[idx].sum().item()
    return predict


def run(rows, predict, file):
    cache = {}
    start = time.monotonic()
    for step, row in enumerate(rows, 1):
        results = {}
        for view in row.views:
            outputs = []
            for order in permutations(len(row.options)):
                prompt = row.choice_text(view, order)
                key = stamp(prompt)
                if key not in cache:
                    cache[key] = predict(prompt, len(order))
                prob, mass = cache[key]
                outputs.append(dict(p=unpermute(prob, order), mass=mass, prompt=key))
            results[view] = outputs
        file.write(json.dumps(dict(id=row.key, results=results), allow_nan=False) + "\n")
        file.flush()
        if step % 50 == 0 or step in (1, len(rows)):
            print(f"{step}/{len(rows)}, {len(cache)} distinct prompts, "
                  f"{time.monotonic()-start:.1f}s", flush=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("task", choices=TASKS)
    cli.add_argument("source", type=Path)
    cli.add_argument("model", type=Path)
    cli.add_argument("output", type=Path)
    cli.add_argument("--first", action="store_true", help="Check a single row only")
    cli.add_argument("--plain", action="store_true", help="Base model without a chat template")
    args = cli.parse_args()
    rows = cases(args.task, args.source)
    predict = predictor(args.model, args.plain)
    os.umask(0o077)
    with args.output.open("x", encoding="utf-8") as f:
        run(rows[:1] if args.first else rows, predict, f)
