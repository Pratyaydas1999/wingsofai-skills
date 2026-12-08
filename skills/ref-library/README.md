# ref-library

Build your own library of reference videos for making explainer videos with Claude.

Paste a video link once. Claude watches it, writes a structured breakdown (hook, structure, pacing, visuals, voice, what to steal), and adds it to your **Reference Library**: a private page on claude.ai that you pin to your sidebar and open from any device. Pick a reference, type your topic, and get a video outline built from it.

Made by [@wingsofai_](https://www.instagram.com/wingsofai_/).

## Requirements

- [Claude Code](https://claude.com/claude-code) (desktop app or CLI) with Claude's artifact tools, for the online gallery
- The **`watch`** skill by bradautomates: https://github.com/bradautomates/claude-video (install it first; `ref-library` uses it to download, frame-extract and transcribe videos)
- Python 3.8+ (standard library only, no packages to install)

## Install

Copy this folder into your skills folder:

- **Windows:** `%USERPROFILE%\.claude\skills\ref-library`
- **Mac / Linux:** `~/.claude/skills/ref-library`

Restart Claude Code. The first time you add a video, Claude creates your library folder (`~/video-references`) and your private Reference Library page on claude.ai, and offers to pin it.

## Use it

| Say this | What happens |
|---|---|
| `Add this to my library: <link>` | Watches the video, writes the breakdown, and adds it to your Reference Library page |
| `Open my library` | Gives you the link to your Reference Library page (or open it from your claude.ai sidebar) |
| `Find references for a video about <topic>` | Searches your library and tells you what to borrow from the best matches |
| `Use reference: <id>` | Applies that reference's structure and pacing to your new topic |
| `Remove <reference> from my library` | Removes it from the page and the folder (asks first) |

## Your Reference Library page

- **Always up to date:** each new reference appears on the page by itself. Nothing to rebuild or reopen.
- **Search** titles, creators, tags and full breakdowns. **Filter** by tag, **sort** by date or title.
- **Open a reference** to see a strip of 8 frames across the video and the full breakdown, with a link to the original.
- **Plan it:** type your topic, pick a length, and Claude writes a beat-by-beat outline that borrows the reference's structure and pacing (not its content).
- **Private:** only you can see it. You can share it from claude.ai if you ever want to.

No artifact tools in your setup? The skill falls back to `library.html`, an offline gallery file in your library folder. To preview it, open `examples/sample/library.html` (four made-up sample entries).

## What's stored

```
~/video-references/
  gallery.json   index.md   tags.md   library.html (offline fallback)
  2026-12-08_some-video/
    meta.json    breakdown.md    transcript.txt    frames/ (8 key frames)
```

The video file itself is never stored, only the link, transcript, 8 frames and your analysis. The folder on your computer is the master copy; the page mirrors it.

## Tips

- Add a reference only when you can name something specific to borrow.
- Stick to the tags in `tags.md` so filters stay useful. Edit that file to make the vocabulary your own.
- References are for **technique** (structure, pacing, style), not content. Write your own script and make your own visuals.
- Respect each creator's copyright: link to the original, don't re-upload it.

## Troubleshooting

- **"python is not recognized"**: install Python 3.8+ from python.org and tick *Add to PATH*.
- **Errors about a path being too long (Windows)**: keep your library in a short location such as `C:\video-references` (set `REF_LIBRARY` to it).
- **A reference is missing from the page**: ask Claude to `sync my library`.

## Files

- `SKILL.md`: instructions Claude follows
- `templates/gallery-artifact.html`: the Reference Library page
- `templates/`: also the breakdown template and default tag vocabulary
- `scripts/add_entry.py`: creates a new entry folder (and detects duplicate links)
- `scripts/import_watch.py`: copies frames, transcript and notes from a `watch` report into an entry
- `scripts/gallery_row.py`: stages frames for upload and builds the page's row for an entry
- `scripts/build_gallery.py`: regenerates `index.md` and the offline `library.html`
