# Theme, navigation and look & feel

Snapshot: Zensical 0.1.1 (2026-11-10). Source pages in `official-docs/`: `setup/navigation.md`,
`setup/colors.md`, `setup/fonts.md`, `setup/logo-and-icons.md`, `setup/header.md`,
`setup/footer.md`, `setup/repository.md`, `setup/language.md`, `setup/search.md`.
All TOML below goes under the headers shown; see `config.md` for ordering rules.

## Variants

`[project.theme] variant = "modern"` (default) or `"classic"`.

- `classic` keeps the Material for MkDocs look and the same HTML structure as `modern`. Upstream
  recommends it for migrated Material projects and whenever custom CSS/JS depend on that look
  (`extra_css` / `extra_javascript` "work without changes" with `classic`).
- `modern` uses lucide icon defaults, `classic` the material set. A few extras (e.g. admonition
  CSS copied from Material) may need adapting under `modern`.
- Primary colour tints text links in both variants, and the header and sidebar in `classic`.
- Templates are rendered with **MiniJinja**, not Jinja (see `customization.md`).

## Feature flags (`features = [ … ]`)

Documented in 0.1.1. Anything else in the list is not documented (e.g. `search.share`,
`search.suggest` from Material have no documented effect).

| Flag | Effect |
| --- | --- |
| `navigation.instant` | Intercepts internal links (XHR, SPA-like), keeps the search index. **Needs `site_url`**; without it nothing happens and no warning is shown. |
| `navigation.instant.prefetch` | Experimental: fetch a page on link hover. |
| `navigation.instant.progress` | Progress bar when a page takes longer than 400 ms. |
| `navigation.tracking` | Updates the URL with the active heading anchor. |
| `navigation.tabs` | Top-level sections become tabs under the header (viewport above 1220 px). |
| `navigation.tabs.sticky` | Tabs stay visible when scrolling. |
| `navigation.sections` | Top-level sections rendered as groups in the sidebar (above 1220 px). With tabs on, sections apply to level 2. |
| `navigation.expand` | Expand all collapsible subsections by default. **Not with `navigation.prune`.** |
| `navigation.prune` | Only the visible nav items are rendered, so HTML shrinks by a third or more on large sites. **Not with `navigation.expand`.** |
| `navigation.indexes` | A section's `index.md` (or `README.md`), listed first, becomes the section page. **Not with `toc.integrate`.** |
| `navigation.path` | Breadcrumbs above the title; rendered only when depth `D = ancestors + homepage(0/1)` is above 1. A root-level `index.md` counts as homepage even if not in `nav`; a nested `index.md` does not. |
| `navigation.top` | Back-to-top button. |
| `navigation.footer` | Previous/next links in the footer. |
| `toc.follow` | Sidebar TOC scrolls to keep the active heading visible. |
| `toc.integrate` | TOC rendered inside the left navigation. **Not with `navigation.indexes`.** |
| `header.autohide` | Header hides on scroll. |
| `announce.dismiss` | "Mark as read" button on the announcement bar. |
| `search.highlight` | Highlight search terms after following a result. |
| `content.code.copy` | Copy button on code blocks (per block: `.copy` / `.no-copy` in the fence attributes). |
| `content.code.select` | Line selection buttons (per block: `.select` / `.no-select`). |
| `content.code.annotate` | Code annotations (`# (1)!` markers; per block: `.annotate`). |
| `content.tabs.link` | Content tabs with the same label switch together and persist across pages. |
| `content.tooltips` | Improved tooltips. |
| `content.footnote.tooltips` | Footnote previews on hover. |
| `content.action.edit` / `content.action.view` | Edit / view-source buttons, built from `repo_url` + `edit_uri`. |
| `content.action.copy` | "Copy as Markdown" button; needs the `llmstxt` plugin's Markdown copies. |

