"""Fetch the pinned, individually licensed sources; never mirror a whole archive."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parents[1]


def fetch(item):
    target = ROOT / "data/raw" / item["filename"]
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists() and hashlib.sha256(target.read_bytes()).hexdigest() == item["sha256"]:
        return str(target)
    url = urllib.parse.quote(item["url"], safe=":/?=&%")
    request = urllib.request.Request(url, headers={"User-Agent": "Camera-ISP-Lab/0.1"})
    temporary = target.with_suffix(target.suffix + ".part")
    with urllib.request.urlopen(request, timeout=90) as response, temporary.open("wb") as out:
        while block := response.read(1024 * 1024):
            out.write(block)
    if hashlib.sha256(temporary.read_bytes()).hexdigest() != item["sha256"]:
        raise ValueError(f"Checksum mismatch: {item['id']}")
    temporary.replace(target)
    print(f"Verified {item['id']}: {target.stat().st_size:,} bytes", flush=True)
    return str(target)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--id", help="Fetch one manifest source instead of all six")
    args = parser.parse_args()
    manifest = json.loads((ROOT / "data/manifest.json").read_text())
    items = [s for s in manifest["sources"] if not args.id or s["id"] == args.id]
    if not items:
        parser.error("Unknown source id")
    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(fetch, items))


if __name__ == "__main__":
    main()
