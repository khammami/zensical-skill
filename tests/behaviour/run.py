#!/usr/bin/env python3
"""Behaviour checks for the claims made in the Zensical skill (standard library; Pillow optional).

Each case builds a tiny project with the installed `zensical` command and compares the
outcome with what zensical/references/pitfalls.md and zensical/references/config.md say.
Run it after installing a new Zensical release: every FAIL is a sentence in the skill
that needs to be re-checked and re-tagged.

    pip install zensical
    python3 tests/behaviour/run.py                 # uses `zensical` from PATH
    python3 tests/behaviour/run.py --zensical .venv/bin/zensical -k plugin -v

Cases that need git, the notebook runtime (nbconvert, jupytext) or Pillow are skipped when those
are missing; the pngquant case is skipped when pngquant is installed.
Exit status: 0 when nothing failed, 1 otherwise.
"""

from __future__ import annotations

import argparse
import base64
import http.client
import importlib.util
import json
import os
import re
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
STARTER = ROOT / "zensical" / "assets" / "zensical.full.toml"
ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")
PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg=="
)

BASE = '[project]\nsite_name = "T"\nsite_url = "https://example.com/t/"\n'
HOME = "# Home\n\nHello.\n"
STRICT = ("build", "--clean", "--strict")
BUILD = ("build", "--clean")
ADMON = "# Home\n\n!!! note\n\n    Body text\n\n| a | b |\n| - | - |\n| 1 | 2 |\n"


@dataclass
class Run:
    rc: int
    out: str
    dir: Path
    http: dict = field(default_factory=dict)

    def site(self, rel: str = "index.html") -> str:
        path = self.dir / "site" / rel
        return path.read_text(errors="replace") if path.is_file() else ""

    def exists(self, rel: str) -> bool:
        return (self.dir / "site" / rel).exists()


CASES: list[dict] = []


def case(name, claim, *, toml=BASE, yml=None, yml_name="mkdocs.yml", files=None,
         args=BUILD, check, needs=(), git=False, docs=True, serve=False, until=None, cwd=""):
    """Register a case. `until(project_dir) -> bool` makes a serve case wait for a condition;
    `cwd` is a sub-folder of the project to run the command from (default: the project root)."""
    CASES.append(dict(name=name, claim=claim, toml=toml, yml=yml, yml_name=yml_name,
                      files=files or {}, args=args, check=check, needs=needs, git=git,
                      docs=docs, serve=serve, until=until, cwd=cwd))


def clean(r: Run) -> bool:
    return r.rc == 0 and "No issues found" in r.out


def nav_links(html: str) -> str:
    """The href of every navigation link on a page, joined into one string."""
    return " ".join(re.findall(r'<a href="([^"]*)"[^>]*class="md-nav__link', html))


# --------------------------------------------------------------------------- the cases

# Starter configuration and scaffold
STARTER_PAGES = {"docs/index.md": HOME, "docs/markdown.md": "# Markdown\n\nText.\n"}
OPTIONAL_FILES = {
    "docs/stylesheets/extra.css": "p { margin: 0 }\n",
    "docs/javascripts/extra.js": "",
    "docs/javascripts/app.js": "",
    "docs/assets/favicon.png": PNG,
    "docs/hidden.md": "# Hidden\n",
}


def enable_optional(text: str) -> str:
    lines = []
    for line in text.splitlines():
        lines.append(line[3:] if line.startswith("#~ ") else ("" if line == "#~" else line))
    return "\n".join(lines) + "\n"


if STARTER.is_file():
    starter = STARTER.read_text()
    case("starter_strict", "assets/zensical.full.toml builds clean with --strict",
         toml=starter, files=STARTER_PAGES, args=STRICT, check=clean)
    case("starter_all_optional_strict", "the same file with every #~ line switched on builds clean",
         toml=enable_optional(starter), files={**STARTER_PAGES, **OPTIONAL_FILES},
         args=STRICT, check=clean)

case("minimal_strict", "a minimal project builds clean with --strict", args=STRICT, check=clean)

# Config discovery and structure
case("toml_beats_yaml", "zensical.toml wins over mkdocs.yml",
     toml='[project]\nsite_name = "FromToml"\nsite_url = "https://example.com/t/"\n',
     yml="site_name: FromYaml\nsite_url: https://example.com/y/\n",
     check=lambda r: r.rc == 0 and "FromToml" in r.site() and "FromYaml" not in r.site())
case("yml_beats_yaml", "mkdocs.yml wins over mkdocs.yaml", toml=None,
     yml="site_name: FromYml\nsite_url: https://example.com/y/\n",
     files={"mkdocs.yaml": "site_name: FromYaml\nsite_url: https://example.com/y/\n"},
     check=lambda r: r.rc == 0 and "FromYml" in r.site() and "FromYaml" not in r.site())
