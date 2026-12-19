# Zensical skill for Claude (claude.ai)

A Claude skill that answers Zensical questions from the official docs and checks for a newer release before it answers. Built 2026-11-15 because this project's docs site runs on Zensical. File: `zensical-skill.zip`.

## Install

1. In claude.ai, turn on "Code execution and file creation" (Settings > Capabilities). Skills need it.
2. Customize > Skills: upload `zensical-skill.zip`, then switch the skill on.
3. Test with "What's new in Zensical?".

Skills are available on the Free, Pro, Max, Team and Enterprise plans. On Team and Enterprise an owner can turn off member uploads.

## Contents (78 files, about 570 KB unzipped, 208 KB zipped)

- `SKILL.md` (120 lines): Step 0 freshness check, a routing table, the facts that decide most answers, workflows and answering rules. The description is 196 characters (limit 200).
- `references/`: 11 notes: config, theme, authoring, plugins and extensions, MkDocs migration, build and publish, customization, Studio/Spark/Directives, pitfalls, what's new, docs map.
- `references/official-docs/`: unmodified copy of the 57 pages of github.com/zensical/docs at commit `06654e9` (MIT, Copyright Zensical LLC).
- `scripts/` (Python standard library only): `check_latest.py`, `fetch_docs.py`, `lint_config.py`, `find_icon.py`.
- `assets/`: commented starter `zensical.full.toml`, a GitHub Pages workflow, a GitLab CI file.

## Freshness

Bundled snapshot: Zensical 0.1.1 (2026-11-10), docs commit `06654e9` (2026-11-13). Zensical is a 0.1.x beta with a release every few days, so the snapshot ages quickly.

Before a version-dependent answer the skill runs `python3 scripts/check_latest.py --no-notes`: exit 0 = snapshot is current, 10 = newer release or docs, 20/21 = network blocked or only partly reachable. On 10 it runs `fetch_docs.py --diff --show` (or `--grep` / `--page`) against the live docs repo and answers from the fresh text. On 20/21 it falls back to web fetch/search, or to the snapshot with a warning.

## Refresh the bundle

Attach the current `zensical-skill.zip` to a new session and ask Claude to update the skill to the latest Zensical release. The work: re-mirror `docs/`, bump the snapshot constants in `scripts/check_latest.py` and `SKILL.md`, re-run the linter and a strict build on the starter config, validate with the skill-creator `quick_validate.py`, package with its `package_skill.py`, upload.

Keep the `description` line in `SKILL.md` free of `: ` (colon plus space). An unquoted colon there broke the YAML header in the first build and the validator rejected it.

## What was checked

- Tested on Zensical 0.1.1 in a sandbox: the starter config builds clean with `zensical build --clean --strict`; `lint_config.py` was regression-tested on about 40 configs; the scripts were run from a fresh unzip.
- An independent review of facts and scripts produced 12 findings, all fixed. The skill-creator validator passes on the final package.
- Not tested: the skill has not been run inside claude.ai, so whether Claude picks the right reference for a given question is unconfirmed. Directives were not run (they need a Spark wheel). The Mermaid front-matter config is from the docs only. `edit_uri` defaults were read from source. zensical.org was not reachable from the build sandbox, so the docs were read from the GitHub source repo. Release notes after 0.1.0 were not read.

## Sources

- https://zensical.org/docs/
- https://github.com/zensical/docs
- https://pypi.org/project/zensical/
- https://support.claude.com/en/articles/12512198-how-to-create-custom-skills
- https://support.claude.com/en/articles/12512180-use-skills-in-claude
