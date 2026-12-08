# Adding a new skill to this repo

Keep every skill self-contained so it can be copied on its own, and so the repo stays tidy as it grows.

```
skills/<skill-name>/
  SKILL.md          required: name + description front matter, then the instructions
  README.md         for humans: what it does, requirements, install, usage
  templates/        optional: files the skill copies or fills in
  scripts/          optional: helper scripts (prefer Python standard library only)
  examples/         optional: sample data so people can see it working
```

Checklist for each new skill:

1. Folder name is lowercase with hyphens and matches `name:` in `SKILL.md`.
2. The `description:` in `SKILL.md` says *when* to use the skill, with the phrases people would actually type.
3. The skill's `README.md` lists every requirement (other skills, tools) and links to them.
4. Nothing personal is included: no API keys, no personal file paths, no downloaded videos.
5. Add a row to the table in the root `README.md` and a line to `CHANGELOG.md`.
6. Credit and link anything built on someone else's work, and check their license first.
