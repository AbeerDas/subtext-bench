"""Save one provider key with hidden input. Keeps every other saved key. No network calls."""
import getpass
import json
import os
import sys
import tempfile
import warnings
from pathlib import Path

PROVIDERS = {"google": "Google AI Studio (Gemini)", "xai": "xAI (Grok)"}

warnings.simplefilter("error", getpass.GetPassWarning)
if len(sys.argv) != 2 or sys.argv[1] not in PROVIDERS:
    sys.exit("Usage: add_key.py " + "|".join(PROVIDERS))
if not sys.stdin.isatty():
    sys.exit("Run this directly in Terminal so input stays hidden.")
provider = sys.argv[1]
os.umask(0o077)
folder = Path.home() / "Library/Application Support/EQ-Evals-local"
folder.mkdir(mode=0o700, exist_ok=True)
if folder.is_symlink() or folder.stat().st_uid != os.getuid() or folder.stat().st_mode & 0o077:
    sys.exit("Private directory required.")
path = folder / "keys.json"
if path.is_symlink():
    sys.exit("Refusing symlink.")
keys = json.loads(path.read_text()) if path.exists() else {}
key = getpass.getpass(PROVIDERS[provider] + " key (hidden, press Return when done): ").strip()
if not key:
    sys.exit("Nothing entered. No change made.")
if not key.isascii() or not key.isprintable() or any(c.isspace() for c in key):
    sys.exit("That doesn't look like a single key. Run again and paste just the key.")
keys[provider] = key
with tempfile.NamedTemporaryFile(mode="w", dir=folder, delete=False) as tmp:
    json.dump(keys, tmp)
os.replace(tmp.name, path)
print(PROVIDERS[provider], "key saved. Other keys untouched. You can close Terminal.")
