---
name: ref-library
description: Build and use a personal library of reference videos for making explainer videos. Use when the user wants to add a video link to their reference library ("add to library", "save this reference"), find or pick a reference ("find references for…", "which of my references…"), browse or open the library ("browse", "show my references", "open my library"), remove a reference, or says "Use reference: <id>". Wraps the `watch` skill to analyse a video once and keep a reusable breakdown (hook, structure, pacing, visuals, voice), shown in a private Reference Library artifact on claude.ai.
---

# ref-library

A personal library of reference videos. Each video is watched **once**, distilled into a short structured breakdown, stored locally, and shown in the user's **Reference Library artifact**: a private claude.ai page they pin and open from any device. New references appear there automatically; the page is never rebuilt.

## Prerequisite

This skill uses the **`watch`** skill (https://github.com/bradautomates/claude-video) to download, frame-extract and transcribe videos. If `watch` is not installed, tell the user to install it first and stop. Do not try to re-implement it.

## Where things live

- **Local library** `<LIB>` (the source of truth Claude reads): a path the user gave in this conversation, else the `REF_LIBRARY` environment variable, else `~/video-references`. The scripts create it.
- **Gallery artifact** (what the user browses): its slug and url are saved in `<LIB>/gallery.json`. If the file is missing, run **Gallery setup** below the first time a gallery step comes up.
- Scripts live in this skill's `scripts/` folder; run them with `python` (3.8+, standard library only).

```
<LIB>/
  gallery.json            <- {"artifact_slug", "artifact_url", "synced": [ids]}
  index.md                <- generated one-line-per-reference index (Claude searches this)
  library.html            <- generated offline gallery (fallback only)
  tags.md                 <- the tag vocabulary; keep tags to this list
  <id>/                   <- one folder per reference, id = YYYY-MM-DD_slug
    meta.json             <- title, creator, url, platform, duration, added, tags, takeaway, thumbnail
    breakdown.md          <- the reusable analysis (the valuable part)
    transcript.txt
    gemini-notes.md       <- only when watch used its Gemini engine
    frames/               <- 8 key frames
```

## Artifact tools

The gallery steps need Claude's artifact tools. They have different names in different hosts; use whichever this session has:

| Step | claude-artifacts server | Built-in `Artifact` / `ArtifactData` tools |
|---|---|---|
| Publish the page | `publish_files` (or `publish_version`) with title "Reference Library" | `Artifact` publish with `file_path` |
| Turn on features | `declare_capabilities` | `capabilities` on the publish |
| Upload frames | `upload_asset` (returns `opaque_id`) | `Artifact` publish with `url`, `asset: true`, `file_paths` |
| Write a row | `db_write` | `ArtifactData` set |

If the session has **no** artifact tools, skip every gallery step, keep using `library.html` (`build_gallery.py --open`), and tell the user once that the online gallery needs Claude's artifact tools.

### Gallery setup (once per library)

1. Publish `templates/gallery-artifact.html` from this skill as a new artifact titled **Reference Library** (icon: film). It starts private to the user.
2. Declare its capabilities exactly: `{"db": {"rules": [{"path": "", "read": "view", "write": "admin"}]}, "assets": {}, "sample": {}}`. (db holds the rows, assets the frames, sample powers its "Plan it" button.)
3. Save `<LIB>/gallery.json` with `artifact_slug`, `artifact_url` and `"synced": []`.
4. Offer once to pin it to the user's sidebar; pin only on a yes.
5. If `<LIB>` already has entries, run **sync** for them.

### Push one entry to the gallery

1. **Stage the frames** where the upload tool can read them. It can only attach files inside folders this session may read, and `<LIB>` often isn't one: `python scripts/gallery_row.py --entry "<entry folder>" --stage "<this session's working or temp folder>"`. It prints the staged paths in order.
2. **Upload** those files as assets of the gallery artifact. Keep the returned asset ids in the same order.
3. **Build the row:** `python scripts/gallery_row.py --entry "<entry folder>" --asset-ids <id1> <id2> …` prints `{"path": "refs/<id>", "data": {…}}`. Pass the bare ids (not `/_blob/` urls): Git Bash on Windows rewrites arguments that start with `/`.
4. **Write it** with a `set` at that path. If the document already exists, read it first and pass its version.
5. Add the id to `synced` in `gallery.json`. Delete the staged copies.

## Commands

### add `<link>`

`<WATCH>` is the installed `watch` skill folder: the folder whose `SKILL.md` has `name: watch`. Look in `~/.claude/skills/watch` first; if it was installed as a plugin, search `~/.claude/plugins` for `skills/watch/SKILL.md`. `<TMP>` is `<LIB>/.tmp`.

1. **Duplicate check:** `python scripts/add_entry.py --library <LIB> --url "<link>" --check-only`. Exit code 2 means it is already in the library: tell the user, show the existing entry, and stop.
2. **Watch it.** If `watch` has not been set up yet (its `setup.py --json` says `first_run: true`), follow the watch skill's own first-run steps first. Then save the report to a file:
   `python <WATCH>/scripts/watch.py "<link>" --detail efficient --question "<BREAKDOWN QUESTION>" --out-dir <TMP> > <TMP>/report.md`
   Always pass `--detail efficient`: it spreads frames evenly across the whole video. The scene-based default can miss animated explainers almost entirely, because smooth transitions don't register as cuts.
   `<BREAKDOWN QUESTION>` is: *"Break this video down as a reference for making explainer videos: the hook in the first 5 seconds, the structure as timestamped beats, pacing (cuts per minute, holds), visual style, voice and script style, and 2-3 techniques worth reusing."*
   - **Local engine:** the report lists frames and a transcript.
   - **Gemini engine:** the report has `## Answer (from Gemini)` and no frames. For frames, also run a light local pass if ffmpeg/yt-dlp are available: `python <WATCH>/scripts/watch.py "<link>" --engine local --detail efficient --max-frames 12 --out-dir <TMP> > <TMP>/frames-report.md`, and import that report too (step 4). If that fails, carry on without frames.
3. **Create the entry** using the report's Title (shorten it if very long): `python scripts/add_entry.py --library <LIB> --title "<title>" --url "<link>" --platform "<youtube|instagram|tiktok|other>"`. It prints the entry folder.
4. **Import the evidence:** `python scripts/import_watch.py --entry "<entry folder>" --report <TMP>/report.md` (repeat with `frames-report.md` if you made one). It copies 8 evenly spaced frames, the transcript and any Gemini notes, and fills creator, duration and thumbnail.
5. **Look and write.** View about 8-16 frames from the report, spread evenly from start to end, and read the transcript or Gemini notes. Then fill in `<id>/breakdown.md` following the template headings exactly:
   - **Write in your own words.** Do not paste long transcript passages. Short phrases are fine.
   - Be concrete and timestamped ("0:00-0:05 opens with a question over a black screen"), not vague ("good hook").
   - "Steal this / Avoid this" must contain 2-3 specific, actionable items.
   - Gemini's notes are evidence, not the breakdown: check them against the frames and rewrite.
   - Set `tags` (from `<LIB>/tags.md`; add a new tag there only when nothing fits) and a one-sentence `takeaway` in `meta.json`. If the thumbnail frame is weak (blank, mid-transition), point `thumbnail` at a better frame.
6. **Clean up:** delete only the `Work dir` folders this run created (named at the end of each report) and the report files in `<TMP>`. Never delete `<TMP>` itself or anything outside it.
7. Run `python scripts/build_gallery.py --library <LIB>` (updates `index.md` and the offline fallback).
8. **Push the entry to the gallery** (see above; run Gallery setup first if there is no `gallery.json`).
9. Reply with: the title, tags and takeaway, and the gallery link (`artifact_url`). Keep it short.

Never store the video file itself. Only the link, transcript, a few frames and the analysis.

### browse / open my library

Give the user the `artifact_url` from `<LIB>/gallery.json` (open it if this host can show artifacts). Nothing needs rebuilding: the page reads its rows live. In it they can search, filter by tag, sort, open a reference to see its frame strip and full breakdown, open the original video, and type a topic into **Plan it** to get an outline from that reference. If there is no gallery yet, run Gallery setup. Without artifact tools, fall back to `python scripts/build_gallery.py --library <LIB> --open`.

### sync

For every entry folder in `<LIB>` whose id is not in `gallery.json`'s `synced` list (or whose `meta.json`/`breakdown.md` changed since), push it to the gallery. Use this after editing entries by hand or after Gallery setup on an existing library.

### remove `<id>`

Confirm with the user first. Delete the row `refs/<id>` from the gallery (read it for its version), remove the id from `synced`, then delete the entry folder `<LIB>/<id>` and rebuild with `build_gallery.py`. Its uploaded frames can stay; they are small.

### find `<topic or question>`

1. Read `<LIB>/index.md` (not every breakdown).
2. Pick the 1-3 best matches and read only those `breakdown.md` files.
3. Answer with the matches, why each fits, and what to borrow. If nothing fits, say so and suggest what kind of reference to add.

### use reference `<id>` (also triggered by "Use reference: <id>")

1. Read `<LIB>/<id>/breakdown.md` (and `transcript.txt` only if needed).
2. Apply its structure, pacing and visual approach to the user's new topic: propose a beat-by-beat outline with timings, in the user's own subject, not the reference's content.
3. Do not reproduce the reference's script, jokes or distinctive phrasing. Borrow technique, not content.

## Principles

- Quality over quantity: add a reference only if the user can name something specific to borrow.
- Keep tags consistent with `tags.md`; consistency is what makes search work.
- The local folder is the source of truth; the gallery mirrors it. After any change to an entry, push it again.
- The gallery artifact is private to the user. Never change who can see it; the user shares it themselves from claude.ai if they want to.
