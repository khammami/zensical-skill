# Pitfalls: symptom, cause, fix

Evidence tags: **[tested 0.1.8]** reproduced with `zensical build`/`serve` on 0.1.8 (2026-12) by the
checks in `tests/behaviour/run.py` of the skill's repository; **[docs]** stated in the official docs
(commit aeb6f1f, 2026-12-17); **[source]** read from the 0.1.8 package, not run; **[field]** reported
by users on 0.0.7x, not re-tested (re-verify before asserting). A tag with a version number inside
a row means "first seen on that release". `scripts/lint_config.py` detects the config items
automatically.

## Silent failures (build passes, feature missing)

| Symptom | Cause | Fix | Evidence |
| --- | --- | --- | --- |
| `extra_css` / `nav` / `exclude_docs` has no effect | Key placed after a `[project.theme]` (or other `[project.*]`) header, so it became `theme.extra_css` | Put all plain `[project]` keys before the first sub-table | tested 0.1.8 |
| Everything after `[tool.x]` (or any table outside `[project]`) vanishes | Once a `[project]` table exists, Zensical reads only that table | Keep all settings under `[project]` | source, tested 0.1.8 |
| A nav entry shows a dead link | The nav names a file that does not exist; the build says "No issues found", even with `--strict` (a Markdown link to a missing page *is* reported). Since 0.1.6 a leading `./` and doubled separators in a nav path are normalised and resolve; `..`, `?query` and `#fragment` are **not** resolved and stay dead `.md` links | Check every nav path (plain `folder/page.md`); `lint_config.py` does | tested 0.1.8 |
| An image is broken in the browser | The Markdown image file does not exist. Since 0.1.6 the build prints "image does not exist … 1 issue found" (exit 0) and `--strict` aborts. Older releases said nothing. Images written as raw HTML `<img>` are not checked | Fix the path (relative to the page); use `--strict` in CI | tested 0.1.8 |
| CSS / JS / logo / favicon missing in the browser (404) | `extra_css`, `extra_javascript`, `theme.logo` or `theme.favicon` names a file that is not in `docs_dir`; the build is silent | Paths are relative to `docs_dir` (`docs/stylesheets/x.css` → `stylesheets/x.css`) | tested 0.1.8 |
| `[project.plugins.audio]` (or `video`, `autoapi`, `nav-weight`, `jupyter`) does nothing | These five must be configured as `mkdocs-audio`, `mkdocs-video`, `mkdocs-autoapi`, `mkdocs-nav-weight`, `mkdocs-jupyter` | Rename the table | docs, tested 0.1.8 (audio, jupyter) |
| A plugin option has no effect (`search.lang`, `glightbox.loop`, `tags.tags_file`, …) | Zensical accepts these options and ignores them without validation | Read the plugin's "Differences" in the docs; `lint_config.py` flags them | docs, source, tested 0.1.8 |
| Admonitions, tabs, details or task lists suddenly render as plain text | A `[project.markdown_extensions]` table (or list) replaces the default extension set instead of adding to it | Start from the full list in `assets/zensical.full.toml` and add to it, or delete the setting to get the defaults | tested 0.1.8, source |
| `hooks` do nothing | Listed as not yet supported; the key is accepted silently | Move the logic to CI or a supported plugin | docs, tested 0.1.8 |
| Palette colour not applied | `primary`/`accent` is not a built-in name (`teal-ish`, or `brown` as accent); the attribute is written and styles nothing | Use a documented colour, or `custom` plus CSS variables | docs, tested 0.1.8 |
| A plugin does nothing | Plugin is not in the supported list; Zensical ignores it, even with `--strict` | Check `plugins-extensions.md`; replace, drop or script around it | tested 0.1.8 |
| "Last updated" dates or authors from git are missing or wrong | (a) Zensical older than 0.1.3 / 0.1.5, which added `git-revision-date-localized` / `git-authors`; (b) the plugin is not enabled; (c) **the CI checkout is shallow** (GitHub's default `actions/checkout` is depth 1): the build only warns "shallow repository … dates may be incomplete" and shows the newest commit's date for every page, so the dates are silently wrong. `git-committers` is the only git plugin still planned | Upgrade, enable `[project.plugins.git-revision-date-localized]`, give the job the full history (`fetch-depth: 0`); or write dates in front matter | tested 0.1.8, docs |
| Instant navigation does not work | `navigation.instant` without `site_url` (no warning) | Set `site_url` | tested 0.1.8 |
| `search.share` / `search.suggest` do nothing | Not in the 0.1.8 docs, no known implementation | Remove the flags | docs, field |
| A `--8<--` snippet include is silently not inserted | `pymdownx.snippets` paths resolve from the working directory, so a build started from another folder (`zensical build -f ../zensical.toml`) inserts nothing and reports nothing. The extension is also **not** in the default set | Run `zensical` from the project root, or set `base_path`; enable `pymdownx.snippets` inside a full extension list (row above on extensions) | tested 0.1.8 |
| `.nav.yml` ignored | `awesome-nav` plugin not enabled | `[project.plugins.awesome-nav]` | docs, field |
| Edit/view button 404s | With a github.com or gitlab.com `repo_url` the default `edit_uri` is `edit/master/<docs_dir>` (`src/default/…` for bitbucket.org, none for other hosts) | `edit_uri = "edit/main/docs/"` | tested 0.1.8 |
| Tabs/steps look wrong | Python Markdown needs 4-space indentation; a column-0 code block between numbered items restarts the list at 1 | Indent bodies by four spaces; indent the code block under its step | docs (indent), field (restart) |
| Literal `[text](x)` became a broken link | Brackets parsed as link | Escape: `\[text](x)` (no warning then) | tested 0.1.8 |
| Page title is the file name | Page has no `# H1` and is not in the nav (file name, capitalised). With a nav title, 0.1.8 uses the nav title for the `<h1>` and `<title>`, although the docs say the file name | Always start a page with `# Title` | docs, tested 0.1.8 |
| `magiclink` links point to the wrong repo | `user`/`repo` still `squidfunk/mkdocs-material` from the old config | Set your own values (or remove them) | field |

## Hard failures

| Symptom | Cause | Fix | Evidence |
| --- | --- | --- | --- |
| `could not render include … template not found … .icons/material/numeric-11-circle-outline.svg` | Front matter `icon:` (or a config icon like `toggle.icon` or `extra.social[].icon`) names an icon that does not exist | Use `scripts/find_icon.py` / the icon search; the material numeric set ends at `numeric-10` (+ `numeric-9-plus`); lucide has no numbers | tested 0.1.8 |
| `Error: 'exclude_docs' must be a str` | Array instead of a multi-line string (same for `draft_docs`, `not_in_nav`) | `exclude_docs = """\nfolder/\n"""` | tested 0.1.8 |
| `UserWarning: Unrecognised configuration name: 'x'`; with `--strict` the build ends in `RuntimeError: Configuration warnings in strict mode: …` (or `Error: … in strict mode` when `strict = true` is in the config) | Unknown top-level key (typo, or key outside `[project]`) | Fix the name; see `config.md` key list | tested 0.1.8 |
| `Error: unknown meta-descriptions option: enable_check` | Native plugins reject unknown option names | Fix the option (`enable_checks`) | tested 0.1.8 |
| `Error: Missing required setting: site_name` | `site_name` absent | Add it | tested 0.1.8 |
| `Error: …/zensical.toml already exists.` | `zensical new` in a project that has one | Copy files by hand; `new` never overwrites | tested 0.1.8 |
| `llmstxt` fails (`llmstxt requires site_url`, or `llmstxt preprocess script not found: …`) | No `site_url`, or `preprocess` names a script that does not exist (path relative to the config file) | Set it; fix the path | tested 0.1.8 |
| `RuntimeError: [optimize] failed to optimize assets/images/favicon.png: PNG optimization requires pngquant to be installed and available on PATH` | `optimize` is enabled and `pngquant` is not on `PATH`. It fails **even if the project has no PNG**: the theme's own favicon is one | Install `pngquant` (Docker image, CI step), or set `optimize_png = false` | tested 0.1.8 |
| `Error: mkdocs-jupyter is enabled, but notebook support is not installed. nbconvert and jupytext must be installed…` | `mkdocs-jupyter` without its runtime; `ipykernel` is only needed to execute notebooks | `pip install "nbconvert>=7.2.9,<8" "jupytext>=1.13.8,<2"` | tested 0.1.8 |
| `RuntimeError: git-revision-date-localized: …; fallback_to_build_date can be enabled…: shallow repository …` | A git plugin on a shallow clone **with `--strict`** (warning becomes error) | `fetch-depth: 0` in CI (or `git fetch --unshallow`); the option `fallback_to_build_date = true` swaps the error for the build date instead | tested 0.1.8, docs |
| `Error: Plugin entries must be names or single-entry mappings` (or a TOML "declare twice" error) | Mixed the `[[project.plugins]]` array form with a `[project.plugins.NAME]` table | Put every plugin into the array when you need several instances of `blog`, `optimize`, … | tested 0.1.8 |
| `RuntimeError: Aborted because --strict flag is set` | Content warnings listed above it: broken links, missing images or anchors | Fix each reported item; spans show file:line:col. A duplicate plugin ends instead in `Configuration warnings in strict mode: Plugin 'search' was specified multiple times…` | tested 0.1.8 |
| `docs_dir` / `site_dir` rejected (`site_dir and docs_dir must be different and must not contain one another`) | Empty or absolute `docs_dir`, a path outside the project, or one folder inside the other | Use sub-folders such as `docs` and `site` | source, tested 0.1.8 |
| `Error: Theme 'mkdocs' is not installed. Available themes are: …`, or `RuntimeError: syntax error: unknown statement trans (in 404.html…)` when the `mkdocs` package is installed as well | `theme.name` is `mkdocs` or `readthedocs`, or names a theme package that is not installed: Zensical renders only its own Material-based theme | Delete `name`; `variant = "classic"` gives the Material look | tested 0.1.8 (first outcome), 0.1.1 (second), source |
| `Error: site_url must include a scheme and host` (same for `repo_url`) | URL written without `https://` | Write the full URL, e.g. `https://example.com/docs/` | tested 0.1.8 |
| `Error: Custom theme directory does not exist: …` | `theme.custom_dir` points at a missing folder | Create it or drop the key | tested 0.1.8 |
| `Error: Watch path does not exist: …` | A `watch` entry is missing | Fix or remove it | tested 0.1.8 |
| `Error: mkdocstrings plugin is enabled, but mkdocstrings is not installed` | Plugins that wrap a package need it installed (`mkdocstrings` handler, `markdown-exec`, the `mike` fork) | `pip install` it | tested 0.1.8 |

## Behaviour to remember

- `zensical.toml` beats `mkdocs.yml`, which beats `mkdocs.yaml`, when several exist [tested 0.1.8];
  `!ENV` only works in YAML [docs]. A `-f` path decides the parser by extension.
- `serve` serves `draft_docs` pages; `build` omits them [tested 0.1.8 for build]. When `site_url`
  has a path (`https://x.org/docs/`), `serve` answers `/` with a 302 to that path; with
  `https://x.org/` it serves `/` directly [tested 0.1.8]. `serve --strict` is accepted but
  unsupported [docs].
- Behind a reverse proxy (dev containers, Traefik, nginx), no external URL is allowed by default:
  pass `zensical serve --external-origin https://docs.example.com` (scheme and host, plus port if
  needed, no path; repeatable; since 0.1.3). The proxy must forward the browser's `Host` and
  WebSocket `Origin` headers and support WebSocket upgrades (live reload); it talks plain HTTP to
  Zensical. A proxy on another machine or container needs `--dev-addr 0.0.0.0:8000`. A path
  prefix comes from `site_url`, not from the flag. The flag checks hosts and origins only, it does
  **not** authenticate anyone, so keep the preview private [docs; flag listed in `serve --help`,
  tested 0.1.8].
- After upgrading, or when output looks stale: `zensical build --clean` [docs]. Do not cache on CI
  yet [docs].
- Mermaid.js is fetched from `unpkg.com` at view time, so diagrams need network access to that CDN;
  MathJax/KaTeX likewise unless self-hosted [docs, tested 0.1.8: the bundle references
  `unpkg.com/mermaid@12`]. Offline builds also disable
  instant navigation, analytics and fetch-based repo info [docs].
- Only English search UI; one `language` per site [docs].
- `privacy` plugin re-downloads assets on the first build. `optimize` needs `pngquant` for PNGs
  (see the hard failure above). The docs still say images are copied unoptimised during `serve`;
  since 0.1.8 `serve` optimises them too [tested 0.1.8].
- Directives need a Spark wheel (not on PyPI) and only warn when broken [docs].
- uv's symlink mode is unsupported; Python ≥ 3.11 is required [docs, PyPI].
- Content tabs with the **same label** switch together everywhere when `content.tabs.link` is on
  (e.g. every "Kotlin"/"Java" tab pair); groups with different labels stay independent
  [docs, field]. The remembered choice lives in browser storage (a private window forgets it when
  its last window closes) [field].
- Some Material-era admonition CSS may look different under the `modern` variant; use `classic`
  for pixel-identical migration [docs].
- Plugins listed twice: warning (error in strict). Exception: `blog`, `optimize`, `social`,
  `privacy`, `tags` and `rss` may repeat, written as a `[[project.plugins]]` array
  [tested 0.1.8]. `search` is always on unless `[project.plugins.search] enabled = false`
  [docs, tested].
- `docs_dir = "."` is documented as unsupported; 0.1.8 builds it but copies `zensical.toml` and every
  other project file into `site/` [docs, tested 0.1.8].
- In TOML, `plugins` and `markdown_extensions` accept a table or a list; nested `pymdownx.x` /
  `zensical.x` tables are hoisted to extension names [source, tested 0.1.8].

## Debug routine

1. `zensical --version`; compare with the latest (`scripts/check_latest.py`).
2. `zensical build --clean --strict` and read the first warning, not the last.
3. `python3 scripts/lint_config.py zensical.toml` for the silent mistakes above.
4. Bisect: comment out plugins, then extensions, then overrides.
5. Reproduce in `zensical new repro` with only the failing setting before reporting upstream
   (`build-publish.md`, "Reporting a bug").
