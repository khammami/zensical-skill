# Authoring pages (Markdown, front matter, rich blocks)

Snapshot: Zensical 0.1.8 (2026-12-24). Pages in `official-docs/authoring/*.md` and
`official-docs/compatibility/markdown/*.md`. The Markdown and front-matter snippets below were built
together with `zensical build --strict` on 0.1.8 (with `assets/zensical.full.toml` and all its
optional lines on), unless marked "docs only".

Zensical renders Markdown with **Python Markdown + Python Markdown Extensions** (the same
engine as MkDocs/Material). A CommonMark engine is planned, with migration paths.

## Dialect rules that cause most bugs

- **Indent by four spaces** (or a tab) for list continuations, admonition bodies and tab
  bodies. Two spaces silently breaks the structure.
- Changing the bullet symbol (`*` → `-`) does **not** start a new list.
- Put a blank line before a list or code block that follows a paragraph.
- Link to other pages with **relative `.md` paths**, not HTML URLs or absolute paths:
  `[Install](../guide/install.md#upgrade)`. Zensical rewrites them for
  `use_directory_urls`. Broken page links/anchors are reported at build time.
- `README.md` becomes `index.html`; do not have both `README.md` and `index.md` in a folder
  (behaviour undefined).
- Page title priority: `nav` entry, front-matter `title`, first `# H1`, file name. **Always
  write an H1.** (Docs warn that a page in `nav` without `# H1` gets the *file name* as `h1`;
  0.1.8 used the nav title in a test, but do not rely on it.)
- A literal `[text](x)` that must not be a link: escape the bracket, `\[text](x)`.
- Numbered steps interrupted by a column-0 code block restart at 1 in Python Markdown; indent
  the code block by four spaces to keep it inside the step.

## Which setting enables which syntax

| Feature | `[project.markdown_extensions]` / theme setting |
| --- | --- |
| Admonitions `!!!` | `admonition = {}` |
| Collapsible `???` | `pymdownx.details = {}` (plus `admonition`) |
| GitHub callouts `> [!NOTE]` | `pymdownx.quotes.callouts = true` (or the `gh-admonitions` plugin) |
| Content tabs `===` | `pymdownx.tabbed.alternate_style = true` (`combine_header_slug = true` optional); `content.tabs.link` feature links same-label tabs |
| Code highlighting, titles, `hl_lines`, `linenums` | `pymdownx.highlight` (+ `anchor_linenums`, `line_spans = "__span"`, `pygments_lang_class = true`), `pymdownx.superfences` (always on), `pymdownx.inlinehilite` for `` `#!py x` `` |
| Code annotations `# (1)!` | feature `content.code.annotate` (+ `pygments_lang_class` for custom selectors) |
| Copy / select buttons | features `content.code.copy`, `content.code.select` |
| Include a file or snippet `--8<--` | `pymdownx.snippets = {}` (paths resolve from the **working directory**; run the build from the project root) |
| Attributes `{ .class #id key=v }`, buttons, tooltips, image alignment | `attr_list = {}` |
| Grids, `markdown="1"` HTML blocks, `<figure>` captions | `attr_list` + `md_in_html = {}` |
| Image/table/code captions `/// caption` | `pymdownx.blocks.caption = {}` |
| Definition lists | `def_list = {}` |
| Task lists | `pymdownx.tasklist.custom_checkbox = true` |
| Footnotes | `footnotes = {}` (+ feature `content.footnote.tooltips`) |
| Abbreviations / glossary | `abbr = {}`, `attr_list`, `pymdownx.snippets` with `auto_append = ["includes/abbreviations.md"]` (+ feature `content.tooltips`) |
| `==mark==`, `^^ins^^`, `~~del~~`, `H~2~O`, `x^2^`, `++ctrl+c++`, `(c)` | `pymdownx.mark`, `pymdownx.caret`, `pymdownx.tilde`, `pymdownx.keys`, `pymdownx.smartsymbols` |
| Emoji and icons `:material-rocket:` | `pymdownx.emoji.emoji_generator = "zensical.extensions.emoji.to_svg"`, `pymdownx.emoji.emoji_index = "zensical.extensions.emoji.twemoji"`, `attr_list` for colours/animations |
| Math | `pymdownx.arithmatex.generic = true` + `extra_javascript` (MathJax or KaTeX, below) |
| Mermaid diagrams | `pymdownx.superfences.custom_fences = [{ name = "mermaid", class = "mermaid", format = "pymdownx.superfences.fence_code_format" }]` |
| Permalinks, TOC depth | `toc.permalink = true`, `toc.toc_depth = 3`, `toc.title`, `toc.slugify` |
| Tables | always on (`tables`) |

