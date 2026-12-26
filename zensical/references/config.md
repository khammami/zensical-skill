# Configuration reference (`zensical.toml`)

Snapshot: Zensical 0.1.8 (2026-12-24). Evidence tags: **[tested]** reproduced with `zensical
build`/`serve` on 0.1.8, **[docs]** stated by the official pages, **[source]** read from the 0.1.8
package and not run. A statement without a tag follows the docs: confirm it with
`scripts/lint_config.py` or a build before relying on it. Official pages: `setup/basics.md`,
`create-your-site.md`, `setup/validation.md`, `usage/*.md` (offline copies in
`official-docs/`).

## File discovery

- `zensical build|serve` use `zensical.toml` if it exists, otherwise `mkdocs.yml`, then `mkdocs.yaml` [source].
  If both exist, **`zensical.toml` wins** (verified). `-f PATH` picks a file; the extension
  decides the parser (`.toml` = Zensical TOML, anything else = MkDocs YAML).
- In TOML, put every setting under `[project]`. Sub-tables are `[project.theme]`,
  `[project.extra]`, `[project.plugins.<name>]`, `[project.markdown_extensions]`,
  `[project.validation]`. Bare top-level keys without a `[project]` header also work in 0.1.8, but
  once a `[project]` table exists nothing outside it is read [source, tested]. `plugins` and
  `markdown_extensions` accept a table or a list.
- `mkdocs.yml` keeps working unchanged (including `!ENV` and the
  `!!python/name:material.extensions.…` tags, which are mapped to `zensical.extensions.…`).
  `!ENV` has **no TOML equivalent**: put the value in CI (e.g. `sed`) or keep YAML.

## The TOML rule that bites

In TOML a key written after a `[project.something]` header belongs to that sub-table.
`extra_css` placed after `[project.theme]` silently becomes `theme.extra_css`: the build
passes, the CSS never loads (verified, no warning). Order the file like this:

1. all plain `[project]` keys (`site_name`, `nav`, `extra_css`, `exclude_docs`, …)
2. then `[project.theme]`, `[project.extra]`, `[project.plugins.*]`,
   `[project.markdown_extensions]`, `[project.validation]`

`scripts/lint_config.py` catches this and the other silent mistakes below.

## Skeleton to start from

```toml
[project]
site_name = "My docs"                    # only required setting
site_url = "https://example.com/docs/"   # needed for instant navigation, llmstxt, social cards
site_description = "…"
site_author = "…"
copyright = "Copyright &copy; 2026 …"
repo_url = "https://github.com/user/repo"
edit_uri = "edit/main/docs/"
nav = [
  { "Home" = "index.md" },
  { "Guide" = [ "guide/index.md", { "Install" = "guide/install.md" } ] },
]
extra_css = ["stylesheets/extra.css"]

[project.theme]
language = "en"
features = ["navigation.instant", "navigation.sections", "content.code.copy"]

[project.markdown_extensions]
admonition = {}
pymdownx.superfences = {}
```

`assets/zensical.full.toml` is a larger, commented, strict-build-verified example.

## `[project]` keys

