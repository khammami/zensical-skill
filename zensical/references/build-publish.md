# Install, build, preview, publish, upgrade

Snapshot: Zensical 0.1.8 (2026-12-24). Official pages: `official-docs/get-started.md`,
`create-your-site.md`, `usage/*.md`, `publish-your-site.md`, `upgrade.md`,
`setup/offline.md`, `browser-support.md`, `guides/*.md`.

## Install

Zensical is a Rust + Python package on PyPI (`zensical`), Python **3.11+**. Always use a virtual
environment:

```sh
python3 -m venv .venv && source .venv/bin/activate   # Windows: python -m venv .venv ; .venv\Scripts\activate
pip install zensical
zensical --version
```

`uv`: `uv init && uv add --dev zensical && uv run zensical …` (always `uv run` or an activated
venv). **uv's symlink link-mode is not supported.** Docker: the official `zensical/zensical`
image is for previews/builds only, not for hosting; since 0.1.6 it ships `git` and `pngquant`
for the git plugins and `optimize` (its Dockerfile). conda-forge exists but is community
supported (no upstream support). Third-party installs: only PyPI is official.

## Create and run

```sh
zensical new my-docs        # zensical.toml, docs/index.md, docs/markdown.md, .github/workflows/docs.yml
cd my-docs
zensical serve              # http://localhost:8000, live reload, serves draft_docs; -a 0.0.0.0:8000, -o opens browser
zensical build --clean --strict   # writes ./site
```

- `zensical new` never overwrites; it fails if `zensical.toml` exists. In an existing repo
  copy `zensical.toml`/workflow by hand.
- `serve` is a preview server only. Production: nginx/Apache/static hosting of `site/`.
- Behind a reverse proxy (dev container, Traefik, nginx), allow the public address:
  `zensical serve --external-origin https://docs.example.com` (since 0.1.3; repeatable, no path).
  Add `--dev-addr 0.0.0.0:8000` when the proxy runs on another machine or container. The proxy
  must forward `Host`, WebSocket `Origin` and upgrades; a path prefix comes from `site_url`. The
  flag is not authentication (`usage/preview.md`).
- `build --clean` clears the cache; recommended after upgrades or odd output ("stale build
  state" bugs are being fixed, per the docs). Do not rely on CI caches for now.
- `--strict` (or `strict = true`): all warnings become errors after listing everything (exit 1).
  `serve --strict` is accepted but "currently unsupported".
- Output: `site/` (`site_dir`), directory-style URLs (`page/index.html`) unless
  `use_directory_urls = false`. `llms.txt`, `sitemap.xml`, search index are generated.
- Run builds from the project root (snippets paths are cwd-relative).

## Publish

### GitHub Pages (Actions), the scaffold workflow

Repository settings → Pages → Source: **GitHub Actions**. Then `assets/docs-workflow.yml`
(copy to `.github/workflows/docs.yml`):

```yaml
name: Documentation
on:
  push:
    branches: [master, main]
permissions:
  contents: read
  pages: write
  id-token: write
jobs:
  deploy:
    environment:
      name: github-pages
      url: ${{ steps.deployment.outputs.page_url }}
    runs-on: ubuntu-latest
    steps:
      - uses: actions/configure-pages@v6
      - uses: actions/checkout@v7
        # with:                 # git-revision-date-localized / git-authors: full history
        #   fetch-depth: 0      # (a depth-1 clone shows wrong dates, and fails --strict)
      - uses: actions/setup-python@v6
        with:
          python-version: 3.x
      - run: pip install zensical
      - run: zensical build --clean
      - uses: actions/upload-pages-artifact@v5
        with:
          path: site
      - uses: actions/deploy-pages@v5
        id: deployment
```

Action versions are the ones in the 0.1.8 scaffold; check the scaffold or the docs for newer
ones. Pin Zensical for reproducible builds (`pip install "zensical==0.1.8"`) and add `--strict`
once the site builds clean. With `optimize`, install `pngquant` in the job; with `mkdocs-jupyter`,
install `nbconvert` and `jupytext` too. Site appears at `https://<user>.github.io/<repo>/`; set `site_url`
to that (with trailing slash).

### GitLab Pages

```yaml
pages:
  stage: deploy
  image: python:latest
  script:
    - pip install zensical
    - zensical build --clean
  pages:
    publish: site          # GitLab expects `public` by default; this setting changes it
  rules:
    - if: '$CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH'
```

GitLab clones shallowly by default: with the git plugins, run
`git fetch --unshallow` before the build when the repository is shallow (see
`assets/gitlab-ci.yml`), or raise the clone depth in the project's CI settings.
Untick "Use unique domain" in Pages settings for a stable URL; set Pages visibility if public.
Published at `<user>.gitlab.io/<repo>`. (Community guides exist for Azure Static Web Apps,
Read the Docs, Codeberg Pages; see `publish-your-site.md`.)

### Anywhere else

`zensical build` then upload `site/` (S3, Netlify, Cloudflare Pages, nginx root). Set `site_url`
to the final public URL (needed for instant navigation, sitemap, llms.txt, social cards).

## Upgrade

```sh
pip install --upgrade --force-reinstall zensical     # inside the project's venv
pip show zensical
zensical build --clean --strict
# uv: uv lock --upgrade-package zensical==<version>
```

Check the changelog first: `https://zensical.org/docs/changelog/` redirects to the GitHub
releases of `zensical/zensical`. Zensical is on **0.x** (since 0.1.0); public APIs may still
change with a migration path; strict semver applies from 1.0. 0.1.0 (2026-11-05) began a
three-month beta before stable.

## Offline distribution

```toml
[project.plugins.offline]        # enabled = false to switch off (no env var in TOML)
```

Makes search work from `file://` (uses a small `iframe-worker` shim, fetched from unpkg unless
you ship it: `[project.extra] polyfills = ["js/iframe-worker-shim.js"]`). Turn off instant
navigation, analytics, repository info (fetch-based) and comment systems for offline builds;
`use_directory_urls` is forced to false.

## Browser support

Chrome 49+, Safari 10+, Edge 79+, Firefox 53+, Opera 36+ (full support); the theme uses CSS
custom properties and mask images.

## Reporting a bug

`pip freeze > requirements.txt`, then a minimal project from `zensical new reproduction`,
only the settings needed, zip it without `site/`. Issues: `github.com/zensical/zensical/issues`.
Contributing needs an issue before a pull request; dev setup uses `uv`, a Rust toolchain and the
`zensical/ui` repo (`guides/development.md`).
