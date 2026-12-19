# Pitfalls: symptom, cause, fix

Evidence tags: **[tested 0.1.1]** reproduced with `zensical build`/`serve` on 0.1.1 (2026-11);
**[docs]** stated in the official docs (commit 06654e9, 2026-11-13); **[source]** read from the
0.1.1 package, not run; **[field]** reported by users on 0.0.7x, not re-tested on 0.1.1
(re-verify before asserting). `scripts/lint_config.py` detects the config items automatically.

## Silent failures (build passes, feature missing)

| Symptom | Cause | Fix | Evidence |
| --- | --- | --- | --- |
| `extra_css` / `nav` / `exclude_docs` has no effect | Key placed after a `[project.theme]` (or other `[project.*]`) header, so it became `theme.extra_css` | Put all plain `[project]` keys before the first sub-table | tested 0.1.1 |
| Everything after `[tool.x]` (or any table outside `[project]`) vanishes | Once a `[project]` table exists, Zensical reads only that table | Keep all settings under `[project]` | source, tested 0.1.1 |
| A nav entry shows a dead link | The nav names a file that does not exist; the build says "No issues found", even with `--strict` (a Markdown link to a missing page *is* reported) | Check every nav path; `lint_config.py` does | tested 0.1.1 |
| CSS / JS / logo / favicon missing in the browser (404) | `extra_css`, `extra_javascript`, `theme.logo` or `theme.favicon` names a file that is not in `docs_dir`; the build is silent | Paths are relative to `docs_dir` (`docs/stylesheets/x.css` → `stylesheets/x.css`) | tested 0.1.1 |
| `[project.plugins.audio]` (or `video`, `autoapi`, `nav-weight`) does nothing | These four must be configured as `mkdocs-audio`, `mkdocs-video`, `mkdocs-autoapi`, `mkdocs-nav-weight` | Rename the table | docs |
| A plugin option has no effect (`search.lang`, `glightbox.loop`, `tags.tags_file`, …) | Zensical accepts these options and ignores them without validation | Read the plugin's "Differences" in the docs; `lint_config.py` flags them | docs, source |
| Admonitions, tabs, details or task lists suddenly render as plain text | A `[project.markdown_extensions]` table (or list) replaces the default extension set instead of adding to it | Start from the full list in `assets/zensical.full.toml` and add to it, or delete the setting to get the defaults | tested 0.1.1, source |
| `hooks` do nothing | Listed as not yet supported; the key is accepted silently | Move the logic to CI or a supported plugin | docs, tested 0.1.1 |
| Palette colour not applied | `primary`/`accent` is not a built-in name (`teal-ish`, or `brown` as accent); the attribute is written and styles nothing | Use a documented colour, or `custom` plus CSS variables | docs, tested 0.1.1 |
| A plugin does nothing | Plugin is not in the supported list; Zensical ignores it, even with `--strict` | Check `plugins-extensions.md`; replace, drop or script around it | tested 0.1.1 |
| "Last updated" dates from git missing | `git-revision-date-localized` / `git-authors` / `git-committers` are planned, not implemented | Write dates in front matter or generate them in CI | docs, tested 0.1.1 |
| Instant navigation does not work | `navigation.instant` without `site_url` (no warning) | Set `site_url` | tested 0.1.1 |
| `search.share` / `search.suggest` do nothing | Not documented/implemented in 0.1.1 | Remove the flags | docs, field |
| A `--8<--` snippet include is silently not inserted | `pymdownx.snippets` paths resolve from the working directory | Run `zensical` from the project root, or set `base_path` | tested 0.1.1 |
| `.nav.yml` ignored | `awesome-nav` plugin not enabled | `[project.plugins.awesome-nav]` | docs, field |
| Edit/view button 404s | With a github.com or gitlab.com `repo_url` the default `edit_uri` is `edit/master/<docs_dir>` (`src/default/…` for bitbucket.org, none for other hosts) | `edit_uri = "edit/main/docs/"` | source |
| Tabs/steps look wrong | Python Markdown needs 4-space indentation; a column-0 code block between numbered items restarts the list at 1 | Indent bodies by four spaces; indent the code block under its step | docs (indent), field (restart) |
| Literal `[text](x)` became a broken link | Brackets parsed as link | Escape: `\[text](x)` (no warning then) | tested 0.1.1 |
| Page title is the file name | Page has no `# H1` and no nav/front-matter title | Always start a page with `# Title` (0.1.1 used the nav title in a test, docs warn about the file name) | docs, tested 0.1.1 |
| `magiclink` links point to the wrong repo | `user`/`repo` still `squidfunk/mkdocs-material` from the old config | Set your own values (or remove them) | field |

## Hard failures