case("yaml_extension_only", "a lone mkdocs.yaml is used", toml=None, yml_name="mkdocs.yaml",
     yml="site_name: OnlyYaml\nsite_url: https://example.com/y/\n",
     check=lambda r: r.rc == 0 and "OnlyYaml" in r.site())
case("mkdocs_material_yml", "an unchanged Material mkdocs.yml (theme name, python emoji tags, !ENV) builds with --strict",
     toml=None, args=STRICT,
     yml=("site_name: T\nsite_url: https://example.com/t/\ncopyright: !ENV [HARNESS_COPY, fallback-copy]\n"
          "theme:\n  name: material\nmarkdown_extensions:\n  - admonition\n  - pymdownx.emoji:\n"
          "      emoji_index: !!python/name:material.extensions.emoji.twemoji\n"
          "      emoji_generator: !!python/name:material.extensions.emoji.to_svg\n"),
     files={"docs/index.md": "# Home\n\n!!! note\n\n    Body :material-check:\n"},
     check=lambda r: clean(r) and "<svg" in r.site() and "admonition note" in r.site() and "fallback-copy" in r.site())
case("outside_project_ignored", "with a [project] table, tables outside it are not read",
     toml=BASE + '\n[theme]\nlanguage = "fr"\n',
     check=lambda r: r.rc == 0 and 'lang="en"' in r.site())
case("inside_project_read", "control: the same setting inside [project.theme] is read",
     toml=BASE + '\n[project.theme]\nlanguage = "fr"\n',
     check=lambda r: r.rc == 0 and 'lang="fr"' in r.site())
case("bare_keys", "without a [project] table, bare top-level keys work",
     toml='site_name = "BareName"\nsite_url = "https://example.com/t/"\n',
     check=lambda r: r.rc == 0 and "BareName" in r.site())
case("swallowed_key", "a plain key after a [project.theme] header becomes a theme setting",
     toml=BASE + '\n[project.theme]\nlanguage = "en"\nextra_css = ["stylesheets/x.css"]\n',
     files={"docs/stylesheets/x.css": "p { margin: 0 }\n"},
     check=lambda r: r.rc == 0 and "stylesheets/x.css" not in r.site())
case("key_before_header", "control: extra_css before the header is linked",
     toml=BASE + 'extra_css = ["stylesheets/x.css"]\n\n[project.theme]\nlanguage = "en"\n',
     files={"docs/stylesheets/x.css": "p { margin: 0 }\n"},
     check=lambda r: r.rc == 0 and "stylesheets/x.css" in r.site())
for _key in ("exclude_docs", "draft_docs", "not_in_nav"):
    case(f"{_key}_array", f"{_key} as an array fails with 'must be a str'",
         toml=BASE + f'{_key} = ["a/"]\n',
         check=lambda r, k=_key: r.rc != 0 and f"'{k}' must be a str" in r.out)
case("unknown_key_warns", "an unknown key warns", toml=BASE + "foo = 1\n",
     check=lambda r: r.rc == 0 and "Unrecognised configuration name" in r.out)
case("unknown_key_strict_flag", "--strict turns the unknown-key warning into an error",
     toml=BASE + "foo = 1\n", args=STRICT,
     check=lambda r: r.rc != 0 and "Configuration warnings in strict mode" in r.out)
case("unknown_key_strict_config", "strict = true in the config gives the 'in strict mode' error",
     toml=BASE + "strict = true\nfoo = 1\n",
     check=lambda r: r.rc != 0 and "in strict mode" in r.out)
case("broken_link_warns", "a link to a missing page is reported",
     files={"docs/index.md": "# Home\n\n[x](missing.md)\n"},
     check=lambda r: r.rc == 0 and "missing.md" in r.out)
case("broken_link_strict", "--strict aborts on a broken link",
     files={"docs/index.md": "# Home\n\n[x](missing.md)\n"}, args=STRICT,
     check=lambda r: r.rc != 0 and "Aborted because --strict flag is set" in r.out)
case("missing_image", "a Markdown image that does not exist is reported, a raw <img> is not (since 0.1.6)",
     files={"docs/index.md": '# Home\n\n![alt](missing.png)\n\n<img src="missing-html.png" alt="x">\n'},
     check=lambda r: r.rc == 0 and "missing.png" in r.out and "missing-html.png" not in r.out
     and "1 issue found" in r.out)
case("missing_image_strict", "--strict aborts on a missing image (since 0.1.6)",
     files={"docs/index.md": "# Home\n\n![alt](missing.png)\n"}, args=STRICT,
     check=lambda r: r.rc != 0 and "missing.png" in r.out)

