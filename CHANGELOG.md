# Changelog

All notable changes to this repo. Newest first.

## [Unreleased]
### Added
- **Reference Library page on claude.ai**: a private artifact that updates by itself when you add a reference. Search, tag filters, a frame strip and full breakdown per reference, and **Plan it**, which writes a video outline for your topic from that reference.
- `gallery_row.py`: stages frames for upload and builds each reference's row for the page.
- `sync` and `remove` commands.
- `import_watch.py`: imports frames, transcript and Gemini notes from a `watch` report into an entry, and fills creator, duration and thumbnail.
- `add_entry.py --check-only` to detect a duplicate link before spending time watching it.
- Support for both `watch` engines (local frames + transcript, or Gemini answer).

### Fixed
- Frames now cover the whole video (`--detail efficient`). Scene detection missed most of an animated explainer.
- Gallery no longer overflows sideways on very narrow screens.
- Finds the Watch skill when it was installed as a plugin, not only in `~/.claude/skills/watch`.

## [0.1.0] - 2026-12-08
### Added
- `ref-library` skill: add a video to your reference library, find references, browse them in an offline gallery (`library.html`), and apply one with `Use reference: <id>`.
- Sample library in `skills/ref-library/examples/sample` so you can see the gallery before adding your own videos.