Instant previews: the documented routes are the `data-preview` link attribute and the preview extension
(section below). The theme script also tests for a `navigation.instant.preview` flag (found in the shipped
bundle and mentioned by the `autorefs` plugin docs) that the navigation page does not document: treat it as
experimental and test it before recommending it [source, not run].

## Explicit navigation

Syntax is in `config.md` ("Navigation in TOML"). Extra facts:

- Without `nav` the sidebar follows the folder tree and page titles. `not_in_nav` and
  `draft_docs` pages are left out of the generated nav.
- Any nav string that is not a Markdown page is treated as a URL (external link entry).
- Root-level `index.md` is the homepage; paths are relative to `docs_dir`.

Front matter per page (details in `authoring.md`): `hide: [navigation, toc, path, footer]`
hides the sidebars, breadcrumbs or prev/next links on that page.

## Instant previews (experimental)

```toml
[project]
site_url = "https://example.com/"        # required

[[project.markdown_extensions.zensical.extensions.preview.configurations]]
targets.include = ["customization.md", "compatibility/markdown/*"]
# sources.include / sources.exclude: pages ON which previews are shown (default: all)
# targets.exclude: exclusion wins over inclusion
```

One link at a time: `[Attribute Lists](page.md#attribute-lists){ data-preview }` (needs
`attr_list`). Only links to **headings** on other pages can be previewed.

## Colours

```toml
[[project.theme.palette]]                    # list = light/dark toggle next to search
media = "(prefers-color-scheme)"             # optional auto mode (first entry)
toggle.icon = "lucide/sun-moon"
toggle.name = "Switch to light mode"

[[project.theme.palette]]
media = "(prefers-color-scheme: light)"
scheme = "default"                           # light; "slate" is dark
primary = "indigo"
accent = "indigo"
toggle.icon = "lucide/sun"
toggle.name = "Switch to dark mode"

[[project.theme.palette]]
media = "(prefers-color-scheme: dark)"
scheme = "slate"
toggle.icon = "lucide/moon"
toggle.name = "Switch to system preference"
```

- Single palette instead of a toggle: `[project.theme.palette]` with `scheme`, `primary`,
  `accent`.
- `primary`: red, pink, purple, deep-purple, indigo, blue, light-blue, cyan, teal, green,
  light-green, lime, yellow, amber, orange, deep-orange, brown, grey, blue-grey, black, white.
  `accent`: the same list up to deep-orange (no brown, grey, blue-grey, black, white).
- `toggle.icon` must be a valid bundled icon path, **otherwise the build fails**.
  `toggle.name` becomes the tooltip. Media queries are evaluated in order; the first match is
  the default.
- Brand colours: set `primary = "custom"` (and/or `accent`), add a stylesheet to `extra_css`:

```css
:root > * {
  --md-primary-fg-color:        #EE0F0F;
  --md-primary-fg-color--light: #ECB7B7;
  --md-primary-fg-color--dark:  #90030C;
}
```

- A named scheme: `[data-md-color-scheme="youtube"] { --md-primary-fg-color: … }` in the CSS,
  then `scheme = "youtube"` in the palette.

## Fonts

```toml
[project.theme]
font.text = "Inter"            # any Google Font
font.code = "JetBrains Mono"
# font = false                 # no Google Fonts request (privacy); system fonts
```

Self-hosted font: `@font-face` in an `extra_css` file, then
`:root { --md-text-font: "My Font"; --md-code-font: "My Mono"; }`. Use the variables, not
`font-family`, so the system-font fallback stays.

## Logo, favicon and icons

```toml
[project.theme]
logo = "images/logo.png"               # file in docs_dir (png, svg, …)
favicon = "images/favicon.png"         # default assets/images/favicon.png

[project.theme.icon]
logo = "lucide/book-open"              # or a bundled icon instead of a file
repo = "fontawesome/brands/github"
previous = "fontawesome/solid/angle-left"
next = "fontawesome/solid/angle-right"

[project.extra]
homepage = "https://example.com"       # where the logo links to (default site_url)
```