# Silent failures: the build passes
case("nav_missing_file", "a nav entry naming a missing file is not reported",
     toml=BASE + 'nav = [{ "Home" = "index.md" }, { "Gone" = "gone.md" }]\n', args=STRICT, check=clean)
case("nav_dot_segments", "'./' and repeated separators in nav paths resolve (since 0.1.6)",
     toml=BASE + 'nav = [{ "Home" = "./index.md" }, { "Page" = "guide//./page.md" }]\n',
     files={"docs/guide/page.md": "# Page\n"}, args=STRICT,
     check=lambda r: r.rc == 0 and re.search(r'<a href="(\./)?guide/page/"', r.site()) is not None
     and ".md" not in nav_links(r.site()))
case("nav_parent_segments", "'..' in a nav path is not resolved: the entry stays a dead .md link",
     toml=BASE + 'nav = [{ "Home" = "index.md" }, { "About" = "sub/../about.md" }]\n',
     files={"docs/about.md": "# About\n"}, args=STRICT,
     check=lambda r: r.rc == 0 and "about.md" in nav_links(r.site()) and 'href="about/"' not in r.site())
case("nav_query_fragment", "'?query' and '#fragment' in a nav path are not resolved either",
     toml=BASE + 'nav = ["index.md", { Q = "sub/page.md?x=1" }, { F = "sub/page.md#frag" }]\n',
     files={"docs/sub/page.md": "# Page\n"},
     check=lambda r: 'href="./sub/page.md?x=1"' in r.site() and 'href="./sub/page.md#frag"' in r.site())
case("missing_assets", "missing extra_css, extra_javascript, favicon and logo files are not reported",
     toml=BASE + 'extra_css = ["css/none.css"]\nextra_javascript = ["js/none.js"]\n\n'
     '[project.theme]\nfavicon = "assets/none.png"\nlogo = "assets/none.svg"\n',
     args=STRICT, check=clean)
case("unknown_plugin", "an unknown plugin is ignored, even with --strict",
     toml=BASE + "\n[project.plugins.nonexistent]\n", args=STRICT, check=clean)
case("short_plugin_name", "[project.plugins.audio] is ignored (must be mkdocs-audio)",
     toml=BASE + "\n[project.plugins.audio]\n", args=STRICT, check=clean)
case("prefixed_plugin_name", "control: [project.plugins.mkdocs-audio] is accepted",
     toml=BASE + "\n[project.plugins.mkdocs-audio]\n", args=STRICT, check=lambda r: r.rc == 0)
case("jupyter_short_name", "[project.plugins.jupyter] is ignored (must be mkdocs-jupyter)",
     toml=BASE + "\n[project.plugins.jupyter]\n", args=STRICT, check=clean)
case("ignored_plugin_option", "an ignored plugin option is accepted silently",
     toml=BASE + "\n[project.plugins.glightbox]\nloop = true\n", args=STRICT, check=clean)
case("hooks_ignored", "hooks are accepted and ignored", toml=BASE + 'hooks = ["hooks.py"]\n',
     files={"hooks.py": "raise SystemExit('hook ran')\n"}, args=STRICT, check=clean)
case("palette_bad_colour", "an invalid palette colour name is accepted silently",
     toml=BASE + '\n[[project.theme.palette]]\nscheme = "default"\nprimary = "teal-ish"\n',
     args=STRICT, check=clean)
case("instant_without_site_url", "navigation.instant without site_url gives no warning",
     toml='[project]\nsite_name = "T"\n\n[project.theme]\nfeatures = ["navigation.instant"]\n',
     args=STRICT, check=clean)
case("extensions_default", "without a markdown_extensions setting the default set is on",
     files={"docs/index.md": ADMON},
     check=lambda r: r.rc == 0 and 'class="admonition note"' in r.site())
case("extensions_replace", "a markdown_extensions table replaces the defaults (tables stay on)",
     toml=BASE + "\n[project.markdown_extensions]\ntoc = {}\n", files={"docs/index.md": ADMON},
     check=lambda r: r.rc == 0 and 'class="admonition' not in r.site() and "<table" in r.site())
case("extensions_list_form", "markdown_extensions accepts a list of names",
     toml=BASE + 'markdown_extensions = ["admonition"]\n',
     files={"docs/index.md": ADMON},
     check=lambda r: r.rc == 0 and 'class="admonition note"' in r.site())
case("docs_dir_dot", 'docs_dir = "." builds but publishes zensical.toml',
     toml=BASE + 'docs_dir = "."\n', files={"index.md": HOME}, docs=False,
     check=lambda r: r.rc == 0 and r.exists("zensical.toml"))

