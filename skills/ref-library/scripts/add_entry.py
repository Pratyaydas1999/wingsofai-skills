#!/usr/bin/env python3
"""Scaffold a new reference entry in the library.

Creates <library>/<id>/ with meta.json, breakdown.md (from the template) and frames/.
Prints the entry folder path. Exits with code 2 if the URL is already in the library.
Standard library only.
"""
import argparse
import json
import os
import re
import shutil
import sys
import unicodedata
from datetime import date
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent


def default_library() -> Path:
    return Path(os.environ.get("REF_LIBRARY") or Path.home() / "video-references")


def slugify(text: str) -> str:
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    text = re.sub(r"[^a-zA-Z0-9]+", "-", text).strip("-").lower()
    return text[:32].strip("-") or "reference"


def normalise_url(url: str) -> str:
    return url.strip().split("#")[0].rstrip("/")


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--library", default=str(default_library()))
    p.add_argument("--title", default="")
    p.add_argument("--url", required=True)
    p.add_argument("--check-only", action="store_true", help="only check whether the URL is already in the library")
    p.add_argument("--creator", default="")
    p.add_argument("--platform", default="other")
    p.add_argument("--duration", default="")
    p.add_argument("--tags", default="", help="comma-separated")
    p.add_argument("--takeaway", default="", help="one sentence: what to borrow")
    a = p.parse_args()

    lib = Path(a.library).expanduser()
    lib.mkdir(parents=True, exist_ok=True)

    tags_file = lib / "tags.md"
    if not tags_file.exists():
        shutil.copy(SKILL_DIR / "templates" / "tags.md", tags_file)

    # Duplicate check by URL
    wanted = normalise_url(a.url)
    for meta_path in lib.glob("*/meta.json"):
        try:
            existing = json.loads(meta_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if normalise_url(existing.get("url", "")) == wanted:
            print(f"ALREADY IN LIBRARY: {meta_path.parent}")
            return 2

    if a.check_only:
        print("NOT IN LIBRARY")
        return 0
    if not a.title.strip():
        p.error("--title is required when creating an entry")

    base = f"{date.today().isoformat()}_{slugify(a.title)}"
    entry_id, n = base, 2
    while (lib / entry_id).exists():
        entry_id = f"{base}-{n}"
        n += 1

    folder = lib / entry_id
    (folder / "frames").mkdir(parents=True)

    tags = [t.strip() for t in a.tags.split(",") if t.strip()]
    meta = {
        "id": entry_id,
        "title": a.title,
        "creator": a.creator,
        "url": a.url,
        "platform": a.platform,
        "duration": a.duration,
        "added": date.today().isoformat(),
        "tags": tags,
        "takeaway": a.takeaway,
        "thumbnail": "",
    }
    (folder / "meta.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    template = (SKILL_DIR / "templates" / "breakdown.md").read_text(encoding="utf-8")
    (folder / "breakdown.md").write_text(template.replace("{{title}}", a.title), encoding="utf-8")

    print(folder)
    return 0


if __name__ == "__main__":
    sys.exit(main())