Customisable icon names: `logo`, `menu`, `alternate`, `search`, `share`, `close`, `top`,
`edit`, `view`, `repo`, `admonition.*`, `tag.*`, `previous`, `next`.

Bundled sets (no install): `material`, `fontawesome` (`brands`, `regular`, `solid`),
`octicons`, `lucide`, `simple`. Two spellings:

| Where | Form | Example |
| --- | --- | --- |
| `zensical.toml`, front matter `icon:` | path | `lucide/rocket`, `material/rocket`, `fontawesome/brands/github` |
| Markdown | shortcode, `/` → `-` | `:lucide-rocket:`, `:material-rocket:`, `:fontawesome-brands-github:`, `:octicons-arrow-right-24:` |

An unknown icon in config or front matter **fails the build**; an unknown shortcode in
Markdown just stays as literal text. Find names with `scripts/find_icon.py <word>` (needs the
installed `zensical_ui` package) or the docs' icon search.

Your own icons: put SVGs in `<custom_dir>/.icons/<set>/` and point the emoji extension at it:

```toml
[project.theme]
custom_dir = "overrides"

[project.markdown_extensions]
pymdownx.emoji.emoji_generator = "zensical.extensions.emoji.to_svg"
pymdownx.emoji.emoji_index = "zensical.extensions.emoji.twemoji"
pymdownx.emoji.options.custom_icons = ["overrides/.icons"]
```

Then `bootstrap/envelope-paper` in config and `:bootstrap-envelope-paper:` in Markdown.

## Header, announcement bar, footer

- Announcement bar: override the empty `announce` block in `overrides/main.html`
  (`{% extends "base.html" %}{% block announce %}…{% endblock %}`, `custom_dir = "overrides"`);
  `announce.dismiss` lets readers hide it until the text changes.
- Footer: `navigation.footer` (prev/next), `copyright`, social icons, generator notice.

```toml
[[project.extra.social]]
icon = "fontawesome/brands/mastodon"
link = "https://fosstodon.org/@name"
name = "Name on Mastodon"            # optional, accessibility
[[project.extra.social]]
icon = "fontawesome/solid/paper-plane"
link = "mailto:me@example.com"

[project.extra]
generator = false                    # hides "Made with Zensical" (upstream asks you to keep it if you can)
```

## Repository and content actions

`repo_url` renders a link next to the search bar; for public GitHub/GitLab repos the latest
**release** (not tag), stars and forks are fetched at view time. `repo_name` overrides the
provider name; `[project.theme.icon] repo = …` changes the icon. Enable
`content.action.edit` / `content.action.view`; override the branch/folder with
`edit_uri = "edit/main/docs/"` (default is `edit/master/…`). `edit_uri` may be an absolute URL
when the docs live in another repository.

## Language

`[project.theme] language = "en"` (60+ translations, one language per site; `direction` is
inferred but can be set to `ltr`/`rtl`). Language switcher:

```toml
[project.extra]
alternate = [
  { name = "English", link = "/en/", lang = "en" },
  { name = "Deutsch", link = "/de/", lang = "de" },
]
```

`link` is absolute (domain taken from `site_url` when missing); `lang` is an ISO 639-1 code
for `hreflang`. Override single translations with a custom `partials/languages/custom.html`
and `language = "custom"` (see `official-docs/setup/language.md`).

## Search

On by default; client-side, works offline, UI currently English only (search works across
languages). `[project.plugins.search] enabled = false` disables it; `separator` sets the term
split regex. The search language derives from `theme.language`. Material's `lang` and
`pipeline` options are unsupported; `search` and `material/search` entries both configure the
built-in module.

- Exclude a page: front matter `search: { exclude: true }`.
- Exclude a heading section or block (needs `attr_list`): `## Title { data-search-exclude }`
  or a block followed by `{ data-search-exclude }` on its own line.

## Content width

```css
.md-grid { max-width: 1440px; }        /* wider; "initial" = full width */
```

Add the stylesheet with `extra_css`.