# Hard failures
case("custom_dir_missing", "a missing theme.custom_dir fails",
     toml=BASE + '\n[project.theme]\ncustom_dir = "overrides"\n',
     check=lambda r: r.rc != 0 and "Custom theme directory does not exist" in r.out)
case("watch_missing", "a missing watch path fails", toml=BASE + 'watch = ["nope"]\n',
     check=lambda r: r.rc != 0 and "Watch path does not exist" in r.out)
case("icon_missing_front_matter", "a front-matter icon that does not exist fails the build",
     toml=BASE + 'nav = [{ "Home" = "index.md" }]\n',
     files={"docs/index.md": "---\nicon: material/numeric-11-circle-outline\n---\n\n# Home\n"},
     check=lambda r: r.rc != 0 and ("template not found" in r.out.lower()
                                    or "could not render include" in r.out))
case("icon_missing_inline", "an unknown inline icon shortcode stays as text and the build passes",
     files={"docs/index.md": "# Home\n\nX :material-nope-not-an-icon: Y\n"}, args=STRICT,
     check=lambda r: clean(r) and ":material-nope-not-an-icon:" in r.site())
case("icon_missing_social", "an extra.social icon that does not exist fails the build",
     toml=BASE + '\n[[project.extra.social]]\nicon = "fontawesome/brands/no-such-brand"\n'
     'link = "https://example.com"\n',
     check=lambda r: r.rc != 0)
case("site_url_no_scheme", "site_url without a scheme fails",
     toml='[project]\nsite_name = "T"\nsite_url = "example.com/x"\n',
     check=lambda r: r.rc != 0 and "site_url must include a scheme and host" in r.out)
case("repo_url_no_scheme", "repo_url without a scheme fails", toml=BASE + 'repo_url = "github.com/o/r"\n',
     check=lambda r: r.rc != 0 and "repo_url must include a scheme and host" in r.out)
case("dirs_overlap", "site_dir inside docs_dir fails", toml=BASE + 'site_dir = "docs/site"\n',
     check=lambda r: r.rc != 0 and "must not contain one another" in r.out)
case("theme_unknown", "an uninstalled theme.name fails",
     toml=BASE + '\n[project.theme]\nname = "nonexistent"\n',
     check=lambda r: r.rc != 0 and "not installed" in r.out)
case("theme_mkdocs", "theme.name = mkdocs fails",
     toml=BASE + '\n[project.theme]\nname = "mkdocs"\n',
     check=lambda r: r.rc != 0 and ("Theme 'mkdocs' is not installed" in r.out
                                    or "unknown statement" in r.out))
case("site_name_missing", "a missing site_name fails",
     toml='[project]\nsite_url = "https://example.com/"\n',
     check=lambda r: r.rc != 0 and "site_name" in r.out)
case("llmstxt_no_site_url", "llmstxt without site_url fails",
     toml='[project]\nsite_name = "T"\n\n[project.plugins.llmstxt.sections]\nDocs = ["*.md"]\n',
     check=lambda r: r.rc != 0 and "llmstxt requires site_url" in r.out)
case("meta_descriptions_unknown_option", "native plugins reject unknown option names",
     toml=BASE + "\n[project.plugins.meta-descriptions]\nenable_check = true\n",
     check=lambda r: r.rc != 0 and "unknown meta-descriptions option" in r.out)
case("mkdocstrings_missing", "a wrapped plugin needs its package installed",
     toml=BASE + "\n[project.plugins.mkdocstrings]\n", needs=("-mkdocstrings",),
     check=lambda r: r.rc != 0 and "mkdocstrings is not installed" in r.out)
case("new_never_overwrites", "zensical new refuses to overwrite zensical.toml", args=("new", "."),
     check=lambda r: r.rc != 0 and "already exists" in r.out)

# Behaviour to remember
for _host, _url, _want in (
    ("github", "https://github.com/o/r", "edit/master/docs/index.md"),
    ("gitlab", "https://gitlab.com/o/r", "edit/master/docs/index.md"),
    ("bitbucket", "https://bitbucket.org/o/r", "src/default/docs/index.md"),
):
    case(f"edit_uri_{_host}", f"default edit link on {_host} points at {_want}",
         toml=BASE + f'repo_url = "{_url}"\n\n[project.theme]\nfeatures = ["content.action.edit"]\n',
         check=lambda r, w=_want: r.rc == 0 and w in r.site())
case("edit_uri_other_host", "no default edit link on other hosts",
     toml=BASE + 'repo_url = "https://git.example.org/o/r"\n\n[project.theme]\n'
     'features = ["content.action.edit"]\n',
     check=lambda r: r.rc == 0 and "index.md" not in r.site())
