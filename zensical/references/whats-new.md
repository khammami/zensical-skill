# What's new, release timeline, roadmap

Snapshot: **Zensical 0.1.8 (PyPI 2026-12-24)**, docs commit `aeb6f1f` (2026-12-17). This file is a
dated snapshot only: for anything newer run `python3 scripts/check_latest.py --log` and read the
release notes (`https://github.com/zensical/zensical/releases`, which
`https://zensical.org/docs/changelog/` redirects to). Zensical releases about once a week (seven
releases between 0.1.1 and 0.1.8), so assume this file is behind.

## Release timeline (PyPI upload dates)

Plugin entries up to 0.1.0 are the versions the official plugin page lists as "support added in";
later rows come from the release commits (checked against 0.1.1, 0.1.5, 0.1.7 and 0.1.8 where marked
"tested").

| Version | Date | Notable |
| --- | --- | --- |
| 0.0.0 | 2024-11-25 | first release |
| 0.0.3 | 2025-11-05 | `search`, `offline`, `section-index` |
| 0.0.11 | 2025-12-03 | `mkdocstrings` |
| 0.0.22 | 2026-02-11 | `autorefs` |
| 0.0.30 | 2026-03-28 | `mike` (via fork) |
| 0.0.35 | 2026-04-23 | `glightbox` |
| 0.0.40 | 2026-05-04 | `macros` |
| 0.0.41 | 2026-05-09 | `table-reader` |
| 0.0.47 | 2026-07-05 | `markdown-exec` |
| 0.0.58 | 2026-09-02 | `awesome-nav`, `literate-nav`, `meta`, `minify`, `redirects`, `tags` |
| 0.0.62 | 2026-09-13 | `callouts` |
| 0.0.64 | 2026-09-22 | `blog` |
| 0.0.65 | 2026-09-24 | `rss` |
| 0.0.66 | 2026-09-28 | `api-autonav`, `autoapi` |
| 0.0.67 | 2026-09-30 | `exclude`, `gh-admonitions`, `llmstxt`, `social` |
| 0.0.68 | 2026-10-05 | `audio`, `video` |
| 0.0.69 | 2026-10-08 | `markdownextradata`, `nav-weight` |
| 0.0.71 | 2026-10-16 | `include-markdown` |
| 0.0.72 | 2026-10-23 | `privacy` |
| 0.0.73 | 2026-10-26 | bug-fix release |
| 0.0.74 | 2026-10-30 | `optimize` |
| **0.1.0** | 2026-11-05 | Closes major MkDocs compatibility gaps; starts a three-month beta before stable; introduces the optional products Studio (editor extension, left beta) and Spark (Community tier opened to individuals); "Zensical will always be free" (release notes, issue #948) |
| **0.1.1** | 2026-11-10 | `meta-descriptions` plugin; first `0.1.x` patch |
| 0.1.2 | 2026-11-17 | `llmstxt` `preprocess` function (tested); fixes: double-escaped meta descriptions, brackets in edit URIs, blog links in excerpts and archives |
| 0.1.3 | 2026-11-20 | `git-revision-date-localized` plugin; `serve --external-origin` for reverse proxies (both tested); llms.txt entity fixes |
| 0.1.4 | 2026-11-27 | Windows fixes (edit URIs, git dates); reader view hides inline icons and emoji |
| 0.1.5 | 2026-12-02 | `git-authors` plugin (tested) |
| 0.1.6 | 2026-12-08 | Missing Markdown images are now reported and abort `--strict` (tested); `nav` paths with `./` or `//` resolve like MkDocs (tested); file-discovery and watcher errors now propagate |
| 0.1.7 | 2026-12-17 | `mkdocs-jupyter` plugin, notebook cells as native code blocks (tested); nav links to blog posts resolve; `<noscript>` kept by minify; `rss` warns on shallow repositories |
| 0.1.8 | 2026-12-24 | `optimize` no longer skipped during `serve` (tested); math blocks stop at blank lines; video `poster` handled; site authorship data shared across pages |

Python ≥ 3.11 is required (PyPI metadata). The 0.x line may still change public APIs with a migration
path; strict semantic versioning starts at 1.0.

## Docs changes after 0.1.1

- 2026-11-20 to 2026-12-17: the plugin page gained `git-revision-date-localized`, `git-authors`,
  `mkdocs-jupyter`, how to run several instances of a plugin, and the `llmstxt` `preprocess`
  difference; the preview page gained reverse proxies (`--external-origin`). Those two pages are the
  only documentation changes in that span (the other two changed files are site styling and a banner).
- 2026-11-13: Mermaid customisation is documented via front matter inside a diagram's fence
  (`config: theme: base, themeVariables: …`); the old custom `mermaid.mjs`/ELK-layout example was removed.
  The Lucide shortcode form is `:lucide-<name>:` (a typo in the docs said `:simple-…`).
- Pages the docs flag as new: Directives, Front matter, Blog, Redirects.
- The docs still say images are copied unoptimised during `serve`; 0.1.8 changed that.

## Roadmap items named in the docs (no dates promised)

- Plugins: `git-committers` (planned); public backlog at `github.com/orgs/zensical/projects/2`.
- A **Module API** so the community can write native extensions (first as early access in Spark);
  today Zensical runs no third-party MkDocs plugin. The config scope `plugins` will be renamed when the
  module system lands, with automatic refactorings.
- Native **versioning** (replacing `mike`), more flexible **blogging**, a **component system** for themes,
  managing **variants** without `!ENV` (Directives are the first step), a CommonMark-based parser,
  Zensical's own Python Markdown parser published as open source and used for build-time validation.
- Studio in more editors (JetBrains IDEs, Neovim) and as the migration assistant to `zensical.toml`.
- Lifting limitations: `docs_dir = "."`, uv symlink mode, `serve --strict`, stale-cache `--clean` runs.

## Checking for newer features, fast

1. `python3 scripts/check_latest.py` → latest PyPI version/date vs this snapshot.
2. If it is newer: read the release notes, or the commit subjects the script prints (`--log`).
3. `python3 scripts/fetch_docs.py --diff` (or the live docs) to see doc pages changed since the bundled
   commit; `--grep word` searches the fresh clone.
4. Tell the user which source the answer came from (live page, fresh clone or bundled snapshot).