| Key | Type / default | Notes |
| --- | --- | --- |
| `site_name` | str, **required** | Missing → `Missing required setting: site_name`. |
| `site_url` | str | Must include a scheme and host (`https://example.com/docs/`), else the build fails with `site_url must include a scheme and host`; a trailing `/` is added [tested]. Set it unless you build for offline use. Instant navigation, instant previews, custom error pages and `llmstxt` need it (`llmstxt` errors without it; instant navigation silently does nothing without it, tested). |
| `site_description`, `site_author` | str | `site_description` is the fallback `<meta name="description">` for pages without a front-matter `description`. |
| `copyright` | str | Footer text; HTML such as `&copy;` is allowed. |
| `docs_dir` | str, `docs` | Relative to the config file, inside the project, must exist. `.` is documented as unsupported (temporary limitation): 0.1.8 still builds it, but the whole project folder becomes docs and `zensical.toml` plus every other file is copied into `site/` [tested]. Use a sub-folder. |
| `site_dir` | str, `site` | Relative to the config file, inside the project. `site_dir` and `docs_dir` must differ and must not contain each other. |
| `use_directory_urls` | bool, `true` | `false` writes `page.html` instead of `page/index.html`; set to `false` automatically for offline builds. |
| `dev_addr` | str, `localhost:8000` | Preview server only. |
| `strict` | bool, `false` | Same as `--strict`. |
| `nav` | array | See "Navigation in TOML". Omit it to build the nav from the file tree. |
| `extra_css` | array of paths/URLs | Relative to `docs_dir`. |
| `extra_javascript` | array | Strings or `{ path = "x.js", type = "module", async = true, defer = true }`. |
| `extra_templates` | array | Extra template files to render. |
| `exclude_docs` | **multi-line string** | `.gitignore` syntax, see below. An array is an error: `'exclude_docs' must be a str`. Applies to pages and assets, for `build` and `serve`. |
| `draft_docs` | multi-line string | Pages (and assets) left out of `build` but served by `serve` with a draft notice. Drafts never appear in the auto-generated nav, even in preview; open them by URL or list them in an explicit `nav`. |
| `not_in_nav` | multi-line string | Page is still built and kept in search and the sitemap, but omitted from the auto-generated nav (an explicit `nav` can still list it; `awesome-nav` ignores this setting). |
| `watch` | array | Extra files/dirs `serve` watches (a change triggers a full rebuild). Already watched: `docs_dir`, theme files, snippets `base_path`/`auto_append`, macros and mkdocstrings paths. Symlinks are followed only inside watched directories. |
| `repo_url`, `repo_name`, `edit_uri`, `edit_uri_template` | str | `repo_url` needs a scheme and host like `site_url` [tested]. `content.action.edit` / `content.action.view` use them. **Default `edit_uri` is `edit/master/<docs_dir>` on GitHub/GitLab (`src/default/…` on Bitbucket)**: on a `main` branch set `edit_uri = "edit/main/docs/"` [tested]. |
| `validation` | table or `false` | See "Validation". |
| `hooks` | — | **Not supported** (MkDocs only). |
| `remote_branch`, `remote_name` | str | Accepted for compatibility; `gh-deploy` does not exist in Zensical. |

An unknown top-level key gives `UserWarning: Unrecognised configuration name: 'foo'`
(an error with `--strict`).

Pattern syntax for `exclude_docs` / `draft_docs` / `not_in_nav`:

```toml
exclude_docs = """
drafts/
*.tmp
/README.md
!/drafts/keep.md
"""
```

One pattern per line, resolved relative to `docs_dir`:

- leading `/` anchors to `docs_dir` (`/private.md` = root only); a name without `/` matches at
  any depth; trailing `/` matches a directory and its contents
- wildcards: `*.md`, `guides/**/*.md`
- `!pattern` reverses an earlier match; the **last matching pattern wins**, and negation only
  works within the same setting (an `exclude_docs` match cannot be undone from `not_in_nav`)