case("draft_omitted_in_build", "build omits draft_docs pages",
     toml=BASE + 'draft_docs = """\nwip/\n"""\n', files={"docs/wip/p.md": "# P\n"},
     check=lambda r: r.rc == 0 and not r.exists("wip/p/index.html"))
case("draft_control", "control: without draft_docs the page is built",
     files={"docs/wip/p.md": "# P\n"}, check=lambda r: r.rc == 0 and r.exists("wip/p/index.html"))
_DUP = BASE + "\n[[project.plugins]]\nsearch = {}\n\n[[project.plugins]]\nsearch = {}\n"
case("search_default_on", "search is on without being listed (search box in the page)",
     check=lambda r: r.rc == 0 and "md-search" in r.site())
case("search_disabled", "[project.plugins.search] enabled = false removes the search box (search.json stays, empty)",
     toml=BASE + "\n[project.plugins.search]\nenabled = false\n",
     check=lambda r: r.rc == 0 and "md-search" not in r.site() and r.exists("search.json"))
case("plugins_mixed_forms", "[[project.plugins]] plus a [project.plugins.NAME] table is an error",
     toml=BASE + '\n[[project.plugins]]\nblog = { blog_dir = "blog" }\n\n[project.plugins.search]\n',
     check=lambda r: r.rc != 0 and "single-entry mappings" in r.out)
case("duplicate_plugin_warns", "a plugin listed twice warns", toml=_DUP,
     check=lambda r: r.rc == 0 and "specified multiple times" in r.out)
case("duplicate_plugin_strict", "a plugin listed twice fails with --strict", toml=_DUP, args=STRICT,
     check=lambda r: r.rc != 0 and "specified multiple times" in r.out)
case("blog_two_instances", "two blog instances work through [[project.plugins]]",
     toml=BASE + '\n[[project.plugins]]\nblog = { blog_dir = "blog1" }\n\n'
     '[[project.plugins]]\nblog = { blog_dir = "blog2" }\n',
     files={"docs/blog1/index.md": "# One\n", "docs/blog2/index.md": "# Two\n",
            "docs/blog1/posts/a.md": "---\ndate: 2026-01-01\n---\n\n# Post A\n\nText.\n",
            "docs/blog2/posts/b.md": "---\ndate: 2026-01-02\n---\n\n# Post B\n\nText.\n"},
     check=lambda r: r.rc == 0 and r.exists("blog1/index.html") and r.exists("blog2/index.html"))
case("plugins_list_form", "plugins = [...] under [project] is accepted",
     toml=BASE + 'plugins = ["search", { tags = {} }]\n', args=STRICT, check=clean)
case("plugins_list_form_validated", "entries in the list form are validated like table entries",
     toml=BASE + 'plugins = ["search", { tags = { bogus = true } }]\n',
     check=lambda r: r.rc != 0 and "unknown tags option: bogus" in r.out)


def _jpeg() -> bytes:
    """A noisy 320x240 JPEG at quality 95, so that re-encoding at quality 60 must shrink it."""
    try:
        import io
        import random

        from PIL import Image
    except ImportError:
        return b""
    rnd = random.Random(1)
    img = Image.new("RGB", (320, 240))
    img.putdata([(rnd.randrange(256), rnd.randrange(256), rnd.randrange(256)) for _ in range(320 * 240)])
    out = io.BytesIO()
    img.save(out, "JPEG", quality=95)
    return out.getvalue()


def _optimized_in_serve(proj: Path) -> bool:
    out, src = proj / "site/images/photo.jpg", proj / "docs/images/photo.jpg"
    return out.is_file() and out.stat().st_size < src.stat().st_size


case("optimize_serve", "optimize also optimises images during serve (since 0.1.8; the docs still say it does not)",
     toml=BASE + "\n[project.plugins.optimize]\noptimize_png = false\n",
     files={"docs/images/photo.jpg": _jpeg()}, needs=("harness:PIL",), serve=True,
     until=_optimized_in_serve, check=lambda r: _optimized_in_serve(r.dir))
case("optimize_needs_pngquant", "optimize fails the build without pngquant, even with no PNG of your own",
     toml=BASE + "\n[project.plugins.optimize]\n", needs=("no:pngquant",),
     check=lambda r: r.rc != 0 and "requires pngquant" in r.out)
case("optimize_png_off", "optimize_png = false removes the pngquant requirement",
     toml=BASE + "\n[project.plugins.optimize]\noptimize_png = false\n", check=lambda r: r.rc == 0)
case("serve_help_external_origin", "zensical serve has --external-origin (since 0.1.3)",
     args=("serve", "--help"), check=lambda r: "--external-origin" in r.out)
case("serve_redirect_with_path", "serve answers / with a 302 when site_url has a path",
     serve=True, check=lambda r: r.http.get("status") == 302 and "/t" in r.http.get("location", ""))
