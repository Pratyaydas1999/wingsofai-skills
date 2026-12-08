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
    frames/               <- 6-10 key frames only
```

## Commands

### add `<link>`

1. Run the `watch` skill on the link to get the transcript and frames.
2. Scaffold the entry:
   `python scripts/add_entry.py --library <LIB> --title "<title>" --url "<link>" --creator "<creator>" --platform "<youtube|instagram|tiktok|other>" --duration "<m:ss>" --tags "tag1,tag2" --takeaway "<one sentence>"`
   - If it exits with code 2 the link is already in the library: tell the user and show the existing entry instead of duplicating it.
   - Pick tags from `<LIB>/tags.md`. Add a new tag there only when nothing fits.
3. Copy the transcript to `<id>/transcript.txt`. Copy **6-10** representative frames (hook, key visuals, payoff) into `<id>/frames/`. Set `"thumbnail"` in `meta.json` to the best frame (usually the hook).
4. Fill in `<id>/breakdown.md` following the template headings exactly. Rules:
   - **Write in your own words.** Do not paste long transcript passages. Short phrases are fine.
   - Be concrete and timestamped ("0:00-0:05 opens with a question over a black screen"), not vague ("good hook").
   - "Steal this / Avoid this" must contain 2-3 specific, actionable items.
5. Run `python scripts/build_gallery.py --library <LIB>`.
6. Reply with: the entry id, the tags, the takeaway, and the path to `library.html`. Keep it short.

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
