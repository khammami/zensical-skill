# Plugins and Markdown extensions

Snapshot: Zensical 0.1.8 (2026-12-24). Authoritative source: `official-docs/compatibility/mkdocs/plugins.md`
(full settings tables per plugin: `grep -n -A30 '^### `NAME`'`). Markdown extensions:
`official-docs/compatibility/markdown/`.

## How plugins work in Zensical

- Zensical **re-implements** a fixed list of plugins natively (Rust/Python rewrites, no
  MkDocs plugin packages needed, except where noted). It does not import or run any other
  plugin.
- `zensical.toml`: one table per plugin, `[project.plugins.NAME]` (empty table = enable with
  defaults); a list such as `plugins = ["search", {tags = {}}]` under `[project]` is accepted
  too, and its entries are validated like table entries [tested 0.1.8]. `mkdocs.yml`: the usual
  `plugins:` list.
- **Unsupported plugins are silently ignored**, even with `--strict` (made-up names tested on
  0.1.8; the docs say the same for `gen-files`). Always check the table below before telling a
  user that a plugin will do something.
- Supported plugins **reject unknown option names** with an error (`unknown X option: y`),
  while options the docs mark as "ignored" (for example `search.lang`, `glightbox.loop`,
  `tags.tags_file`, `mkdocstrings.watch`) are accepted silently and do nothing.
  `scripts/lint_config.py` reports them, using the installed version's table.
- Duplicate entries: warning (error with `--strict`); only one configuration is used
  [tested 0.1.8]. **Exception: several instances** of `blog`, `optimize`, `social`, `privacy`,
  `tags` and `rss` are allowed (see "Several instances" below). A `material/` prefix is stripped
  from every plugin name (`material/search` = `search`) [source]; `social/…`, `privacy/…` and
  `optimize/…` name additional instances.
- `search` is enabled even when not listed.
- **Five plugins must be configured under their package-style name; the short name is silently
  ignored** (docs: "must be configured as"): `mkdocs-audio`, `mkdocs-video`, `mkdocs-autoapi`,
  `mkdocs-nav-weight`, `mkdocs-jupyter` [tested 0.1.8 for audio and jupyter].
- Zensical Studio gives completion/validation for plugin options (`studio-spark-directives.md`).

## Supported plugins (0.1.8)

"Since" = first Zensical release with support (upgrade if the user runs older).