case("serve_no_redirect_at_root", "serve answers / directly when site_url has no path",
     toml='[project]\nsite_name = "T"\nsite_url = "https://example.com/"\n', serve=True,
     check=lambda r: r.http.get("status") == 200)

# Authoring behaviour
_SNIP = BASE + "\n[project.markdown_extensions.pymdownx.snippets]\n"
_SNIP_FILES = {"snippets/a.md": "SNIPPET-OK\n", "docs/index.md": '# Home\n\n--8<-- "snippets/a.md"\n'}
case("snippets_from_root", "control: a snippet include works when zensical runs from the project root",
     toml=_SNIP, files=_SNIP_FILES, args=STRICT, check=lambda r: clean(r) and "SNIPPET-OK" in r.site())
case("snippets_other_cwd", "run from another folder, the snippet include silently vanishes",
     toml=_SNIP, files=_SNIP_FILES, cwd="docs", args=("build", "--clean", "--strict", "-f", "../zensical.toml"),
     check=lambda r: clean(r) and "SNIPPET-OK" not in r.site())
case("escaped_link", "an escaped \\[text](x) stays literal text and passes --strict",
     files={"docs/index.md": "# Home\n\nSee \\[text](x) here.\n"}, args=STRICT,
     check=lambda r: clean(r) and "[text](x)" in r.site())
_NAV_TITLE = BASE + 'nav = ["index.md", { "About us" = "about.md" }]\n'
_NO_H1 = {"docs/about.md": "No heading, just text.\n", "docs/other.md": "No heading and not in nav.\n"}
case("title_from_nav", "a page without # H1 gets its nav title as h1 and <title> (the docs say: file name)",
     toml=_NAV_TITLE, files=_NO_H1, check=lambda r: "<h1>About us" in r.site("about/index.html")
     and "<title>About us - T</title>" in r.site("about/index.html"))
case("title_from_file", "a page without # H1 and not in the nav gets its capitalised file name",
     toml=_NAV_TITLE, files=_NO_H1, check=lambda r: "<h1>Other" in r.site("other/index.html"))

# Plugins added after 0.1.1
_PRE = ("def preprocess(html, output):\n"
        "    assert isinstance(html, str) and output == 'index.md', (type(html), output)\n"
        "    return html.replace('Hello there.', 'MARKER-FROM-PREPROCESS')\n")
_LLM = BASE + '\n[project.plugins.llmstxt]\npreprocess = "pre.py"\n\n' \
    '[project.plugins.llmstxt.sections]\nDocs = ["*.md"]\n'
case("llmstxt_preprocess_ok", "llmstxt preprocess: script gets (html: str, output) and its return value is used (since 0.1.2)",
     toml=_LLM, files={"pre.py": _PRE, "docs/index.md": "# Home\n\nHello there.\n"},
     check=lambda r: r.rc == 0 and "MARKER-FROM-PREPROCESS" in r.site("index.md"))
case("llmstxt_preprocess_missing", "a missing llmstxt preprocess script fails", toml=_LLM,
     check=lambda r: r.rc != 0 and "preprocess script not found" in r.out)
case("git_authors", "git-authors lists authors from git (since 0.1.5)",
     toml=BASE + "\n[project.plugins.git-authors]\n", git=True, needs=("git",),
     files={"docs/index.md": "# Home\n\n{{ git_page_authors }}\n"},
     check=lambda r: r.rc == 0 and "Test Author" in r.site())
case("git_revision_date", "git-revision-date-localized shows git dates (since 0.1.3)",
     toml=BASE + '\n[project.plugins.git-revision-date-localized]\ntype = "iso_date"\n',
     git=True, needs=("git",), check=lambda r: r.rc == 0 and "2026-01-15" in r.site())
case("git_not_a_repo", "a git plugin outside a git repository fails the build (fallback_to_build_date avoids it)",
     toml=BASE + "\n[project.plugins.git-revision-date-localized]\n", needs=("git",),
     check=lambda r: r.rc != 0 and "not a git repository" in r.out)
case("git_not_a_repo_fallback", "with fallback_to_build_date = true the build date is used instead",
     toml=BASE + "\n[project.plugins.git-revision-date-localized]\nfallback_to_build_date = true\n",
     needs=("git",), check=lambda r: r.rc == 0)
_GITDATES = BASE + '\n[project.plugins.git-revision-date-localized]\ntype = "iso_date"\n'
case("git_shallow_warns", "in a depth-1 clone the git plugins warn and show a wrong (newer) date",
     toml=_GITDATES, git="shallow", needs=("git",),
     check=lambda r: r.rc == 0 and "shallow repository" in r.out
     and "2026-02-20" in r.site() and "2026-01-15" not in r.site())
