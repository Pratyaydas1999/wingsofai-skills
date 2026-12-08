#!/usr/bin/env python3
"""Import a `watch` skill report into a library entry.

Reads the markdown report that watch.py prints (saved to a file), then:
  - copies up to --max-frames evenly spaced frames into <entry>/frames/ (named by timestamp)
  - writes the transcript to <entry>/transcript.txt
  - writes a Gemini answer, if the report has one, to <entry>/gemini-notes.md
  - fills creator, duration and thumbnail in meta.json when they are empty
Prints a short JSON summary. Standard library only.
"""
import argparse
import json
import re
import shutil
import sys
from pathlib import Path

FRAME_LINE = re.compile(r"^- `(?P<path>[^`]+)` \(t=(?P<t>[\d:]+)")


def section(report: str, heading: str) -> str:
    """Text under '## heading' up to the next '## ' heading or the closing '---' line."""
    m = re.search(rf"^## {re.escape(heading)}\s*$", report, flags=re.M)
    if not m:
        return ""
    rest = report[m.end():]
    end = re.search(r"^(## |---\s*$)", rest, flags=re.M)
    return rest[: end.start()] if end else rest


def header_field(report: str, name: str) -> str:
    m = re.search(rf"^- \*\*{re.escape(name)}:\*\* (.+)$", report, flags=re.M)
    return m.group(1).strip() if m else ""


def pick_evenly(items, n):
    if len(items) <= n:
        return items
    step = (len(items) - 1) / (n - 1)
    return [items[round(i * step)] for i in range(n)]


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--entry", required=True, help="entry folder created by add_entry.py")
    p.add_argument("--report", required=True, help="file holding watch.py's report")
    p.add_argument("--max-frames", type=int, default=8)
    a = p.parse_args()

    entry = Path(a.entry).expanduser()
    report = Path(a.report).expanduser().read_text(encoding="utf-8", errors="replace")
    meta_path = entry / "meta.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    summary = {"entry": str(entry), "frames_copied": 0, "transcript": False, "gemini_notes": False}

    # Frames
    frames = []
    for line in section(report, "Frames").splitlines():
        m = FRAME_LINE.match(line.strip())
        if m and Path(m.group("path")).is_file():
            frames.append((m.group("path"), m.group("t")))
    (entry / "frames").mkdir(exist_ok=True)
    copied = []
    for i, (src, t) in enumerate(pick_evenly(frames, max(1, a.max_frames)), start=1):
        name = f"{i:02d}_t{t.replace(':', '-')}{Path(src).suffix.lower() or '.jpg'}"
        shutil.copy2(src, entry / "frames" / name)
        copied.append(name)
    summary["frames_copied"] = len(copied)

    # Transcript (inside the first ``` block of the Transcript section)
    m = re.search(r"```[^\n]*\n(.*?)```", section(report, "Transcript"), flags=re.S)
    if m and m.group(1).strip():
        (entry / "transcript.txt").write_text(m.group(1).strip() + "\n", encoding="utf-8")
        summary["transcript"] = True

    # Gemini answer
    gem = section(report, "Answer (from Gemini)").strip()
    if gem:
        (entry / "gemini-notes.md").write_text("# Notes from Gemini (raw, unedited)\n\n" + gem + "\n", encoding="utf-8")
        summary["gemini_notes"] = True

    # Fill blanks in meta.json
    if not meta.get("creator"):
        meta["creator"] = header_field(report, "Uploader")
    if not meta.get("duration"):
        meta["duration"] = header_field(report, "Duration").split(" ")[0]
    if not meta.get("thumbnail") and copied:
        meta["thumbnail"] = f"frames/{copied[0]}"
    meta_path.write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    summary["frames"] = copied
    summary["work_dir"] = (re.search(r"_Work dir: `([^`]+)`", report) or [None, ""])[1]
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
