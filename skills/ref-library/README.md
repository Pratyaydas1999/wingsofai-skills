# ref-library

Build your own library of reference videos for making explainer videos with Claude.

Paste a video link once. Claude watches it, writes a structured breakdown (hook, structure, pacing, visuals, voice, what to steal), and saves it. Later you browse your library in a visual gallery, pick a reference, and say `Use reference: <id>`.

Made by [@wingsofai_](https://www.instagram.com/wingsofai_/).

## Requirements

- [Claude Code](https://claude.com/claude-code) (or any Claude app that supports skills)
- The **`watch`** skill by bradautomates: https://github.com/bradautomates/claude-video (install it first; `ref-library` uses it to download, frame-extract and transcribe videos)
- Python 3.8+ (standard library only, no packages to install)

## Install

Copy this folder into your skills folder:

- **Windows:** `%USERPROFILE%\.claude\skills\ref-library`
- **Mac / Linux:** `~/.claude/skills/ref-library`

Restart Claude Code. Your library is created automatically in `~/video-references` the first time you add a video. To keep it somewhere else, set the `REF_LIBRARY` environment variable to that folder.

## Use it

| Say this | What happens |
|---|---|
| `Add this to my library: <link>` | Watches the video, writes the breakdown, saves frames and transcript, rebuilds the gallery |
| `Browse my references` | Builds and opens `library.html`, a gallery with search and tag filters |
| `Find references for a video about <topic>` | Searches your index and tells you what to borrow from the best matches |
| `Use reference: <id>` | Applies that reference's structure and pacing to your new topic |

## The gallery

Want to see it first? Open `examples/sample/library.html` in your browser. It contains four made-up sample entries (not real videos).

`library.html` is a single offline file. Search across everything, filter by tag, click a card for the full breakdown, and press **Use this reference** to copy `Use reference: <id>`, then paste it into Claude.

## What's stored (per video)

```
~/video-references/
  library.html   index.md   tags.md
  2026-12-08_some-video/
    meta.json    breakdown.md    transcript.txt    frames/ (6-10 key frames)
```

The video file itself is never stored, only the link, transcript, a few frames and your analysis. Everything stays on your computer.

## Tips

- Add a reference only when you can name something specific to borrow.
- Stick to the tags in `tags.md` so filters stay useful. Edit that file to make the vocabulary your own.
- References are for **technique** (structure, pacing, style), not content. Write your own script and make your own visuals.
- Respect each creator's copyright: link to the original, don't re-upload it.

## Troubleshooting

- **"python is not recognized"**: install Python 3.8+ from python.org and tick *Add to PATH*.
- **Errors about a path being too long (Windows)**: keep your library in a short location such as `C:\video-references` (set `REF_LIBRARY` to it).
- **Gallery looks outdated**: ask Claude to `browse` again; the gallery is rebuilt each time.

## Files

- `SKILL.md`: instructions Claude follows
- `templates/`: breakdown template and default tag vocabulary
- `scripts/add_entry.py`: creates a new entry folder (and detects duplicate links)
- `scripts/import_watch.py`: copies frames, transcript and notes from a `watch` report into an entry
- `scripts/build_gallery.py`: regenerates `library.html` and `index.md`
