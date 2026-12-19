# Customization: CSS, JavaScript, template overrides, packaged themes

Snapshot: Zensical 0.1.1 (2026-11-10). Official page: `official-docs/customization.md`
(related: `setup/colors.md`, `setup/fonts.md`, `setup/header.md`). `extra_css` /
`extra_javascript` placement in the TOML was build-tested; template overrides, MiniJinja and
packaged themes are documented behaviour (not re-run).

Prefer `variant = "classic"` when custom CSS/JS were written for Material for MkDocs.

## Extra CSS and JavaScript

Files live in `docs_dir` and are listed under `[project]` (**before** any `[project.*]` table):

```toml
[project]
extra_css = ["stylesheets/extra.css"]                       # or a full URL
extra_javascript = [
  "javascripts/extra.js",
  { path = "javascripts/app.mjs", type = "module" },        # .mjs is auto-detected as a module
  { path = "javascripts/x.js", async = true },              # defer = true also works
  "https://unpkg.com/mathjax@3/es5/tex-mml-chtml.js",
]
```

- Module auto-detection by extension works only for plain-string entries; when you use a table
  with `async`/`defer` for a module, also set `type = "module"`.
- Run initialisation code through the `document$` observable, not `DOMContentLoaded`, so it also
  fires after every instant navigation (SPA-style page switches):

```js
document$.subscribe(function () {
  console.log("page ready: initialise third-party libraries here");
});
```

Other asset hooks: `[project.extra] polyfills = ["js/shim.js"]` (scripts needed before the app,
e.g. offline `iframe-worker`), `extra_templates` for extra rendered files.

## Template engine: MiniJinja

HTML is rendered by **MiniJinja** (Rust), largely compatible with Jinja but with no Python
interpreter: templates cannot call arbitrary Python functions. Use MiniJinja
[filters](https://docs.rs/minijinja/latest/minijinja/filters/index.html#functions) and
[tests](https://docs.rs/minijinja/latest/minijinja/tests/index.html#functions); anything else
must come from a Zensical module or another supported mechanism. Material for MkDocs ≥ 9.6.18
templates already work.

## Overrides (`custom_dir`)

```toml
[project.theme]
custom_dir = "overrides"          # relative to the config file
```

Any file in `overrides/` with the same path as a theme file replaces it. Theme layout:
`base.html`, `main.html` (default page, extends `base.html`), `404.html`, `partials/*.html`
(`actions`, `alternate`, `comments`, `consent`, `content`, `copyright`, `feedback`, `footer`,
`header`, `icons`, `language`, `logo`, `nav`, `nav-item`, `palette`, `progress`, `search`,
`social`, `source`, `source-file`, `tabs`, `tabs-item`, `tags`, `toc`, `toc-item`, `top`,
`integrations/analytics*`, `languages/*`), `assets/{images,javascripts,stylesheets}`, `.icons/`.
Upstream sources: the `zensical/ui` repository (templates directory).

**Override blocks, not whole files** (robust across upgrades). Create `overrides/main.html`:

```html
{% extends "base.html" %}

{% block extrahead %}
  <meta name="robots" content="noindex">
{% endblock %}

{% block scripts %}
  {{ super() }}                   {# keep the original, then add yours #}
  <script src="…"></script>
{% endblock %}
```

Blocks: `analytics`, `announce`, `config`, `container`, `content`, `extrahead` (empty, for meta
tags), `fonts`, `footer`, `header`, `hero`, `htmltitle`, `libs`, `outdated`, `scripts`,
`site_meta`, `site_nav`, `styles`, `tabs`.

Override a partial by placing the same path in `overrides/partials/`, e.g.
`overrides/partials/footer.html`.

### Per-page templates and 404

Add `overrides/my_landing.html` (name must differ from theme files), start with
`{% extends "main.html" %}`, and select it in the page's front matter: `template: my_landing.html`.
A custom 404 page is `overrides/404.html` (a default one ships); configure your web server to
serve it for missing paths.

### Announcement bar and other recipes

- Announcement: override block `announce`; add feature `announce.dismiss` for a dismiss button.
- Wider content: `.md-grid { max-width: 1440px; }` in `extra_css`.
- Brand colours / fonts: see `theme.md`.
- Extra meta tags or analytics snippets: `extrahead` / `scripts` blocks.
- Hide elements on one page: front matter `hide: [navigation, toc, path, footer]`.
- Per-page CSS hooks: `{ .class }` via `attr_list`.

## Packaging a theme extension

For sharing overrides as a Python package (mirrors MkDocs theme packaging so Material-derived
themes keep working; a component system is planned):

```text
pyproject.toml
my_theme/
  __init__.py          # required, may be empty
  main.html
  mkdocs_theme.yml     # optional
```

```toml
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[project]
name = "my-theme"
version = "0.1.0"
requires-python = ">=3.9"
dependencies = ["zensical>=0.0.37"]

[tool.hatch.build.targets.wheel]
include = ["my_theme"]

[project.entry-points."mkdocs.themes"]
my_theme = "my_theme"        # name users set = directory in the package
```

`mkdocs_theme.yml` sets default theme options and `extends: material` (the default theme keeps
the name `material` for compatibility). It can only set theme options; `plugins` and
`markdown_extensions` stay in the project config. Unlike MkDocs it is optional and is also read
from `custom_dir`. Without it the package is a standalone theme.

Use it: `pip install my-theme`, then

```toml
[project.theme]
name = "my_theme"
```
