#!/usr/bin/env python3
"""Build the database row for the Reference Library artifact from an entry folder.

Usage:
  python gallery_row.py --entry <entry folder> --asset-ids <id1> <id2> ...
  python gallery_row.py --entry <entry folder> --stage <folder>   # copy frames somewhere uploadable first

--stage copies the entry's frames into <folder> (for example the session's working or temp
folder) so the artifact upload tool can attach them, then prints their paths in order.
Without --stage it prints JSON: {"path": "refs/<id>", "data": {...}} ready for a db write.
Asset ids must be given in the same order as the files in frames/ (sorted by name).
Standard library only.
"""
import argparse
import json
import re
import shutil
import sys
from pathlib import Path

IMG = {".jpg", ".jpeg", ".png", ".webp"}


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--entry", required=True)
    p.add_argument("--asset-ids", nargs="*", default=[], help="uploaded frame asset ids (or /_blob/ urls), in frame order")
    p.add_argument("--stage", help="copy frames into this folder and print their paths")
    a = p.parse_args()

    entry = Path(a.entry).expanduser()
    frames = sorted(f for f in (entry / "frames").glob("*") if f.suffix.lower() in IMG) if (entry / "frames").is_dir() else []

    if a.stage:
        dest = Path(a.stage).expanduser() / entry.name
        dest.mkdir(parents=True, exist_ok=True)
        for f in frames:
            shutil.copy2(f, dest / f.name)
            print(dest / f.name)
        return 0

    # Accept bare ids or /_blob/ urls. Git Bash on Windows rewrites a leading "/" into a
    # file path (C:/Program Files/Git/_blob/...), so keep only the hex id and rebuild the url.
    urls = []
    for raw in a.asset_ids:
        m = re.search(r"([0-9a-f]{32})", raw)
        if not m:
            print(f"error: not an asset id: {raw}", file=sys.stderr)
            return 1
        urls.append("/_blob/" + m.group(1))
    if urls and len(urls) != len(frames):
        print(f"error: {len(frames)} frames but {len(urls)} asset ids", file=sys.stderr)
        return 1

    meta = json.loads((entry / "meta.json").read_text(encoding="utf-8"))
    bd_path = entry / "breakdown.md"
    breakdown = bd_path.read_text(encoding="utf-8") if bd_path.exists() else ""
    breakdown = re.sub(r"<!--.*?-->", "", breakdown, flags=re.S).strip()

    frame_rows = []
    thumb = ""
    for f, url in zip(frames, urls):
        m = re.search(r"_t(\d+)-(\d+)", f.stem)
        frame_rows.append({"url": url, "t": f"{m.group(1)}:{m.group(2)}" if m else ""})
        if meta.get("thumbnail") == f"frames/{f.name}":
            thumb = url
    if not thumb and frame_rows:
        thumb = frame_rows[0]["url"]

    data = {
        "title": meta.get("title", ""),
        "creator": meta.get("creator", ""),
        "url": meta.get("url", ""),
        "platform": meta.get("platform", ""),
        "duration": meta.get("duration", ""),
        "added": meta.get("added", ""),
        "tags": meta.get("tags", []),
        "takeaway": meta.get("takeaway", ""),
        "thumb": thumb,
        "frames": frame_rows,
        "breakdown": breakdown,
    }
    # ASCII-safe JSON so Windows consoles can't garble characters like en dashes
    print(json.dumps({"path": f"refs/{entry.name}", "data": data}, ensure_ascii=True, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
