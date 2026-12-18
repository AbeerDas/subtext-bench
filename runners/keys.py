import getpass, json, os, sys, tempfile, warnings
from pathlib import Path
warnings.simplefilter("error", getpass.GetPassWarning)
if not sys.stdin.isatty():
    sys.exit("Run this directly in Terminal so input stays hidden.")
os.umask(0o077)
folder = Path.home() / "Library/Application Support/EQ-Evals-local"
folder.mkdir(mode=0o700, exist_ok=True)
if folder.is_symlink() or folder.stat().st_uid != os.getuid() or folder.stat().st_mode & 0o077:
    sys.exit("Private directory required.")
path = folder / "keys.json"
if path.is_symlink():
    sys.exit("Refusing symlink.")
keys = json.loads(path.read_text()) if path.exists() else {}
print("Paste ONE key per prompt and press Return. Return alone skips or keeps a saved key.")
print("Keys are hidden and saved locally in an owner-only plaintext file. No network calls.")
for name in ["OpenAI", "Anthropic", "Ollama", "Other"]:
    key = getpass.getpass(name + " key: ").strip()
    if not key:
        continue
    if not key.isascii() or not key.isprintable() or any(c.isspace() for c in key):
        sys.exit("Invalid input. Run again with just the key.")
    keys[name.lower()] = key
    with tempfile.NamedTemporaryFile(mode="w", dir=folder, delete=False) as tmp:
        json.dump(keys, tmp)
    os.replace(tmp.name, path)
    print(name, "saved.")
print("Done. Close Terminal when ready.")