| Plugin | Since | What it does | Differences worth knowing |
| --- | --- | --- | --- |
| `api-autonav` | 0.0.66 | API reference pages + nav for Python modules via mkdocstrings | `modules`, `exclude`, `nav_section_title`, `api_root_uri`, … |
| `audio` (`mkdocs-audio`) | 0.0.68 | `<audio>` embeds: `![type:audio](file.mp3)` | `mark`, `audio_type`, `audio_controls`, … |
| `autoapi` (`mkdocs-autoapi`) | 0.0.66 | Discover sources, generate API pages | `autoapi_dir`, `autoapi_root`, `autoapi_ignore`, … |
| `autorefs` | 0.0.22 | `[text][identifier]` cross-references | `link_titles`/`strip_title_tags` depend on `navigation.instant.preview` / `content.tooltips` |
| `awesome-nav` | 0.0.58 | `.nav.yml` per directory | No extglob; `not_in_nav` is not applied (hide pages in `.nav.yml`). A `.nav.yml` is ignored unless this plugin is enabled |
| `blog` | 0.0.64 | Posts, archives, categories, authors, pagination | Custom Python callables unsupported (built-in strategies only) |
| `callouts` | 0.0.62 | Obsidian callouts as admonitions | Enables `pymdownx.quotes` callouts; ignores `aliases`, `breakless_lists`, `title_from_first_bold` |
| `exclude` | 0.0.67 | Exclude files by glob/regex | `*` also matches `/`, `**` recursive, `{a,b}`; invalid globs rejected |
| `gh-admonitions` | 0.0.67 | GitHub alerts as admonitions | `IMPORTANT`/`CAUTION` use default style |
| `git-authors` | 0.1.5 | Page and site authors from `git blame`: `{{ git_page_authors }}`, `{{ git_site_authors }}` in Markdown, plus `git_info` in templates | Needs **full git history**: a shallow clone gives a warning and incomplete authors (CI: `fetch-depth: 0`). `href` takes only `{email}` and `{name}`; generated pages get no page authors |
| `git-revision-date-localized` | 0.1.3 | "Last updated" / "created" dates from git history | `type`: `date`, `datetime`, `iso_date`, `iso_datetime`, `timeago`, `custom`. ICU instead of Babel (wording can differ); same shallow-clone warning, so CI needs `fetch-depth: 0` |
| `glightbox` | 0.0.35 | Image lightbox | Ignores `touchNavigation`, `loop`, `effect`, `slide_effect`, `zoomable`, `draggable`, `background`, `shadow` |
| `include-markdown` | 0.0.71 | `{% include-markdown "f.md" %}` | Converted to Snippets: per-include args, `start`/`end`, `heading_offset`, `rewrite_relative_urls`, globs, `cache` are ignored; paths relative to `docs_dir` (`./`/`../` = relative to the including file); includes outside `docs_dir` must be in `watch` |
| `jupyter` (**`mkdocs-jupyter`**) | 0.1.7 | Renders `.ipynb` notebooks (and `.py`/`.md` through Jupytext) as pages, saved outputs kept | Configure as `[project.plugins.mkdocs-jupyter]`; `[project.plugins.jupyter]` is silently ignored. Install `pip install "nbconvert>=7.2.9,<8" "jupytext>=1.13.8,<2"` (no runtime = build error); `ipykernel` only to execute (`execute = true`, trusted notebooks only). Only notebooks inside `docs_dir`; no `execute_include` |
| `literate-nav` | 0.0.58 | Nav from a Markdown list | – |
| `llmstxt` | 0.0.67 | `llms.txt` + per-page Markdown copies | **Requires `site_url`**; `preprocess` (since 0.1.2) = path to a script defining `preprocess(html, output)`: it gets the page HTML as a **`str`** (not `BeautifulSoup`) and the page's `.md` path, and **returns** the HTML to convert [tested 0.1.8]; a missing script is a build error; `full_output` must be a relative path inside `site_dir`; `content.action.copy` adds "Copy as Markdown" |
| `macros` | 0.0.40 | Jinja variables/macros in Markdown | New environment per page (no cross-page state); only `define_env` hook; no `env.render`/`env.markdown`; limited `page` object; `include_yaml` list-of-mappings form not accepted |
| `markdown-exec` | 0.0.47 | Execute fenced code, embed output | Install the package: `pip install markdown-exec` |
| `markdownextradata` | 0.0.69 | Project settings/`extra` in Markdown via Jinja | Data outside project root skipped; YAML via SafeLoader (no `!!python/*`) |
| `meta` | 0.0.58 | Shared front matter per directory (`meta.yml`) | No custom YAML tags |
| `meta-descriptions` | 0.1.1 | Generates `<meta name="description">` from the first intro paragraph before any H2–H6 | Options `enabled`, `export_csv`, `quiet`, `enable_checks`, `min_length` (50), `max_length` (160), `trim`, `fallback_if_short`; explicit descriptions win; a typo like `enable_check` is a build error |
| `mike` | 0.0.30 | Versioned docs | Needs the compatible fork: `pip install git+https://github.com/squidfunk/mike.git`; ignores `css_dir`/`javascript_dir`; native versioning planned |
| `minify` | 0.0.58 | Minify HTML/JS/CSS | Unparsable assets are kept as is; extra options `minify_inline_js`, `minify_inline_css` |
| `mkdocstrings` | 0.0.11 | API docs from source | Install the handler (`pip install mkdocstrings-python`); sources outside the project are not watched; ignores `watch` |
| `nav-weight` (`mkdocs-nav-weight`) | 0.0.69 | Nav order/titles/visibility from page metadata | Applied after other nav plugins |
| `offline` | 0.0.3 | Search works from `file://` | Set `use_directory_urls = false` (done automatically for offline builds) |
| `optimize` | 0.0.74 | PNG/JPEG optimisation | **PNG needs `pngquant` on `PATH`, otherwise the build fails** (even with no PNG of your own: the theme favicon is one) [tested 0.1.8]; set `optimize_png = false` to skip PNGs. Several instances allowed. The docs say images are not optimised during `serve`; since 0.1.8 they are [tested 0.1.8] |
| `privacy` | 0.0.72 | Self-host external assets, annotate external links | `assets_fetch_dir` must be a non-empty path relative to `site_dir`; first build downloads assets again |
| `redirects` | 0.0.58 | Old URLs keep working | **Anchor redirects supported** (`"guide.md#old" = "ref.md#new"`) via `redirect.json` |
| `rss` | 0.0.65 | RSS/JSON feeds | Ignores `cache_dir`, `use_material_social_cards` |
| `search` | 0.0.3 | Full-text search (on by default) | Only `enabled` and `separator` matter; ignores `lang`, `pipeline`, `fields`, `indexing`, `jieba_dict*`, `min_search_length`, `prebuild_index` |
| `section-index` | 0.0.3 | Native; entry is ignored | Use `navigation.indexes` feature |
| `social` | 0.0.67 | Social cards + Open Graph | Needs `site_url`; front matter can override `social.cards`, `cards_layout`, `cards_layout_options` |
| `table-reader` | 0.0.41 | `{{ read_csv('t.csv') }}` tables | Files inside the project only; literal arguments only |
| `tags` | 0.0.58 | Tags + listings | Legacy `tags_compare*`, `tags_pages_compare*`, `tags_file`, `tags_extra_files`, `export*` are silently ignored; put `<!-- material/tags -->` in the tag index page; no custom Python callables |
| `video` (`mkdocs-video`) | 0.0.68 | Video/iframe embeds | `is_video = true` for native `<video>` |

