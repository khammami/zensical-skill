# Migrating from MkDocs / Material for MkDocs

Snapshot: Zensical 0.1.8 (2026-12-24). Official pages: `official-docs/compatibility/mkdocs/` (`migration.md`,
`index.md`, `plugins.md`, `mike.md`). Behaviour below was tested on 0.1.8.

## Key promise: gradual and reversible

Zensical reads the existing `mkdocs.yml`; the same project builds with either tool:

```sh
mkdocs build
zensical build          # picks up mkdocs.yml when there is no zensical.toml
```

Tested: a `mkdocs.yml` with `theme: name: material` and
`!!python/name:material.extensions.emoji.twemoji` tags built clean with `--strict`
(`material.extensions.*` / `materialx.*` are mapped to `zensical.extensions.*`).
`!ENV` works in `mkdocs.yml` only. If **both** `zensical.toml` and `mkdocs.yml` exist,
`zensical.toml` wins, so do not leave a stray one around while comparing builds.
Moving to `zensical.toml` is optional; Studio will eventually automate it.

## Recommended path

1. Keep the MkDocs production deploy as is.
2. Install Zensical in a venv (`pip install zensical`, Python ≥ 3.11) and run
   `zensical build --clean --strict` on the unchanged repo. Fix what it reports.
3. Compare pages, nav, search and customisations (use `variant = "classic"` for an identical
   look: in YAML `theme: {variant: classic}` is not needed, it is a Zensical-only key; to add
   it while staying MkDocs-compatible, check that `mkdocs` ignores it, or only do this once the
   switch is final).
4. Verify **every plugin** is in the supported list (`plugins-extensions.md`): unsupported
   plugins are silently ignored, so the build "succeeds" while features vanish
   (`gen-files`, `git-committers`, custom plugins). Since 0.1.3 / 0.1.5 / 0.1.7 the git date, git
   author and Jupyter plugins are native, so check the user's Zensical version.
5. Switch local and CI commands; keep `requirements`/`pyproject.toml` explicit (there is no
   `get-deps`).

## What differs

| MkDocs | Zensical |
| --- | --- |
| `hooks:` | not supported (silently dropped from behaviour; move logic to plugins/scripts) |
| `mkdocs build --theme`, `--use-directory-urls`, `--site-dir` | not supported; use `theme.variant`, `use_directory_urls`, `site_dir` |
| `mkdocs gh-deploy` | not provided; publish with CI (`build-publish.md`) |
| `mkdocs get-deps` | not provided; declare dependencies in `pyproject.toml`/`requirements.txt` |
| `mkdocs serve --strict` | accepted, but "currently unsupported" in `serve` (use `build --strict` in CI) |
| Jinja2 templates | **MiniJinja**: no arbitrary Python calls; use filters/tests |
| Python plugins (any) | only the native list; the rest is ignored |
| `search` plugin options `lang`, `pipeline`, `fields`, … | ignored (`theme.language` decides) |
| `mike` | needs the squidfunk fork (`pip install git+https://github.com/squidfunk/mike.git`) |
| `mkdocs-material` package | not needed; `pymdown-extensions` is installed with Zensical |
| `social`, `optimize`, `privacy`, `tags`, `blog`, … | native versions; check "Differences" per plugin |
| `git-revision-date-localized`, `git-authors`, `mkdocs-jupyter` | native since 0.1.3 / 0.1.5 / 0.1.7. The git ones need a repository with full history; Jupyter needs `nbconvert` and `jupytext` |

Material overrides: templates adapted for MiniJinja since **Material for MkDocs 9.6.18**; overrides
based on that or newer generally work, older ones need a pass (replace Python calls with
filters, rebuild and look at every overridden block).

## Config translation to `zensical.toml`

See the table in `config.md`. Short list of traps when converting by hand:

- Everything under `[project]`; plain keys **before** any `[project.*]` sub-table.
- `exclude_docs` / `draft_docs` / `not_in_nav` stay multi-line strings.
- Python object tags become strings (`"pymdownx.slugs.slugify"`); `!!python/object/apply` becomes
  `x.object = …` + `x.kwds.…`.
- `theme.name: material` is dropped; add `variant = "classic"`.
- `!ENV` has no equivalent: write the value, or `sed` a placeholder in CI.
- `material/` icon paths keep working; `extra.social`, `extra.alternate`, `extra.status`,
  `extra.tags`, `extra.analytics`, `extra.consent` carry over as tables.
- Keep `site_url`; instant navigation/previews and `llmstxt` need it.
- Add an explicit `edit_uri = "edit/main/docs/"` if the repo uses `main` (default is `master`).
- `pymdownx.magiclink` `user`/`repo` may still point to `squidfunk/mkdocs-material`.
- Features that are not documented in Zensical 0.1.8 (`search.share`, `search.suggest`) do
  nothing; remove them to avoid confusion.
- Unknown top-level keys warn (error in `--strict`); known MkDocs-only keys such as `hooks`
  are listed as unsupported.

## Checklist before declaring a migration done

- [ ] `zensical build --clean --strict` exits 0 on a clean checkout (CI too)
- [ ] every `plugins:` entry is supported, or its loss is accepted
- [ ] site compared page by page (nav order, search results, icons, tabs, annotations)
- [ ] external assets (Mermaid from unpkg, Google Fonts, MathJax CDN) acceptable, or self-hosted
      (`privacy` plugin / `font = false`)
- [ ] redirects (`redirects` plugin) for any moved URLs; sitemap and `site_url` correct
- [ ] CI uses `pip install zensical` (or a pinned `zensical==X.Y.Z`), no leftover `mkdocs gh-deploy`
- [ ] `site/` output not committed; `.gitignore` updated

## Docs site tips from the field (user-reported, Zensical 0.0.7x; re-test on newer versions)

- A page with front-matter `icon:` pointing to a non-existent icon **fails the build** (tested
  on 0.1.8); an inline `:material-nope:` just stays text.
- `.nav.yml` files are only read when the `awesome-nav` plugin is enabled.
- Unsupported plugin entries produce no warning, so grep the output for the feature (e.g. "last
  updated" dates) before shipping.
