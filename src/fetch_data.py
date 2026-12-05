"""Download source files and refuse unexpected bytes; TLS verification stays enabled."""
from pathlib import Path
import hashlib
import json
import subprocess

ROOT = Path(__file__).resolve().parents[1]

def verify(path, expected):
    actual = hashlib.sha256(path.read_bytes()).hexdigest()
    if actual != expected:
        raise ValueError(f"Checksum mismatch for {path.name}: {actual}")

def fetch():
    for entry in json.loads((ROOT / "data/manifest.json").read_text()):
        target = ROOT / "data/raw" / entry["file"]
        target.parent.mkdir(parents=True, exist_ok=True)
        if not target.exists():
            temp = target.with_suffix(target.suffix + ".part")
            subprocess.run(["curl", "--fail", "--location", "--retry", "2", "--max-time", "90",
                            entry["url"], "-o", str(temp)], check=True)
            verify(temp, entry["sha256"])
            temp.replace(target)
        verify(target, entry["sha256"])
        print(f"Verified {target.name}")

if __name__ == "__main__":
    fetch()
