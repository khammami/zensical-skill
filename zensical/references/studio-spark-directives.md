# Zensical Studio, Spark and Directives (the non-PyPI parts)

Snapshot: 2026-12-26 (Zensical 0.1.8; docs commit aeb6f1f, whose Studio/Spark/Directives pages are
unchanged since the first snapshot). Sources: `official-docs/authoring/directives.md`,
`create-your-site.md`, `setup/validation.md`, `setup/redirects.md`, `compatibility/mkdocs/migration.md`;
release v0.1.0 notes and issue #948 on GitHub (`github.com/zensical/zensical`); live pages
`https://zensical.org/studio/`, `https://zensical.org/spark/`, `https://zensical.org/upcoming-changes`
(not fetched in this snapshot; check them for current plans and pricing).

None of this is needed to build a normal site: `pip install zensical` is complete and free
("Zensical will always be free", 0.1.0 release notes). Studio and Spark are optional products.

## Zensical Studio

An editor extension for Visual Studio Code and similar editors (JetBrains IDEs and Neovim are
announced for later). It works on **Zensical and MkDocs projects** and gives:

- **Link intelligence**: links, anchors, references and snippets resolved across the
  workspace; rename a heading or move a file and links follow; "Add anchor redirect" CodeLens
  keeps `redirect_maps` aligned when a published heading changes (`redirects` plugin must be
  configured).
- **Markdown preview** (side by side, live) of the current Python Markdown document.
- **Markdown formatter** aware of tabs, admonitions, lists, code blocks.
- **Markdown linter**: workspace-wide diagnostics (cross-file links, structure, prose).
- Completions and validation for supported plugin and config options.
- Variant-aware previews and syntax highlighting for directives.

Studio's parser is Zensical's own Python Markdown parser, to be published as open source and
integrated into Zensical as the basis of build-time validation (the current
`unresolved_references`, `unresolved_footnotes`, `unused_*`, `shadowed_*` checks are deprecated
for that reason).

Lint settings live in `zensical-studio.toml` in the project root:

```toml
version = 1

[lint.rules]                       # severities seen in the docs repo's own file: "off" | "warning" | "error"
heading.level-skip = "warning"
heading.multiple-h1 = "warning"
document.first-heading-h1 = "warning"
section.empty = "warning"
link.empty-destination = "warning"
image.missing-alt = "warning"
footnote.empty-definition = "warning"
tab.empty-title = "error"
tab.duplicate-title = "warning"
attribute.duplicate-name = "warning"
attribute.rewritten-name = "warning"
html.invalid-markdown-mode = "warning"
html.disallowed = "off"
fence.missing-language = "off"
fence.highlight-range = "warning"
code.indented = "warning"
container.empty-body = "warning"
abbreviation.duplicate-definition = "warning"
abbreviation.unused-definition = "warning"
```

(That block is the Zensical docs repo's own configuration, an example, not a statement of
defaults. Studio is not required to build.)

## Zensical Spark

The membership programme around Zensical (migration planning, ongoing support, collaboration,
early access to features such as Directives). Per the 0.1.0 release notes and issue #948, Spark
Community opened to individuals on 2026-11-05, and Studio left beta the same day. Since 2026-11-23
the docs site banner advertises a 14-day Studio Pro trial (`https://zensical.org/studio/trial/`).
For current terms point the user to `https://zensical.org/spark/` and the Studio pages rather than
quoting prices.

## Directives (early access via Spark)

Build several focused variants of a site (editions, products, deployment models) from one set of
Markdown sources. Not on PyPI: needs the wheel supplied through Spark
(`zensical_directives-0.1.1-py3-none-any.whl` at the time of writing), installed into the build
environment with `pip install path/to/zensical_directives-….whl`. **Not testable without it**: the
syntax below comes from the docs only.

```toml
[project.markdown_extensions]
zensical.directives = {}                          # or { content_dir = "shared" } (default: content/)
```

`catalog.toml` in the project root:

```toml
default_variant = "cloud"

[variables.deployment]
values = ["cloud", "self-hosted"]
[variables.authentication]
values = ["single-sign-on", "local"]

[variants.cloud]
deployment = "cloud"
authentication = "single-sign-on"
[variants.self-hosted]
deployment = "self-hosted"
authentication = "local"
```

Every variant must assign one allowed value to every variable; variables may be omitted for a
minimal catalog (then only `_variant` is available). Variable names: ASCII letter first, then
letters, digits, `_`; a leading `_` is reserved (`_variant` is the built-in); `and`, `or`, `not`
are reserved.

Syntax in Markdown:

```markdown
@if deployment = cloud
    Body indented four columns past the directive; may nest directives.
@elif deployment = self-hosted and authentication = "single-sign-on"
    Quote values with spaces/punctuation; combine with and/or/not and parentheses.
@else
    Fallback.

This guide covers @var{deployment}; variant @var{_variant}.
[Open](@var{guide_url} "@var{guide_title}")

@use shared/deployment-overview.md
```

- `@var{name}` works in text, link/image destinations and titles, reference definitions and quoted
  attribute values; **not** in reference identifiers, code, math, Jinja blocks, snippet paths,
  `@use` targets or conditions.
- `@use path` (own line) includes a whole file relative to `content_dir`; the file must stay inside
  it, may nest `@use`, and keeps its own location for relative links/images.
- Select a variant per build: `ZENSICAL_VARIANT=self-hosted zensical serve|build` (overrides
  `default_variant`).
- Order: snippets and macros run first on the original page, then directives; included files
  are not passed through them again.
- Problems never stop a build: Zensical warns and leaves the unresolved directive visible in the
  output (validation is coming to Studio first).

When a user cannot use Spark: `pymdownx.snippets` for fixed shared text, the `macros` plugin for
generated text, or separate `zensical.toml` files per variant (e.g. `-f zensical.cloud.toml`).