| Symptom | Cause | Fix | Evidence |
| --- | --- | --- | --- |
| `could not render include … template not found … .icons/material/numeric-11-circle-outline.svg` | Front matter `icon:` (or a config icon like `toggle.icon` or `extra.social[].icon`) names an icon that does not exist | Use `scripts/find_icon.py` / the icon search; the material numeric set ends at `numeric-10` (+ `numeric-9-plus`); lucide has no numbers | tested 0.1.1 |
| `Error: 'exclude_docs' must be a str` | Array instead of a multi-line string (same for `draft_docs`, `not_in_nav`) | `exclude_docs = """\nfolder/\n"""` | tested 0.1.1 |
| `UserWarning: Unrecognised configuration name: 'x'`; with `--strict` the build ends in `RuntimeError: Configuration warnings in strict mode: …` (or `Error: … in strict mode` when `strict = true` is in the config) | Unknown top-level key (typo, or key outside `[project]`) | Fix the name; see `config.md` key list | tested 0.1.1 |
| `Error: unknown meta-descriptions option: enable_check` | Native plugins reject unknown option names | Fix the option (`enable_checks`) | tested 0.1.1 |
| `Missing required setting: site_name` | `site_name` absent | Add it | source |
| `Error: …/zensical.toml already exists.` | `zensical new` in a project that has one | Copy files by hand; `new` never overwrites | tested 0.1.1 |
| `llmstxt` fails | No `site_url` | Set it | docs |
| `RuntimeError: Aborted because --strict flag is set` | Content warnings listed above it: broken links or anchors | Fix each reported item; spans show file:line:col. A duplicate plugin ends instead in `Configuration warnings in strict mode: Plugin 'search' was specified multiple times…` | tested 0.1.1 |
| `docs_dir` / `site_dir` rejected (`site_dir and docs_dir must be different and must not contain one another`) | Empty or absolute `docs_dir`, a path outside the project, or one folder inside the other | Use sub-folders such as `docs` and `site` | source, tested 0.1.1 |
| `Error: Theme 'mkdocs' is not installed. Available themes are: …`, or `RuntimeError: syntax error: unknown statement trans (in 404.html…)` when the `mkdocs` package is installed as well | `theme.name` is `mkdocs` or `readthedocs`, or names a theme package that is not installed: Zensical renders only its own Material-based theme | Delete `name`; `variant = "classic"` gives the Material look | tested 0.1.1 (both outcomes), source |
| `Error: site_url must include a scheme and host` (same for `repo_url`) | URL written without `https://` | Write the full URL, e.g. `https://example.com/docs/` | tested 0.1.1 |
| `Error: Custom theme directory does not exist: …` | `theme.custom_dir` points at a missing folder | Create it or drop the key | tested 0.1.1 |
| `Error: Watch path does not exist: …` | A `watch` entry is missing | Fix or remove it | tested 0.1.1 |
| `Error: mkdocstrings plugin is enabled, but mkdocstrings is not installed` | Plugins that wrap a package need it installed (`mkdocstrings` handler, `markdown-exec`, the `mike` fork) | `pip install` it | tested 0.1.1 |

## Behaviour to remember

- `zensical.toml` beats `mkdocs.yml` when both exist [tested 0.1.1]; `!ENV` only works in YAML
  [docs]. A `-f` path decides the parser by extension.
- `serve` serves `draft_docs` pages; `build` omits them. When `site_url` has a path (`https://x.org/docs/`),
  `serve` answers `/` with a 302 to that path; with `https://x.org/` it serves `/` directly [tested 0.1.1].
  `serve --strict` is accepted but unsupported [docs].
- After upgrading, or when output looks stale: `zensical build --clean` [docs]. Do not cache on CI
  yet [docs].
- Mermaid.js is fetched from `unpkg.com` at view time, so diagrams need network access to that CDN;
  MathJax/KaTeX likewise unless self-hosted [tested bundle, docs]. Offline builds also disable
  instant navigation, analytics and fetch-based repo info [docs].
- Only English search UI; one `language` per site [docs].
- `privacy` plugin re-downloads assets on the first build; `optimize` needs `pngquant` for PNGs and
  is skipped in `serve` [docs].
- Directives need a Spark wheel (not on PyPI) and only warn when broken [docs].
- uv's symlink mode is unsupported; Python ≥ 3.11 is required [docs, PyPI].
- Content tabs with the **same label** switch together everywhere when `content.tabs.link` is on
  (e.g. every "Kotlin"/"Java" tab pair); groups with different labels stay independent
  [docs, field]. The remembered choice lives in browser storage (a private window forgets it when
  its last window closes) [field].
- Some Material-era admonition CSS may look different under the `modern` variant; use `classic`
  for pixel-identical migration [docs].
- Plugins listed twice: warning (error in strict). `search` is always on unless
  `[project.plugins.search] enabled = false` [docs, tested].
- `docs_dir = "."` is documented as unsupported; 0.1.1 builds it but copies `zensical.toml` and every
  other project file into `site/` [docs, tested 0.1.1].
- In TOML, `plugins` and `markdown_extensions` accept a table or a list; nested `pymdownx.x` /
  `zensical.x` tables are hoisted to extension names [source, tested 0.1.1].

## Debug routine

1. `zensical --version`; compare with the latest (`scripts/check_latest.py`).
2. `zensical build --clean --strict` and read the first warning, not the last.
3. `python3 scripts/lint_config.py zensical.toml` for the silent mistakes above.
4. Bisect: comment out plugins, then extensions, then overrides.
5. Reproduce in `zensical new repro` with only the failing setting before reporting upstream
   (`build-publish.md`, "Reporting a bug").
