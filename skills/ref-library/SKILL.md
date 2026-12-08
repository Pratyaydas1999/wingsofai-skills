---
name: ref-library
description: Build and use a personal library of reference videos for making explainer videos. Use when the user wants to add a video link to their reference library ("add to library", "save this reference"), find or pick a reference ("find references for…", "which of my references…"), browse the library ("browse", "show my references"), or says "Use reference: <id>". Wraps the `watch` skill to analyse a video once and keep a reusable breakdown (hook, structure, pacing, visuals, voice).
---

# ref-library

A personal library of reference videos. Each video is watched **once**, distilled into a short structured breakdown, and stored so it can be searched, browsed and reused for any future video.

## Prerequisite

This skill uses the **`watch`** skill (https://github.com/bradautomates/claude-video) to download, frame-extract and transcribe videos. If `watch` is not installed, tell the user to install it first and stop. Do not try to re-implement it.

## Where the library lives

Resolve the library folder in this order:
1. A path the user gave in this conversation
2. The `REF_LIBRARY` environment variable
3. `~/video-references` (default)

Call it `<LIB>`. Create it if missing (the scripts do this). Scripts live in this skill's `scripts/` folder; run them with `python` (3.8+, standard library only).

## Library layout

```
<LIB>/
  library.html            <- generated browsable gallery (never edit by hand)
  index.md                <- generated one-line-per-reference index (never edit by hand)
  tags.md                 <- the tag vocabulary; keep tags to this list
  <id>/                   <- one folder per reference, id = YYYY-MM-DD_slug
    meta.json             <- title, creator, url, platform, duration, added, tags, takeaway, thumbnail
    breakdown.md          <- the reusable analysis (the valuable part)
    transcript.txt
    gemini-notes.md       <- only when watch used its Gemini engine
    frames/               <- 6-10 key frames only
```

## Commands

### add `<link>`

`<WATCH>` is the installed `watch` skill folder (next to this skill, e.g. `~/.claude/skills/watch`). `<TMP>` is `<LIB>/.tmp` (ignored by the gallery).

1. **Duplicate check:** `python scripts/add_entry.py --library <LIB> --url "<link>" --check-only`. Exit code 2 means it is already in the library: tell the user, show the existing entry, and stop.
2. **Watch it.** If `watch` has not been set up yet (its `setup.py --json` says `first_run: true`), follow the watch skill's own first-run steps first. Then save the report to a file:
   `python <WATCH>/scripts/watch.py "<link>" --detail efficient --question "<BREAKDOWN QUESTION>" --out-dir <TMP> > <TMP>/report.md`
   Always pass `--detail efficient`: it spreads frames evenly across the whole video. The scene-based default can miss animated explainers almost entirely, because smooth transitions don't register as cuts.
   where `<BREAKDOWN QUESTION>` is: *"Break this video down as a reference for making explainer videos: the hook in the first 5 seconds, the structure as timestamped beats, pacing (cuts per minute, holds), visual style, voice and script style, and 2-3 techniques worth reusing."*
   - **Local engine:** the report lists frames and a transcript.
   - **Gemini engine:** the report has `## Answer (from Gemini)` and no frames. For thumbnails, also run a light local pass if ffmpeg/yt-dlp are available: `python <WATCH>/scripts/watch.py "<link>" --engine local --detail efficient --max-frames 12 --out-dir <TMP> > <TMP>/frames-report.md`, and import that report too (step 4). If that fails, carry on without frames.
3. **Create the entry** using the report's Title (shorten it if very long): `python scripts/add_entry.py --library <LIB> --title "<title>" --url "<link>" --platform "<youtube|instagram|tiktok|other>" --tags "tag1,tag2" --takeaway "<one sentence>"`. It prints the entry folder. Pick tags from `<LIB>/tags.md`; add a new tag there only when nothing fits. (You can set tags and takeaway now or after step 5 by editing `meta.json`.)
4. **Import the evidence:** `python scripts/import_watch.py --entry "<entry folder>" --report <TMP>/report.md` (repeat with `frames-report.md` if you made one). It copies 8 evenly spaced frames, the transcript and any Gemini notes, and fills creator, duration and thumbnail.
5. **Look and write.** View about 8-16 frames from the report, spread evenly from start to end (not only the 8 copied ones), and read the transcript or Gemini notes. Then fill in `<id>/breakdown.md` following the template headings exactly:
   - **Write in your own words.** Do not paste long transcript passages. Short phrases are fine.
   - Be concrete and timestamped ("0:00-0:05 opens with a question over a black screen"), not vague ("good hook").
   - "Steal this / Avoid this" must contain 2-3 specific, actionable items.
   - Gemini's notes are evidence, not the breakdown: check them against the frames and rewrite.
   - If the thumbnail frame is weak (blank, mid-transition), set `"thumbnail"` in `meta.json` to a better frame.
6. **Clean up:** delete only the `Work dir` folders this run created (named at the end of each report) and the report files in `<TMP>`. Never delete `<TMP>` itself or anything outside it.
7. Run `python scripts/build_gallery.py --library <LIB>`.
8. Reply with: the entry id, the tags, the takeaway, and the path to `library.html`. Keep it short.

Never store the video file itself. Only the link, transcript, a few frames and the user's analysis.

### find `<topic or question>`

1. Read `<LIB>/index.md` (not every breakdown).
2. Pick the 1-3 best matches and read only those `breakdown.md` files.
3. Answer with the matches, why each fits, and what to borrow. If nothing fits, say so and suggest what kind of reference to add.

### browse

Run `python scripts/build_gallery.py --library <LIB> --open` and tell the user the path to `library.html`. The gallery has search, tag filters, a full-breakdown view, and a **Use this reference** button that copies `Use reference: <id>`.

### use reference `<id>` (also triggered by "Use reference: <id>")

1. Read `<LIB>/<id>/breakdown.md` (and `transcript.txt` only if needed).
2. Apply its structure, pacing and visual approach to the user's new topic: propose a beat-by-beat outline with timings, in the user's own subject, not the reference's content.
3. Do not reproduce the reference's script, jokes or distinctive phrasing. Borrow technique, not content.

## Principles

- Quality over quantity: add a reference only if the user can name something specific to borrow.
- Keep tags consistent with `tags.md`; consistency is what makes search work.
- `library.html` and `index.md` are generated. After any change to an entry, rebuild with `build_gallery.py`.