case("git_shallow_strict", "in a depth-1 clone --strict turns the shallow warning into a build error",
     toml=_GITDATES, git="shallow", needs=("git",), args=STRICT,
     check=lambda r: r.rc != 0 and "shallow repository" in r.out)
_NB = json.dumps({
    "cells": [
        {"cell_type": "markdown", "id": "intro", "metadata": {}, "source": ["# Notebook title\n", "Some text"]},
        {"cell_type": "code", "id": "hello", "execution_count": 1, "metadata": {},
         "outputs": [{"output_type": "stream", "name": "stdout", "text": ["hello-output\n"]}],
         "source": ["print('hello-output')"]},
    ],
    "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                 "language_info": {"name": "python"}},
    "nbformat": 4, "nbformat_minor": 5,
})
case("jupyter_notebook", "mkdocs-jupyter renders a notebook (since 0.1.7)",
     toml=BASE + "\n[project.plugins.mkdocs-jupyter]\n", files={"docs/nb.ipynb": _NB},
     needs=("nbconvert", "jupytext"),
     check=lambda r: r.rc == 0 and "hello-output" in r.site("nb/index.html"))
case("jupyter_runtime_missing", "mkdocs-jupyter without nbconvert and jupytext fails",
     toml=BASE + "\n[project.plugins.mkdocs-jupyter]\n", needs=("-nbconvert",),
     check=lambda r: r.rc != 0 and "notebook support is not installed" in r.out)


# --------------------------------------------------------------------------- the runner

def python_of(zensical: str) -> str:
    try:
        first = Path(shutil.which(zensical) or zensical).read_text(errors="ignore").splitlines()[0]
        if first.startswith("#!"):
            return first[2:].strip().split()[0]
    except (OSError, IndexError):
        pass
    return sys.executable


def module_present(py: str, module: str) -> bool:
    code = f"import importlib.util, sys; sys.exit(0 if importlib.util.find_spec({module!r}) else 1)"
    return subprocess.run([py, "-c", code], capture_output=True).returncode == 0


def satisfied(needs, py: str) -> str | None:
    """Why a case cannot run, or None. "git", "no:tool" (tool must not be on PATH), "-mod" (mod
    must be absent), "harness:mod" (mod must be importable by this script itself), otherwise mod
    must be importable by zensical's own Python."""
    for need in needs:
        if need == "git":
            if not shutil.which("git"):
                return "git is not installed"
        elif need.startswith("no:"):
            if shutil.which(need[3:]):
                return f"{need[3:]} is installed"
        elif need.startswith("harness:"):
            if not importlib.util.find_spec(need[8:]):
                return f"{need[8:]} is not installed for the harness (pip install {need[8:]})"
        elif need.startswith("-"):
            if module_present(py, need[1:]):
                return f"{need[1:]} is installed"
        elif not module_present(py, need):
            return f"{need} is not installed"
    return None


GIT_ENV = {
    "GIT_AUTHOR_NAME": "Test Author", "GIT_AUTHOR_EMAIL": "author@example.com",
    "GIT_COMMITTER_NAME": "Test Author", "GIT_COMMITTER_EMAIL": "author@example.com",
    "GIT_AUTHOR_DATE": "2026-01-15T10:00:00Z", "GIT_COMMITTER_DATE": "2026-01-15T10:00:00Z",
}