`zensical new` ships a scaffold that already enables most of the above except snippets,
captions and GitHub callouts; `assets/zensical.full.toml` includes all of them.

## Front matter (YAML between `---` lines, stripped before rendering)

```yaml
---
title: Install guide            # nav + <title>
description: One-line summary   # <meta name="description">
icon: lucide/rocket             # icon shown in the nav; MUST exist or the build fails
status: new                     # needs [project.extra.status]; `new` and `deprecated` are predefined
template: my_homepage.html      # custom template from the overrides dir
hide:                           # any of: navigation, toc, path, footer, feedback, tags
  - navigation
  - toc
tags: [Setup, Reference]        # needs the tags plugin
search:
  exclude: true                 # keep the page out of search
---
```

Your own keys (`robots: noindex`) are available in templates as `page.meta.robots`; the `meta`
plugin can supply front matter per folder. Custom status ids: `[project.extra.status]
recent = "Recently added"` (id: letters, digits, `-`, `_`).

## Admonitions

```markdown
!!! note "Optional custom title"
    Body indented four spaces.

!!! warning ""
    Empty title removes the title bar.

??? tip "Collapsed by default"
    Needs pymdownx.details.

???+ info "Open by default"
    Body.

!!! info inline end "Side note"
    Floats right (`inline` = left).
```

Types: `note` (default), `abstract`, `info`, `tip`, `success`, `question`, `warning`,
`failure`, `danger`, `bug`, `example`, `quote`. Unknown types render with the default style.
GitHub callouts (`> [!NOTE]`, upper case; also `TIP`, `WARNING`, `IMPORTANT`, `CAUTION`) need
`pymdownx.quotes.callouts = true`; `IMPORTANT`/`CAUTION` use the default style unless you add
CSS. Custom admonition CSS written for Material may need adaptation under the `modern` variant.
Admonition icons: `[project.theme.icon.admonition]` (`note = "lucide/pencil"` …).

## Content tabs

```markdown
=== "Kotlin"

    ```kotlin
    println("Hello")
    ```

=== "Java"

    ```java
    System.out.println("Hello");
    ```
```

Tabs hold any content (lists, admonitions, more code). Same-label tabs on all pages switch
together with the `content.tabs.link` feature (choice persists in the browser); tab groups with
different labels stay independent. Nest by indenting.

## Code blocks

````markdown
```py title="bubble_sort.py" linenums="1" hl_lines="2 4-5"
def bubble_sort(items):
    ...
```

```toml
features = [
  "content.code.annotate", # (1)!
]
```

1.  Annotation text; may contain **Markdown**. `(1)!` strips the comment marker.

Inline: `#!python range(3)`. Embed a file: ```` --8<-- "path/from/cwd.txt" ````
````

- No syntax colouring: language `text`; a title only: ```` ``` title=".env" ````.
- Per-block overrides go in the fence's attribute list, e.g. ```` ``` { .yaml .no-copy } ````:
  `.copy` / `.no-copy`, `.select` / `.no-select`, `.annotate` (use them when the matching
  `content.code.*` feature is off / on globally).
- Custom Pygments styling needs `pygments_lang_class = true` and `[project.extra.annotate]`
  (e.g. `json = [".s2"]`).

## Grids, cards, buttons

```markdown
<div class="grid cards" markdown>

-   :lucide-rocket:{ .lg .middle } __Quick start__

    ---

    Short description.

    [:octicons-arrow-right-24: Go](guide/index.md)

-   :material-cog:{ .lg .middle } __Config__

    ---

    More text.

</div>

[Primary button](guide/index.md){ .md-button .md-button--primary }
[:lucide-download: With icon](dl.md){ .md-button }
```

Plain grid: `<div class="grid" markdown>` with block children (admonitions, cards).
Needs `attr_list` + `md_in_html`.

## Images

```markdown
![Alt](img/a.png){ width="300" loading=lazy }
![Left](img/a.png){ align=left }               <!-- left | right; no centre option -->
![Light](img/l.png#only-light) ![Dark](img/d.png#only-dark)   <!-- palette toggle -->

![Alt](img/a.png)
/// caption
Figure caption (needs pymdownx.blocks.caption)
///
```

