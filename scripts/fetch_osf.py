"""
One-time migration: download the zips that yabplot 0.6 fetches from OSF into dist/,
checking each against the hash in yabplot's registry, so they can be re-uploaded
unchanged (same hash, so users' caches stay valid).

    python scripts/fetch_osf.py /path/to/yabplot/yabplot/data/registry.txt --skip subcortical-
"""
import sys
import hashlib
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

if __name__ == "__main__":
    registry = Path(sys.argv[1])
    skip = sys.argv[sys.argv.index("--skip") + 1] if "--skip" in sys.argv else None
    dist = ROOT / "dist"
    dist.mkdir(exist_ok=True)

    for line in registry.read_text().splitlines():
        if not line.strip():
            continue
        name, expected, url = line.split()
        if skip and name.startswith(skip):
            continue
        out = dist / name
        if not out.exists():
            urllib.request.urlretrieve(url, out)
        digest = "sha256:" + hashlib.sha256(out.read_bytes()).hexdigest()
        if digest != expected:
            out.unlink()
            sys.exit(f"hash mismatch for {name}: got {digest}, registry has {expected}")
        print(f"ok {name}")