- blank lines and `#` comment lines are ignored; escape a literal leading `#` or `!` with `\`

Dotfiles, files inside dot directories and a top-level `templates/` are excluded by default
(restore with `!.*` / `!/templates/`). `exclude_docs` beats `draft_docs` and `not_in_nav`.

All settings currently live under `[project]`; upstream plans more scopes later and promises
automatic refactorings.

## `[project.theme]` keys

| Key | Notes |
| --- | --- |
| `variant` | `"modern"` (default) or `"classic"` (the Material for MkDocs look; use it when migrating or when custom CSS/JS depend on that look). `classic` also uses `material/…` icon defaults; `modern` uses `lucide/…`. |
| `language` | Default `en`; `direction` = `ltr`/`rtl`. Site search currently only supports English. |
| `features` | Array of feature flags, see `theme.md`. |
| `favicon`, `logo` | Paths relative to `docs_dir`. `[project.theme.icon] logo = "lucide/book-open"` uses a bundled icon instead. |
| `font` | `font.text`, `font.code` (Google Fonts), or `font = false` to disable autoloading. |
| `palette` | Table (single scheme) or array of tables (toggle), see `theme.md`. |
| `icon` | `[project.theme.icon]`: `logo`, `repo`, `edit`, `view`, `top`, `share`, `menu`, `alternate`, `search`, `close`, `previous`, `next`, `annotation`, `[…icon.tag]`, `[…icon.admonition]`. |
| `custom_dir` | Directory with template overrides (`customization.md`). |
| `name` | Selects a packaged theme extension (`name = "my_theme"`, entry-point group `mkdocs.themes`, see `customization.md`). Not needed for the built-in theme (internally still called `material`). |

## `[project.extra]`

`homepage`, `generator = false` (hide the "Made with Zensical" footer note), `alternate`
(language selector), `[[project.extra.social]]` (`icon`, `link`, optional `name`),
`[project.extra.status]` (front-matter `status:` ids → tooltip text),
`[project.extra.tags]` (tag → icon id), `[project.extra.annotate]` (extra Pygments selectors
for code annotations, e.g. `json = [".s2"]`), `[project.extra.analytics]`
(`provider = "google"`, `property = "G-…"`, optional `[project.extra.analytics.feedback]`
with `[[…ratings]]`), `[project.extra.consent]` (cookie banner), `polyfills`.

## Navigation in TOML

```toml
nav = [
  "index.md",                                             # title from the page
  { "Custom title" = "page.md" },
  { "Section" = [ "section/index.md", { "Sub" = "section/sub.md" } ] },
  { "External" = "https://example.com" },
]
```

- Titles come from, in order: the nav entry, front matter `title`, the first `# H1`. Keep an H1
  anyway. The docs list a limitation ("without H1 the file name becomes the h1"), but 0.1.8 used the
  nav title for the `<h1>` and `<title>` [tested]; a page with neither gets its capitalised file name.
- Keep `nav` entries and files in sync: a nav entry whose file does not exist is **not reported**, not even
  with `--strict`, and the navigation shows a dead link [tested]. Since 0.1.6 a leading `./` and doubled
  slashes resolve; `..`, `?query` and `#fragment` do not [tested]. `scripts/lint_config.py` checks all of it.
- Plugins `awesome-nav` (`.nav.yml`), `literate-nav` and `nav-weight` can drive the nav instead.

## Markdown extensions in TOML

Dotted keys keep it short; both forms below are equal.

```toml
[project.markdown_extensions]
admonition = {}
toc.permalink = true
pymdownx.highlight.anchor_linenums = true
pymdownx.superfences.custom_fences = [
  { name = "mermaid", class = "mermaid", format = "pymdownx.superfences.fence_code_format" },
]
pymdownx.tabbed.alternate_style = true
pymdownx.emoji.emoji_generator = "zensical.extensions.emoji.to_svg"
pymdownx.emoji.emoji_index = "zensical.extensions.emoji.twemoji"
pymdownx.tabbed.slugify.object = "pymdownx.slugs.slugify"   # !!python/object/apply
pymdownx.tabbed.slugify.kwds.case = "lower"
```

- `toc` and `tables` are always on; `pymdownx.superfences` is always added (a fallback is
  appended when you do not list it).
- **A `markdown_extensions` table or list REPLACES the default set; it does not add to it.** Omit the
  setting and Zensical enables the same list `zensical new` writes (abbr, admonition, attr_list,
  def_list, footnotes, md_in_html, toc.permalink, and pymdownx arithmatex, betterem, caret, details,
  emoji, highlight, inlinehilite, keys, magiclink, mark, smartsymbols, superfences with mermaid,
  tabbed, tasklist, tilde). Tested on 0.1.8: with only `abbr = {}` listed, admonitions and tabs
  stop rendering and show as plain text. To add one extension, start from the full list in
  `assets/zensical.full.toml` [tested, source].
