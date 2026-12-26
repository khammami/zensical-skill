# Zensical skill for Claude

Helps Claude answer questions about [Zensical](https://zensical.org/), the static site generator from the team behind Material for MkDocs: setup, `zensical.toml`, theme, Markdown, plugins, migration from MkDocs, build and publishing.

It bundles a copy of the official docs and notes on how real builds behave, and it checks for a newer release before it answers anything that depends on a version.

This is an unofficial project. It is not affiliated with or endorsed by Zensical or Anthropic.

**Snapshot:** Zensical 0.1.8 (2026-12-24), official docs at commit `aeb6f1f` (2026-12-17).

## Install

### Claude Code

In a session, on Claude Code 2.1.275 or later:

```text
/plugin install zensical --marketplace khammami/zensical-skill
```

On older versions:

```text
/plugin marketplace add khammami/zensical-skill
/plugin install zensical@zensical-skills
```

### Claude on the web and desktop

1. In **Settings > Capabilities**, turn on code execution and file creation. The skill runs Python scripts, so it needs it.
2. Get this repository (`git clone`, or **Code > Download ZIP** on GitHub), then zip the `zensical` folder itself:

   ```bash
   zip -r zensical.zip zensical -x '*/__pycache__/*'
   ```

3. Open the **Plugins** page (claude.ai/plugins), choose **Add > Upload plugin**, pick the zip and turn the skill on. If your account has **Customize > Skills** instead, use **Upload skill** there.
4. Ask: "What's new in Zensical?"

Anthropic's guide: [Create custom skills](https://claude.com/docs/skills/how-to). On Team and Enterprise plans, an owner controls whether members can upload.

## What is inside

| Path | Contents |
|---|---|
| `zensical/SKILL.md` | What Claude reads first: the freshness check, a routing table, the facts that decide most answers and the workflows |
| `zensical/references/` | 11 notes on configuration, theme, authoring, plugins, MkDocs migration, build and publishing, customization, Studio and Spark, pitfalls, what's new and a docs map |
| `zensical/references/official-docs/` | A copy of the 57 pages of [zensical/docs](https://github.com/zensical/docs) |
| `zensical/scripts/` | `check_latest.py`, `fetch_docs.py`, `lint_config.py`, `find_icon.py` (Python standard library only) |
| `zensical/assets/` | A commented starter `zensical.toml`, a GitHub Pages workflow and a GitLab CI file |
| `tests/behaviour/` | Maintainer checks that build small projects and compare the result with what the skill says ([details](tests/behaviour/README.md)) |
| `.claude-plugin/` | The Claude Code marketplace manifest |

The scripts also work without Claude. This one reports settings in your project that Zensical ignores without saying so:

```bash
python3 zensical/scripts/lint_config.py path/to/zensical.toml
```

It needs Python 3.11 or later, or the `tomli` package.

## How it stays current

Zensical releases about once a week, so any snapshot ages fast. Before a version-dependent answer the skill runs `check_latest.py`. If PyPI or the docs repository has moved, it reads the changed pages and answers from the new text. If the network is blocked, it uses web search when it can, and otherwise answers from the snapshot and says it may be out of date.

## Refresh the snapshot

1. Update `zensical/references/official-docs/` from zensical/docs. `python3 zensical/scripts/fetch_docs.py --diff` lists the changed pages.
2. Update the version and docs commit in `zensical/scripts/check_latest.py` and `zensical/SKILL.md`, and `SNAPSHOT_VERSION` and `SNAPSHOT_PLUGINS` in `zensical/scripts/lint_config.py`.
3. Install the new Zensical and run `python3 tests/behaviour/run.py`. Each failure points at a sentence to re-check.
4. Raise `version` in `.claude-plugin/marketplace.json`. Installed copies only update when it changes.
5. Keep the `description` line in `zensical/SKILL.md` free of `: ` (colon and space), which breaks the unquoted YAML.

## What was checked

- The main behaviour claims were tested on Zensical 0.1.8 on Linux with `tests/behaviour`: all 89 cases passed.
- The starter config builds with `zensical build --clean --strict`.
- The marketplace passes `claude plugin validate` and installs in Claude Code from a local copy.
- Not tested: running this version of the skill inside claude.ai, and Directives (they need a Spark wheel). The Mermaid front-matter configuration comes from the docs only.

In the notes, tags such as `[tested 0.1.8]`, `[source]` and `[docs]` say how each claim is known.

## License and credits

Zensical and its documentation are by Zensical LLC. The pages in `zensical/references/official-docs/` are copied from [zensical/docs](https://github.com/zensical/docs) under the MIT license ([license text](zensical/references/official-docs/LICENSE-docs-mirror.md)).

No license has been chosen yet for the rest of this repository, so normal copyright applies to it.