HTML alternative: `<figure markdown="span"> ![x](a.png) <figcaption>…</figcaption></figure>`.
Lightbox/zoom: enable the `glightbox` plugin (`[project.plugins.glightbox]`).

## Tooltips, abbreviations, footnotes, definition and task lists

```markdown
[Hover me](https://example.com "Tooltip text"){ title="or via attr_list" }
The HTML specification is maintained by the W3C.

*[HTML]: Hypertext Markup Language
*[W3C]: World Wide Web Consortium

Footnote reference[^1].

[^1]: Footnote text (several paragraphs: indent four spaces).

Term
:   Definition with a leading colon and three spaces.

- [x] Done
- [ ] Todo
```

Glossary shared by all pages: put the `*[X]: …` lines in `includes/abbreviations.md` and list it
in `pymdownx.snippets.auto_append`.

## Text formatting, keys, symbols

`==marked==`, `^^inserted^^`, `~~deleted~~`, `H~2~O`, `x^2^`, `++ctrl+alt+del++`,
`(c) (tm) (r) 1/2 -->` (smartsymbols), `**bold**`, `*em*` (`betterem` extension fixes
edge cases).

## Math

```toml
[project]
extra_javascript = [
  "javascripts/mathjax.js",
  "https://unpkg.com/mathjax@3/es5/tex-mml-chtml.js",
]
[project.markdown_extensions]
pymdownx.arithmatex.generic = true
```

`docs/javascripts/mathjax.js` sets `window.MathJax` (`inlineMath: [["\\(", "\\)"]]`,
`displayMath: [["\\[", "\\]"]]`, `options.processHtmlClass: "arithmatex"`) and re-typesets with
`document$.subscribe(() => { MathJax.typesetPromise() })` so that instant navigation works
(exact file: `official-docs/compatibility/markdown/python-markdown-extensions.md`). KaTeX works
too (`katex.min.js`, `auto-render.min.js`, `katex.min.css` + a small init script). Syntax:
`$$ … $$` blocks, `\( … \)` inline, `$…$` inline with arithmatex generic.
MathJax/KaTeX are loaded from a CDN unless you self-host them.

## Diagrams (Mermaid)

````markdown
```mermaid
graph LR
  A[Start] --> B{Check}
  B -->|yes| C[Ship]
```
````

Needs the `custom_fences` entry above. Zensical adapts fonts and light/dark colours only for
flowcharts, sequence, class, state and entity-relationship diagrams; other Mermaid types (pie,
gantt, git graph, …) render with Mermaid's own colours. **Mermaid.js is loaded at runtime from
`unpkg.com`** by the theme (a CDN dependency: matters for offline use and privacy).

Customise a single diagram with Mermaid front matter inside its fence (documented 2026-11-13,
not build-testable because Mermaid renders in the browser). The `base` theme is required for
custom colours; pick colours that stay readable in light and dark mode:

````markdown
```mermaid
---
config:
  theme: base
  themeVariables:
    pie1: "#4051b5"
    pie2: "#00897b"
  pie:
    legendPosition: bottom
---
pie showData
  "Reference" : 50
  "Guides" : 35
```
````

## Data tables

Standard pipe tables with alignment (`:---`, `:---:`, `---:`). Sortable columns: add
`https://unpkg.com/tablesort@5.3.0/dist/tablesort.min.js` and a script that calls
`new Tablesort(table)` for `article table:not([class])` to `extra_javascript` (re-run on
`document$` with instant navigation).

## Icons and emoji

Shortcodes `:material-rocket:`, `:lucide-rocket:`, `:fontawesome-brands-github:`,
`:octicons-arrow-right-24:`, `:simple-python:`, emoji such as `:smile:`. Colour/animation via
CSS classes added with `attr_list`: `:material-heart:{ .heart }`. Unknown shortcodes stay literal
text. Config/front-matter icon paths use slashes (`material/rocket`) and must exist. See
`theme.md` for icon sets and custom icons.

## Dynamic content

`status`, `@if`/`@var` directives (early access, `studio-spark-directives.md`); Jinja-style
variables need the `macros` plugin; includes need `pymdownx.snippets` or the
`include-markdown` plugin.