- Zensical's own: `zensical.extensions.preview` (instant previews, see `theme.md`),
  `zensical.directives` (early access via Spark, see `studio-spark-directives.md`).
- Aliases `material.extensions.*` and `materialx.*` resolve to `zensical.extensions.*`.
- Details and the support matrix: `plugins-extensions.md`.

## Plugins in TOML

One table per plugin, named as in MkDocs (`mkdocs-audio`, `mkdocs-video`, … where the docs
say so). An empty table enables a plugin with defaults.

```toml
[project.plugins.search]                    # on by default; enabled = false turns it off
[project.plugins.tags]
[project.plugins.minify]
minify_html = true
[project.plugins.redirects.redirect_maps]
"old.md" = "new.md"
"guide.md#config" = "reference/config.md"
```

- **Unknown or unsupported plugins are silently ignored**, even with `--strict` (tested with made-up
  names; the docs say the same for `gen-files`). Check `plugins-extensions.md` before promising an
  effect.
- Natively implemented plugins validate options strictly (`unknown meta-descriptions option:
  enable_check` is a build error). The same plugin listed twice is a warning, except `blog`,
  `optimize`, `social`, `privacy`, `tags` and `rss`, which may repeat when `plugins` is written as an
  array (`[[project.plugins]]`, or `plugins = [ { blog = {…} }, … ]`); then every plugin goes in the
  array [tested, docs].
- The `material/` prefix (`material/search`) is accepted and stripped.

## YAML → TOML translation

| `mkdocs.yml` | `zensical.toml` |
| --- | --- |
| `site_name: X` | `[project]` → `site_name = "X"` |
| `nav: [- Home: index.md]` | `nav = [ { "Home" = "index.md" } ]` |
| `theme: {features: [a, b]}` | `[project.theme]` → `features = ["a", "b"]` |
| `theme: {palette: [- scheme: x]}` | `[[project.theme.palette]]` blocks |
| `theme.name: material` | drop it; use `variant = "classic"` for the old look |
| `markdown_extensions: [- admonition]` | `admonition = {}` |
| `- pymdownx.tabbed: {alternate_style: true}` | `pymdownx.tabbed.alternate_style = true` |
| `!!python/name:a.b.c` | `"a.b.c"` (a plain string) |
| `!!python/object/apply:f {kwds: {k: v}}` | `x.object = "f"` + `x.kwds.k = "v"` |
| `plugins: [- search, - tags]` | `[project.plugins.search]`, `[project.plugins.tags]` |
| `extra: {social: [- icon: …]}` | `[[project.extra.social]]` |
| `!ENV VAR` | no equivalent |
| multi-line `exclude_docs: \| …` | `exclude_docs = """…"""` |

## Validation and strict mode

Links and anchors are validated at build time by default:

```toml
[project.validation]
invalid_links = true
invalid_link_anchors = true
# deprecated checks, default false: unresolved_references, unresolved_footnotes,
# unused_definitions, unused_footnotes, shadowed_definitions, shadowed_footnotes
```

`[project] validation = false` turns everything off. `--strict` (or `strict = true`) reports
every issue, then stops with `Aborted because --strict flag is set` and exit code 1
(verified). Warnings carry file, line and column. Escape a literal bracket with `\[` so it
is not read as a link (verified: no warning).

## CLI (0.1.8)

```text
zensical new [DIRECTORY]                          # scaffold; never overwrites; errors if zensical.toml exists
zensical build [-f FILE] [-c|--clean] [-s|--strict]   # --clean clears the cache
zensical serve [-f FILE] [-a|--dev-addr IP:PORT] [-o|--open] [--external-origin URL]...
                                                  # --strict is accepted but "currently unsupported"
zensical --version
```

`serve` is a preview server only (not for production); it also serves `draft_docs` pages,
which `build` leaves out (verified). Removed MkDocs options: `--theme` (use `variant`),
`--use-directory-urls`, `--site-dir` (use the config), and the commands `gh-deploy`,
`get-deps`.