Not supported: **`gen-files`** (use `autoapi`/`api-autonav` or run generator scripts separately
and commit the output; `uvx` one-off needs a `mkdocs.yml`), **`open-in-new-tab`** (copy its JS
into `extra_javascript`), `hooks`. Planned (roadmap): `git-committers` only. Since 0.1.3 /
0.1.5, "last updated" dates and authors from git **are** available through the two git plugins
above; before those releases they were not (check the user's version).

### Several instances

`blog`, `optimize`, `social`, `privacy`, `tags` and `rss` may appear more than once. In TOML,
`plugins` then has to be an array, because a table cannot repeat a key, and **every** plugin
goes into that array. Mixing it with a `[project.plugins.NAME]` table is an error (`Plugin
entries must be names or single-entry mappings`, or a TOML "declare twice" error) [tested 0.1.8,
two blogs]:

```toml
[[project.plugins]]
blog = { blog_dir = "blog1" }

[[project.plugins]]
blog = { blog_dir = "blog2" }

[[project.plugins]]
search = {}
```

An inline array under `[project]` works too: `plugins = [{ blog = {…} }, { blog = {…} }]`.
`mkdocs.yml` just repeats the list entry. Any other plugin listed twice is a duplicate (warning,
error with `--strict`).

## Plugin snippets that were build-tested

```toml
[project.plugins.search]
[project.plugins.tags]
[project.plugins.glightbox]
[project.plugins.minify]
[project.plugins.redirects.redirect_maps]
"old.md" = "new.md"
"reference.md#old-heading" = "reference.md#new-heading"
[project.plugins.llmstxt.sections]
Guide = ["guide/*.md"]
[project.plugins.blog]            # posts in docs/blog/posts/*.md with date + categories front matter
[project.plugins.meta-descriptions]
export_csv = true
[project.plugins.git-revision-date-localized]   # git repo needed; CI checkout with fetch-depth: 0
type = "iso_date"
[project.plugins.git-authors]                   # then {{ git_page_authors }} in a Markdown page
[project.plugins.mkdocs-jupyter]                # pip install nbconvert jupytext first
```

`redirects` writes `old/index.html` stubs; anchor mappings go to `redirect.json`.
`llmstxt` writes `llms.txt` plus an `index.md` Markdown copy beside each page.
`blog`: posts need `date:` front matter; categories pages are generated.

## Supported Markdown extensions

Built into Python Markdown (list under `[project.markdown_extensions]`): `abbr`,
`admonition`, `attr_list`, `def_list`, `footnotes`, `md_in_html`, `toc` (options `permalink`,
`permalink_title`, `title`, `slugify`, `toc_depth`), `tables` (always on).

Python Markdown Extensions (`pymdownx.*`). Listed by the docs as natively supported:
`arithmatex` (`generic = true` only), `blocks.caption`, `caret`, `details`,
`emoji` (use `zensical.extensions.emoji.to_svg` / `.twemoji`; options `emoji_index`,
`emoji_generator`, `options.custom_icons`), `highlight` (`pygments_lang_class`, `auto_title`,
`linenums`, `linenums_style` = `table` | `pymdownx-inline`, `anchor_linenums`, `line_spans`),
`inlinehilite`, `keys`, `mark`, `smartsymbols`, `snippets`, `superfences` (`custom_fences`),
`tabbed` (`alternate_style` is the only supported style, `combine_header_slug`, `slugify`),
`tasklist` (`custom_checkbox`, `clickable_checkbox`), `tilde`. Also used by the docs and the
scaffold: `quotes` (`callouts = true` for GitHub callouts), `betterem`, `magiclink`. The docs say
all pymdownx extensions "should work"; options beyond the documented ones are "at your own risk".

Zensical's own namespace: `zensical.extensions.emoji`, `zensical.extensions.preview`
(instant previews), `zensical.directives` (early access). `material.extensions.*` and
`materialx.*` names in an old `mkdocs.yml` are mapped over automatically.

Gotchas:

- `pymdownx.magiclink`: if copied from the Material config, `repo_url_shorthand`, `user` and
  `repo` may still point to `squidfunk/mkdocs-material`; set your own.
- `pymdownx.snippets` base path is relative to the working directory, not to the config file.
- `pymdownx.highlight.linenums_style = "inline"` is not supported; use `table` or
  `pymdownx-inline`.
- Python-object values (`!!python/name:`) become plain strings in TOML (`config.md`).
