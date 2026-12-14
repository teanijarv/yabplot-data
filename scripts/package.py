"""
Zip the resources in build/ into dist/ and write the registry lines for a release.

    python scripts/package.py v2             # zip build/* into dist/v2/, write dist/v2/registry.txt
    python scripts/package.py v2 --upload    # also upload dist/v2/*.zip to the GitHub release v2

Each folder in build/ becomes dist/<tag>/<folder>.zip, e.g. build/subcortical-aseg/aseg/...
becomes dist/v2/subcortical-aseg.zip holding aseg/... Zips get fixed timestamps, so the
same files always give the same hash. build/ should hold only what goes into this release.

Paste the lines from dist/<tag>/registry.txt into yabplot/data/registry.txt, replacing the
lines with the same file name. Upload never overwrites an asset that already exists:
a changed file goes into a new release.
"""
import sys
import hashlib
import subprocess
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO = "teanijarv/yabplot-data"
JUNK = {".DS_Store", "__MACOSX", ".registry_hash"}


def make_zip(src_dir, zip_path):
    files = sorted(p for p in src_dir.rglob("*")
                   if p.is_file() and not p.name.startswith("._")
                   and not JUNK & set(p.relative_to(src_dir).parts))
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for p in files:
            info = zipfile.ZipInfo(str(p.relative_to(src_dir)), date_time=(2020, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            zf.writestr(info, p.read_bytes())


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    tag = sys.argv[1]
    dist = ROOT / "dist" / tag
    if dist.exists() and any(dist.iterdir()):
        sys.exit(f"{dist} is not empty: each release is packaged once")
    dist.mkdir(parents=True, exist_ok=True)

    for src in sorted((ROOT / "build").glob("*")):
        if src.is_dir():
            make_zip(src, dist / f"{src.name}.zip")

    zips = sorted(dist.glob("*.zip"))
    url = f"https://github.com/{REPO}/releases/download/{tag}"
    lines = [f"{z.name} sha256:{sha256(z)} {url}/{z.name}" for z in zips]
    (dist / "registry.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))

    if "--upload" in sys.argv:
        subprocess.run(["gh", "release", "upload", tag, *map(str, zips), "--repo", REPO], check=True)