def build_project(c: dict, base: Path, env: dict) -> Path:
    proj = base / c["name"]
    shutil.rmtree(proj, ignore_errors=True)
    proj.mkdir(parents=True)
    files = dict(c["files"])
    if c["docs"] and "docs/index.md" not in files:
        files["docs/index.md"] = HOME
    if c["toml"] is not None:
        files["zensical.toml"] = c["toml"]
    if c["yml"] is not None:
        files[c["yml_name"]] = c["yml"]
    for rel, content in files.items():
        path = proj / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content if isinstance(content, bytes) else content.encode())
    if c["git"]:
        for cmd in (["init", "-q"], ["add", "-A"], ["commit", "-q", "-m", "first"]):
            subprocess.run(["git", *cmd], cwd=proj, env=env, check=True, capture_output=True)
    if c["git"] == "shallow":
        # A second, later commit, then a depth-1 clone: what a default CI checkout looks like.
        later = {**env, "GIT_AUTHOR_DATE": "2026-02-20T10:00:00Z", "GIT_COMMITTER_DATE": "2026-02-20T10:00:00Z"}
        (proj / "docs/second.md").write_text("# Second\n")
        for cmd in (["add", "-A"], ["commit", "-q", "-m", "second"]):
            subprocess.run(["git", *cmd], cwd=proj, env=later, check=True, capture_output=True)
        clone = base / (c["name"] + "-shallow")
        shutil.rmtree(clone, ignore_errors=True)
        subprocess.run(["git", "clone", "-q", "--depth", "1", f"file://{proj}", str(clone)], env=env,
                       check=True, capture_output=True)
        return clone
    return proj


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def run_serve(zensical: str, proj: Path, env: dict, until=None) -> Run:
    port = free_port()
    log = proj / "serve.log"
    with log.open("w") as handle:
        proc = subprocess.Popen([zensical, "serve", "-a", f"127.0.0.1:{port}"], cwd=proj, env=env,
                                stdout=handle, stderr=subprocess.STDOUT, start_new_session=True)
    info: dict = {}
    try:
        deadline = time.time() + 90
        while time.time() < deadline and proc.poll() is None and not info:
            try:
                conn = http.client.HTTPConnection("127.0.0.1", port, timeout=3)
                conn.request("GET", "/")
                resp = conn.getresponse()
                info = {"status": resp.status, "location": resp.getheader("Location") or ""}
                conn.close()
            except OSError:
                time.sleep(0.5)
        while until and time.time() < deadline and proc.poll() is None and not until(proj):
            time.sleep(0.5)
    finally:
        try:
            os.killpg(proc.pid, signal.SIGTERM)
        except ProcessLookupError:
            pass
        proc.wait(timeout=20)
    return Run(0, ANSI.sub("", log.read_text(errors="replace")), proj, info)


def run_case(c: dict, zensical: str, base: Path, env: dict) -> Run:
    case_env = {**env, **(GIT_ENV if c["git"] else {})}
    proj = build_project(c, base, case_env)
    if c["serve"]:
        return run_serve(zensical, proj, case_env, c["until"])
    done = subprocess.run([zensical, *c["args"]], cwd=proj / c["cwd"], env=case_env, capture_output=True,
                          text=True, timeout=300)
    return Run(done.returncode, ANSI.sub("", (done.stdout or "") + (done.stderr or "")), proj)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--zensical", default="zensical", help="zensical executable (default: from PATH)")
    ap.add_argument("-k", default="", help="run only cases whose name contains this text")
    ap.add_argument("-v", action="store_true", help="show the output tail of every case")
    ap.add_argument("--list", action="store_true", help="list the cases and exit")
    ap.add_argument("--keep", metavar="DIR", help="build in DIR and keep the projects")
    opts = ap.parse_args()

    if opts.list:
        for c in CASES:
            print(f"{c['name']:34} {c['claim']}")
        return 0
    zensical = shutil.which(opts.zensical) or opts.zensical
    version = subprocess.run([zensical, "--version"], capture_output=True, text=True)
    if version.returncode != 0:
        print(f"cannot run {zensical!r}: install it with `pip install zensical`", file=sys.stderr)
        return 2
    py = python_of(zensical)
    env = {**os.environ, "NO_COLOR": "1", "TERM": "dumb", "PYTHONIOENCODING": "utf-8"}
    print(f"zensical: {version.stdout.strip() or version.stderr.strip()}  ({zensical})")

    base = Path(opts.keep) if opts.keep else Path(tempfile.mkdtemp(prefix="zensical-behaviour-"))
    base.mkdir(parents=True, exist_ok=True)
    env["GIT_CEILING_DIRECTORIES"] = str(base.resolve())   # a project outside git must not find an outer repository
    counts = {"PASS": 0, "FAIL": 0, "SKIP": 0}
    try:
        for c in CASES:
            if opts.k and opts.k not in c["name"]:
                continue
            reason = satisfied(c["needs"], py)
            if reason:
                counts["SKIP"] += 1
                print(f"SKIP  {c['name']:34} {reason}")
                continue
            try:
                result = run_case(c, zensical, base, env)
                passed = bool(c["check"](result))
            except Exception as error:  # a crashing case is a failing case
                result, passed = Run(-1, f"harness error: {error!r}", base / c["name"]), False
            counts["PASS" if passed else "FAIL"] += 1
            print(f"{'PASS' if passed else 'FAIL'}  {c['name']:34} {c['claim']}")
            if opts.v or not passed:
                tail = [ln for ln in result.out.splitlines() if ln.strip()][-6:]
                print(f"        exit {result.rc}" + (f", http {result.http}" if result.http else ""))
                for line in tail:
                    print("        | " + line[:150])
    finally:
        if not opts.keep:
            shutil.rmtree(base, ignore_errors=True)
    print(f"\n{counts['PASS']} passed, {counts['FAIL']} failed, {counts['SKIP']} skipped")
    return 1 if counts["FAIL"] else 0


if __name__ == "__main__":
    sys.exit(main())
