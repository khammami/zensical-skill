#!/usr/bin/env python3
"""Static checks for a zensical.toml: mistakes Zensical accepts silently or reports poorly.

Every rule was observed on Zensical 0.1.8 (evidence in references/pitfalls.md, tests/behaviour). Examples: keys that
fell into a [project.theme] table, array-valued exclude_docs, unknown or renamed plugins, plugin
options that are ignored, nav/CSS/JS/logo files that do not exist (the build still says "No issues
found"), navigation.instant without site_url, icon names that do not exist (the build fails).

The plugin table is read as TEXT from the installed `zensical/config.py` (never imported), so it
follows the version you actually build with; without zensical installed it uses the bundled 0.1.8
snapshot below. This does not replace `zensical build --strict`; it covers what that build ignores.

Usage:  python3 lint_config.py [zensical.toml] [--strict] [--no-icons]
Exit:   1 if any ERROR (with --strict also any WARN), 2 if the file cannot be read, else 0.
Needs Python 3.11+ (tomllib) or `pip install tomli`; stdlib only otherwise.
"""
from __future__ import annotations

import argparse
import ast
import fnmatch
import importlib.util
import re
import shutil
import sys
from pathlib import Path
from urllib.parse import urlsplit

try:
    import tomllib  # Python 3.11+
except ModuleNotFoundError:  # pragma: no cover
    try:
        import tomli as tomllib  # type: ignore
    except ModuleNotFoundError:
        print("Need Python 3.11+ (tomllib) or `pip install tomli`.", file=sys.stderr)
        sys.exit(2)

SNAPSHOT_VERSION = "0.1.8"

# ---- facts from zensical 0.1.8: zensical/config.py ("known", string/list/bool settings) -----------
STR_KEYS = {"site_name", "site_url", "site_description", "site_author", "docs_dir", "site_dir", "dev_addr",
            "copyright", "repo_url", "repo_name", "edit_uri", "edit_uri_template", "remote_branch",
            "remote_name", "exclude_docs", "draft_docs", "not_in_nav"}
LIST_KEYS = {"watch", "extra_css", "extra_javascript", "extra_templates", "nav"}
BOOL_KEYS = {"strict", "use_directory_urls"}
KNOWN_KEYS = STR_KEYS | LIST_KEYS | BOOL_KEYS | {
    "theme", "extra", "plugins", "markdown_extensions", "validation", "hooks", "google_analytics", "pages",
    "config_file_path", "mdx_configs"}
PROJECT_KEYS = STR_KEYS | LIST_KEYS | BOOL_KEYS | {"theme", "extra", "plugins", "markdown_extensions", "validation"}
# Strong signals only (a plugin option or user data may legitimately reuse other names, e.g. `watch`)
STRONG_KEYS = {"nav", "extra_css", "extra_javascript", "extra_templates", "docs_dir", "site_dir", "exclude_docs",
               "draft_docs", "not_in_nav", "site_name", "site_url", "use_directory_urls", "theme"}

# keys that are certainly [project] settings when they show up inside a table that was opened by mistake
EXTRA_BANNED = PROJECT_KEYS - {"theme", "extra", "copyright", "validation"}   # `extra` holds user data
PLUGIN_OPTION_BANNED = STRONG_KEYS - {"theme"}

# ---- plugin table: canonical plugin name -> options Zensical accepts but IGNORES -----------------------
# Snapshot of `_PLUGIN_UNSUPPORTED_OPTIONS` in zensical 0.1.8. Its keys are the plugins Zensical implements.
SNAPSHOT_PLUGINS = {
    "api-autonav": (),
    "autorefs": (),
    "awesome-nav": (),
    "blog": (),
    "callouts": ("aliases", "breakless_lists", "title_from_first_bold",),
    "exclude": (),
    "gh-admonitions": (),
    "git-authors": (),
    "git-revision-date-localized": (),
    "glightbox": (
        "touchNavigation", "loop", "effect", "slide_effect", "zoomable", "draggable", "background",
        "shadow",
    ),
    "include-markdown": (
        "trailing_newlines", "comments", "rewrite_relative_urls", "heading_offset", "order", "start",
        "end", "exclude", "cache", "cache_dir", "recursive",
    ),
    "literate-nav": (),
    "llmstxt": (),
    "macros": (),
    "markdown-exec": (),
    "markdownextradata": (),
    "meta": (),
    "meta-descriptions": (),
    "mike": ("css_dir", "javascript_dir",),
    "minify": (),
    "mkdocs-audio": (),
    "mkdocs-autoapi": (),
    "mkdocs-jupyter": (),
    "mkdocs-nav-weight": (),
    "mkdocs-video": (),
    "mkdocstrings": ("watch",),
    "offline": (),
    "optimize": (),
    "privacy": (),
    "redirects": (),
    "rss": (),
    "search": (
        "fields", "indexing", "jieba_dict", "jieba_dict_user", "lang", "min_search_length", "pipeline",
        "prebuild_index",
    ),
    "social": (),
    "table-reader": (),
    "tags": (
        "tags_compare", "tags_compare_reverse", "tags_pages_compare", "tags_pages_compare_reverse",
        "tags_file", "tags_extra_files", "export", "export_file", "export_only",
    ),
}
# Extensions Zensical enables when `markdown_extensions` is omitted (DEFAULT_MARKDOWN_EXTENSIONS, 0.1.8).
# Writing any markdown_extensions table or list REPLACES this set (toc, tables, superfences stay on).
SNAPSHOT_DEFAULT_EXTENSIONS = (
    "abbr", "admonition", "attr_list", "def_list", "footnotes", "md_in_html", "toc", "pymdownx.arithmatex",
    "pymdownx.betterem", "pymdownx.caret", "pymdownx.details", "pymdownx.emoji", "pymdownx.highlight",
    "pymdownx.inlinehilite", "pymdownx.keys", "pymdownx.magiclink", "pymdownx.mark", "pymdownx.smartsymbols",
    "pymdownx.superfences", "pymdownx.tabbed", "pymdownx.tasklist", "pymdownx.tilde")
DOCS_ONLY_PLUGINS = {"section-index"}  # listed as supported in the docs, native, entry itself is ignored
RENAMED_PLUGINS = {"audio": "mkdocs-audio", "video": "mkdocs-video", "autoapi": "mkdocs-autoapi",
                   "nav-weight": "mkdocs-nav-weight", "jupyter": "mkdocs-jupyter"}  # docs: "must be configured as mkdocs-..."
NOT_SUPPORTED_PLUGINS = {
    "gen-files": "listed as unsupported in the docs; generate the files in CI, or use autoapi/api-autonav",
    "open-in-new-tab": "listed as unsupported in the docs; copy its JavaScript into extra_javascript",
    "git-committers": "only planned (docs roadmap); git-authors and git-revision-date-localized exist since 0.1.5 / 0.1.3",
}
MULTI_INSTANCE = {"tags", "blog", "social", "privacy", "optimize", "rss"}  # duplicates are not diagnosed for these
META_DESC_OPTIONS = {"enabled", "export_csv", "quiet", "enable_checks", "min_length", "max_length", "trim",
                     "fallback_if_short"}

# ---- theme facts (docs setup/*.md + the shipped templates/JS) ---------------------------------------------
DOCUMENTED_FEATURES = {
    "announce.dismiss", "content.action.copy", "content.action.edit", "content.action.view", "content.code.annotate",
    "content.code.copy", "content.code.select", "content.footnote.tooltips", "content.tabs.link", "content.tooltips",
    "header.autohide", "navigation.expand", "navigation.footer", "navigation.indexes", "navigation.instant",
    "navigation.instant.prefetch", "navigation.instant.progress", "navigation.instant.preview", "navigation.path",
    "navigation.prune", "navigation.sections", "navigation.tabs", "navigation.tabs.sticky", "navigation.top",
    "navigation.tracking", "search.highlight", "toc.follow", "toc.integrate"}
PRIMARY = {"red", "pink", "purple", "deep-purple", "indigo", "blue", "light-blue", "cyan", "teal", "green",
           "light-green", "lime", "yellow", "amber", "orange", "deep-orange", "brown", "grey", "blue-grey",
           "black", "white", "custom"}
ACCENT = PRIMARY - {"brown", "grey", "blue-grey", "black", "white"}
EDIT_URI_DEFAULT = {"github.com": "edit/master/<docs_dir>", "gitlab.com": "edit/master/<docs_dir>",
                    "bitbucket.org": "src/default/<docs_dir>"}  # zensical/config.py

findings: list[tuple[str, str, str]] = []


def add(level: str, where: str, msg: str) -> None:
    findings.append((level, where, msg))


# ----------------------------------------------------------------------------------------- helpers
def installed_zensical():
    """(version, ignored-options table, default extension names), read from the installed package without importing it."""
    version = None
    try:
        from importlib import metadata
        version = metadata.version("zensical")
    except Exception:
        pass
    try:
        spec = importlib.util.find_spec("zensical")
    except (ImportError, ValueError):
        return version, None, None
    for loc in (spec.submodule_search_locations or []) if spec else []:
        cfg = Path(loc) / "config.py"
        if not cfg.is_file():
            continue
        table = exts = None
        try:
            tree = ast.parse(cfg.read_text(encoding="utf-8"))
            for node in tree.body:
                targets = node.targets if isinstance(node, ast.Assign) else (
                    [node.target] if isinstance(node, ast.AnnAssign) else [])
                names = {t.id for t in targets if isinstance(t, ast.Name)}
                if "_PLUGIN_UNSUPPORTED_OPTIONS" in names:
                    value = ast.literal_eval(node.value)
                    table = value if isinstance(value, dict) else None
                elif "DEFAULT_MARKDOWN_EXTENSIONS" in names and isinstance(node.value, ast.Dict):
                    exts = [k.value for k in node.value.keys if isinstance(k, ast.Constant)]
        except (OSError, SyntaxError, ValueError):
            pass
        if table is not None:
            return version, table, exts
    return version, None, None


def installed_themes():
    """Names of installed MkDocs-style theme packages (the entry-point group Zensical reads), or None."""
    try:
        from importlib import metadata
        return {ep.name for ep in metadata.entry_points(group="mkdocs.themes")}
    except Exception:
        return None


def icon_base():
    for mod in ("zensical_ui", "zensical"):
        try:
            spec = importlib.util.find_spec(mod)
        except (ImportError, ValueError):
            continue
        for loc in (spec.submodule_search_locations or []) if spec else []:
            p = Path(loc) / "templates" / ".icons"
            if p.is_dir():
                return p
    return None


def front_matter_icon(path: Path):
    try:
        head = path.read_text(encoding="utf-8", errors="replace")[:6000]
    except OSError:
        return None
    m = re.match(r"^---\s*\n(.*?)\n---\s*(\n|$)", head, re.S)
    im = re.search(r"^icon:\s*(.+?)\s*$", m.group(1), re.M) if m else None
    return (re.sub(r"\s+#.*$", "", im.group(1)).strip().strip("'\"") or None) if im else None


def nav_pages(nav, out=None):
    out = [] if out is None else out
    if isinstance(nav, str):
        out.append(nav)
    elif isinstance(nav, list):
        for item in nav:
            nav_pages(item, out)
    elif isinstance(nav, dict):
        for v in nav.values():
            nav_pages(v, out)
    return out


def version_tuple(v: str | None):
    m = re.match(r"(\d+)\.(\d+)\.(\d+)", v or "")
    return tuple(map(int, m.groups())) if m else None


def nav_normalise(p: str) -> str:
    """Zensical 0.1.6+ drops './' and repeated separators in nav paths, nothing else."""
    if p.startswith("/"):
        return p
    return "/".join(s for s in p.split("/") if s not in ("", "."))


def git_dir(root: Path):
    """The .git directory at or above `root` (following a `gitdir:` file), or None."""
    for d in (root, *root.parents):
        entry = d / ".git"
        if entry.is_dir():
            return entry
        if entry.is_file():
            m = re.match(r"gitdir:\s*(.+)", entry.read_text(encoding="utf-8", errors="replace"))
            return (d / m.group(1).strip()).resolve() if m else entry
    return None


GIT_FALLBACK = {"git-revision-date-localized": "fallback_to_build_date", "git-authors": "fallback_to_empty"}


def missing_modules(*names: str) -> list:
    """Modules that cannot be found by this Python (only meaningful when zensical runs in it too)."""
    return [n for n in names if importlib.util.find_spec(n) is None]


def is_url(s: str) -> bool:
    return bool(re.match(r"^[a-z][a-z0-9+.-]*:", s, re.I)) or s.startswith("//")


def excluded(rel: str, patterns: str) -> bool:
    """Approximate .gitignore matching for exclude_docs (no negation); enough to skip excluded pages."""
    parts = rel.split("/")
    for pat in patterns.splitlines():
        pat = pat.strip()
        if not pat or pat.startswith(("#", "!")):
            continue
        anchored = pat.startswith("/") or "/" in pat.rstrip("/")
        pat = pat.strip("/")
        if anchored:
            if any(fnmatch.fnmatchcase("/".join(parts[:i]), pat) for i in range(1, len(parts) + 1)):
                return True
        elif any(fnmatch.fnmatchcase(p, pat) for p in parts):
            return True
    return False


def plugin_pairs(value):
    """Zensical accepts a table {name = {...}} or a list of names / single-entry tables."""
    if isinstance(value, dict):
        return list(value.items())
    pairs = []
    for item in value if isinstance(value, list) else []:
        if isinstance(item, str):
            pairs.append((item, {}))
        elif isinstance(item, dict) and len(item) == 1:
            pairs.append(next(iter(item.items())))
    return pairs


def extension_table(value) -> dict:
    """Mirror Zensical's hoisting: `pymdownx.x`, `pymdownx.blocks.x`, `zensical.x` nested tables, or a list."""
    out: dict = {}
    if isinstance(value, dict):
        value = dict(value)
        pm = value.pop("pymdownx", None)
        for ext, conf in (pm.items() if isinstance(pm, dict) else []):
            if ext == "blocks" and isinstance(conf, dict):
                for block, c in conf.items():
                    value[f"pymdownx.blocks.{block}"] = c
            else:
                value[f"pymdownx.{ext}"] = conf
        zn = value.pop("zensical", None)
        for ext, conf in (zn.items() if isinstance(zn, dict) else []):
            if ext == "extensions" and isinstance(conf, dict):
                for key, c in conf.items():
                    value[f"zensical.extensions.{key}"] = c
            else:
                value[f"zensical.{ext}"] = conf
        items = list(value.items())
    else:
        items = []
        for it in value if isinstance(value, list) else []:
            if isinstance(it, str):
                items.append((it, {}))
            elif isinstance(it, dict) and len(it) == 1:
                items.append(next(iter(it.items())))
    for k, v in items:
        out[k] = v if isinstance(v, dict) else {}
    return out


def scan_tree(node, where: str, banned: set, depth: int = 0, recurse: bool = True) -> None:
    """Report [project] settings captured by a sub-table (every key after a [project.*] header belongs to it)."""
    if depth > 4:
        return
    if isinstance(node, list):
        for i, item in enumerate(node):
            scan_tree(item, f"{where}[{i}]", banned, depth + 1, recurse)
    elif isinstance(node, dict):
        for k, v in node.items():
            if k in banned:
                add("ERROR", f"{where}.{k}",
                    f"'{k}' is a [project] setting but sits inside [{where}]: every key after a [project.*] header "
                    f"belongs to that table, so Zensical silently ignores it. Move it above the first [project.*] header.")
            elif recurse:
                scan_tree(v, f"{where}.{k}", banned, depth + 1, recurse)


# --------------------------------------------------------------------------------------------- checks
def check(cfg_path: Path, args) -> str:
    try:
        data = tomllib.loads(cfg_path.read_text(encoding="utf-8"))
    except tomllib.TOMLDecodeError as exc:
        add("ERROR", "TOML syntax", str(exc))
        return "none"
    version, live_table, live_exts = installed_zensical()
    table = live_table if live_table is not None else SNAPSHOT_PLUGINS
    source = (f"installed zensical {version}" if live_table is not None
              else f"bundled {SNAPSHOT_VERSION} snapshot, zensical not installed here")
    if version and version != SNAPSHOT_VERSION:
        add("INFO", "version", f"installed zensical is {version}; the other rules were written for {SNAPSHOT_VERSION} "
                               f"(run scripts/check_latest.py)")

    root = cfg_path.parent.resolve()
    if isinstance(data.get("project"), dict):
        cfg = data["project"]
        outside = [k for k in data if k != "project"]
        mine = [k for k in outside if k in KNOWN_KEYS]
        other = [k for k in outside if k not in KNOWN_KEYS]
        if mine:
            add("WARN", ", ".join(mine), "Zensical setting(s) outside [project]: once a [project] table exists, Zensical reads "
                                         "only that table and silently drops everything else. Move them under [project].")
        if other:
            add("INFO", ", ".join(other), "outside [project]: ignored by Zensical (fine if another tool reads this file)")
    else:
        cfg = data
        add("INFO", "structure", "no [project] table: bare top-level keys work, but the docs and `zensical new` use [project]")

    if not isinstance(cfg.get("site_name"), str) or not cfg.get("site_name"):
        add("ERROR", "site_name", "missing or not a string (the only required setting)")

    # ---- unknown keys and value types
    for k in cfg:
        if k not in KNOWN_KEYS:
            add("WARN", k, "unknown setting: Zensical warns 'Unrecognised configuration name' (an error with --strict). "
                           "A typo, or a key that belongs in a sub-table?")
    if "hooks" in cfg:
        add("WARN", "hooks", "listed as not yet supported (docs: compatibility/mkdocs/migration.md); move the logic to CI")
    for k in ("exclude_docs", "draft_docs", "not_in_nav"):
        if k in cfg and not isinstance(cfg[k], str):
            add("ERROR", k, f"must be one multi-line string with one .gitignore pattern per line, not "
                            f"{type(cfg[k]).__name__} (build error: '{k}' must be a str)")
    for k in STR_KEYS - {"exclude_docs", "draft_docs", "not_in_nav"}:
        if k in cfg and not isinstance(cfg[k], str):
            add("ERROR", k, f"must be a string, found {type(cfg[k]).__name__}")
    for k in LIST_KEYS:
        if k in cfg and not isinstance(cfg[k], list):
            add("ERROR", k, f"must be an array, found {type(cfg[k]).__name__}")
    for k in BOOL_KEYS:
        if k in cfg and not isinstance(cfg[k], bool):
            add("ERROR", k, f"must be true/false, found {type(cfg[k]).__name__}")
    if "extra" in cfg and not isinstance(cfg["extra"], dict):
        add("ERROR", "extra", "must be a table (build error: 'extra' must be a dict)")
    if "theme" in cfg and not isinstance(cfg["theme"], (str, dict)):
        add("ERROR", "theme", "must be a table (or a theme name string)")

    # ---- keys captured by sub-tables
    theme = cfg["theme"] if isinstance(cfg.get("theme"), dict) else (
        {"name": cfg["theme"]} if isinstance(cfg.get("theme"), str) else {})
    scan_tree(theme, "project.theme", PROJECT_KEYS)
    scan_tree(cfg.get("validation"), "project.validation", PROJECT_KEYS)
    extra_cfg = cfg.get("extra") if isinstance(cfg.get("extra"), dict) else {}
    scan_tree(extra_cfg, "project.extra", EXTRA_BANNED, recurse=False)      # inner tables hold user data
    social = extra_cfg.get("social")
    scan_tree(social if isinstance(social, list) else [], "project.extra.social", PROJECT_KEYS)
    plugins_raw = cfg.get("plugins")
    if isinstance(plugins_raw, dict):
        for pname, popts in plugins_raw.items():
            if isinstance(popts, dict):
                scan_tree(popts, f"project.plugins.{pname}", PLUGIN_OPTION_BANNED, recurse=False)
        for name in plugins_raw:
            if name in PROJECT_KEYS:
                add("ERROR", f"project.plugins.{name}", f"'{name}' is a [project] setting but sits inside "
                    f"[project.plugins]: it is read as a plugin name and silently ignored. Move it above the first [project.*] header.")
    mdx_raw = cfg.get("markdown_extensions")
    if isinstance(mdx_raw, dict):
        for name in mdx_raw:
            if name in PROJECT_KEYS:
                add("ERROR", f"project.markdown_extensions.{name}", f"'{name}' is a [project] setting but sits inside "
                    f"[project.markdown_extensions]. Move it above the first [project.*] header.")

    # ---- paths (rules from zensical/config.py; docs_dir = "." is documented as unsupported)
    docs_rel, site_rel = cfg.get("docs_dir", "docs"), cfg.get("site_dir", "site")
    docs_dir = site_dir = None
    if isinstance(docs_rel, str):
        if docs_rel == "":
            add("ERROR", "docs_dir", "must not be empty")
        elif Path(docs_rel).is_absolute():
            add("ERROR", "docs_dir", "must be a relative path")
        else:
            d = (root / docs_rel).resolve()
            if not d.is_relative_to(root):
                add("ERROR", "docs_dir", "must be within the project root")
            elif d != root and not d.is_dir():
                add("ERROR", "docs_dir", f"Docs directory does not exist: {docs_rel}")
            else:
                docs_dir = d
                if d == root:
                    add("WARN", "docs_dir", "'.' is documented as unsupported (temporary limitation). 0.1.8 builds it but treats the "
                                            "whole project folder as docs: zensical.toml and every other file are copied into site/. "
                                            "Use a sub-folder such as docs/.")
    if isinstance(site_rel, str):
        if site_rel == "":
            add("ERROR", "site_dir", "must not be empty")
        else:
            s = Path(site_rel)
            s = (s if s.is_absolute() else root / s).resolve()
            if not s.is_relative_to(root):
                add("ERROR", "site_dir", "must be within the project root")
            else:
                site_dir = s
    if docs_dir and site_dir and (docs_dir.is_relative_to(site_dir) or (docs_dir != root and site_dir.is_relative_to(docs_dir))):
        add("ERROR", "site_dir", "docs_dir and site_dir must be different and must not contain one another")
    docs = docs_dir if docs_dir and docs_dir.is_dir() else None
    docs_label = docs_rel if isinstance(docs_rel, str) else "docs"
    exclude = cfg.get("exclude_docs") if isinstance(cfg.get("exclude_docs"), str) else ""

    site_url = cfg.get("site_url") if isinstance(cfg.get("site_url"), str) else ""
    for key in ("site_url", "repo_url"):
        v = cfg.get(key)
        if isinstance(v, str) and v:
            try:
                u = urlsplit(v)
                ok = bool(u.scheme and u.netloc)
            except ValueError:
                ok = False
            if not ok:
                add("ERROR", key, f"{v!r} must include a scheme and host, e.g. https://example.com/ (build error: "
                                  f"{key} must include a scheme and host)")
    if not site_url:
        add("INFO", "site_url", "not set: no canonical URL in the HTML head, and navigation.instant*, llmstxt and social "
                                "cards need it (fine for offline builds)")
    watch = cfg.get("watch")
    for w in watch if isinstance(watch, list) else []:
        if isinstance(w, str) and not (root / w).exists():
            add("ERROR", "watch", f"Watch path does not exist: {w} (build error)")

    # ---- nav
    nav = cfg.get("nav")
    in_nav: set[str] = set()
    if isinstance(nav, list):
        old_nav = (version_tuple(version) or (9, 9, 9)) < (0, 1, 6)
        for p in nav_pages(nav):
            if not isinstance(p, str) or is_url(p):
                continue
            norm = nav_normalise(p)
            in_nav.add(norm.lstrip("/"))
            if re.search(r"(^|/)\.\.(/|$)", p) or "?" in p or "#" in p:
                add("WARN", "nav", f"{p!r}: '..', '?query' and '#fragment' are not resolved in nav paths, so the entry is a "
                                   f"dead link. Use the plain path from docs_dir, e.g. 'guide/page.md'")
            elif norm != p and old_nav:
                add("WARN", "nav", f"{p!r}: Zensical {version} does not normalise './' or '//' in nav paths (0.1.6+ does), "
                                   f"so the entry is a dead link")
            elif docs and not (docs / norm).is_file():
                add("WARN", "nav", f"{p!r} does not exist in {docs_label}/. Zensical builds without any warning, even with "
                                   f"--strict, and renders a dead link in the navigation")

    # ---- extra_css / extra_javascript / logo / favicon: missing files are silent
    for key in ("extra_css", "extra_javascript"):
        entries = cfg.get(key)
        for e in entries if isinstance(entries, list) else []:
            p = e.get("path") if isinstance(e, dict) else e
            if isinstance(p, str) and not is_url(p) and docs and not (docs / p).is_file():
                add("WARN", key, f"{p!r} not found in {docs_label}/ (paths are relative to docs_dir). The build passes silently and "
                                 f"the page requests a missing file (404 at view time)")
    for key in ("logo", "favicon"):
        v = theme.get(key)
        if key == "favicon" and v == "assets/images/favicon.png":
            continue  # the theme ships this file
        if isinstance(v, str) and not is_url(v) and docs and not (docs / v).is_file():
            add("WARN", f"theme.{key}", f"{v!r} not found in {docs_label}/ (relative to docs_dir). The build passes silently and the "
                                        f"page shows a broken image; use theme.icon.logo for a bundled icon")
    custom = theme.get("custom_dir")
    if isinstance(custom, str) and not (root / custom).is_dir():
        add("ERROR", "theme.custom_dir", f"Custom theme directory does not exist: {custom} (build error)")

    # ---- plugins
    if isinstance(plugins_raw, list):
        bad = [e for e in plugins_raw if not (isinstance(e, str) or (isinstance(e, dict) and len(e) == 1))]
        if bad:
            add("ERROR", "plugins", "plugin entries must be names or single-entry mappings (build error). Mixing [[project.plugins]] "
                                    "with [project.plugins.NAME] tables causes this: put every plugin into the array")
    seen: dict[str, str] = {}
    for raw, opts in plugin_pairs(plugins_raw):
        if not isinstance(raw, str):
            continue
        name = raw.removeprefix("material/")
        canon = name.split("/", 1)[0] if name.startswith(("social/", "privacy/", "optimize/")) else name
        where = f"plugins.{raw}"
        if canon in RENAMED_PLUGINS:
            add("WARN", where, f"must be configured as '{RENAMED_PLUGINS[canon]}' (docs); '{canon}' is silently ignored")
            continue
        if canon in NOT_SUPPORTED_PLUGINS:
            add("WARN", where, "silently ignored by Zensical (even with --strict): " + NOT_SUPPORTED_PLUGINS[canon])
            continue
        if canon not in table and canon not in DOCS_ONLY_PLUGINS:
            add("WARN", where, f"not a plugin Zensical implements ({source}), so it is silently ignored, even with --strict. "
                               f"Check references/plugins-extensions.md; newer releases may add plugins (scripts/check_latest.py)")
            continue
        if canon not in MULTI_INSTANCE:
            if name in seen:
                add("WARN", where, "listed more than once: Zensical warns (an error with --strict) and uses only one of the configurations")
            seen[name] = raw
        if isinstance(opts, dict):
            ignored = [o for o in opts if o in table.get(canon, ())]
            if ignored:
                add("WARN", where, f"option(s) {', '.join(ignored)} are accepted but ignored by Zensical (no effect, no validation)")
            if canon == "meta-descriptions":
                for o in opts:
                    if o not in META_DESC_OPTIONS:
                        add("ERROR", f"{where}.{o}", "unknown option (build error); valid: " + ", ".join(sorted(META_DESC_OPTIONS)))
        if canon == "llmstxt" and not site_url:
            add("ERROR", where, "needs site_url (docs)")
        if canon == "social" and not site_url:
            add("INFO", where, "set site_url so the social cards and Open Graph tags link to absolute URLs (docs)")
        o = opts if isinstance(opts, dict) else {}
        if o.get("enabled") is False:
            continue
        if canon == "optimize":
            if o.get("optimize_png") is not False and shutil.which("pngquant") is None:
                add("WARN", where, "pngquant is not on PATH here: the build fails ('PNG optimization requires pngquant'), even "
                                   "with no PNG of your own (the theme favicon is one). Install it or set optimize_png = false")
            else:
                add("INFO", where, "PNG optimisation needs pngquant on PATH wherever you build (CI image too)")
        if canon == "llmstxt" and (version_tuple(version) or (9, 9, 9)) >= (0, 1, 2):
            script = o.get("preprocess")
            if isinstance(script, str) and script and not (root / script).is_file():
                add("ERROR", f"{where}.preprocess", f"script not found: {script} (build error; relative to the config file)")
        if canon == "mkdocs-jupyter":
            add("WARN" if live_table is not None and missing_modules("nbconvert", "jupytext") else "INFO", where,
                'the build needs nbconvert and jupytext: pip install "nbconvert>=7.2.9,<8" "jupytext>=1.13.8,<2" '
                "(ipykernel only to execute notebooks)")
        if canon == "mkdocstrings" and live_table is not None and missing_modules("mkdocstrings"):
            add("WARN", where, "mkdocstrings is not installed here, and the build fails without it: pip install it with its handler")
        if canon in GIT_FALLBACK:
            repo, fallback = git_dir(root), GIT_FALLBACK[canon]
            if repo is None and o.get(fallback) is not True:
                add("WARN", where, f"no git repository at or above the config folder: the build fails ('not a git repository') "
                                   f"unless {fallback} = true")
            elif repo is not None and (repo / "shallow").is_file():
                add("WARN", where, "this checkout is shallow: dates and authors will be wrong (a warning, an error with "
                                   "--strict). Run `git fetch --unshallow`")
            elif repo is not None:
                add("INFO", where, "needs the full history: on CI check out with fetch-depth: 0 (GitHub Actions)")

    # ---- theme
    feats = theme.get("features", [])
    if isinstance(feats, list):
        fs = {f for f in feats if isinstance(f, str)}
        for a, b in (("navigation.expand", "navigation.prune"), ("navigation.indexes", "toc.integrate")):
            if a in fs and b in fs:
                add("WARN", "theme.features", f"{a} and {b} are documented as incompatible")
        if any(f.startswith("navigation.instant") for f in fs) and not site_url:
            add("WARN", "theme.features", "navigation.instant* needs site_url: without it nothing happens and there is no warning")
        undocumented = sorted(fs - DOCUMENTED_FEATURES)
        if undocumented:
            add("INFO", "theme.features", "not documented for Zensical (may do nothing): " + ", ".join(undocumented))
        repo = cfg.get("repo_url") if isinstance(cfg.get("repo_url"), str) else ""
        try:
            host = urlsplit(repo).netloc.lower() if repo else ""
        except ValueError:
            host = ""
        if {"content.action.edit", "content.action.view"} & fs and repo and not cfg.get("edit_uri"):
            default = EDIT_URI_DEFAULT.get(host)
            add("INFO", "edit_uri", (f"not set: the default is '{default}' (note: branch 'master'); set edit_uri = \"edit/main/docs/\" "
                                     f"if your branch is main") if default else
                f"not set and no default exists for host '{host}': the edit/view buttons have no target")
    elif feats:
        add("ERROR", "theme.features", "must be an array of strings")
    if theme.get("variant") not in (None, "modern", "classic"):
        add("WARN", "theme.variant", f"{theme.get('variant')!r}: valid values are 'modern' (default) and 'classic'")
    tname = theme.get("name")
    if tname not in (None, "material", "zensical"):
        themes = installed_themes() if live_table is not None else None
        if tname in ("mkdocs", "readthedocs"):
            add("WARN", "theme.name", f"{tname!r} is a built-in MkDocs theme, which Zensical cannot render: the build fails with "
                                      f"'Theme is not installed', or crashes with a Jinja 'unknown statement' error when mkdocs is "
                                      f"installed. Remove the key; variant = \"classic\" gives the Material look")
        elif themes is not None and tname not in themes:
            add("ERROR", "theme.name", f"Theme {tname!r} is not installed (build error). Installed: {', '.join(sorted(themes)) or 'none'}")
        else:
            add("INFO", "theme.name", f"{tname!r}: only meaningful for an installed theme package that extends Material "
                                      f"(references/customization.md); its templates may need adjusting for Zensical's engine")
    pal = theme.get("palette")
    pal_list = pal if isinstance(pal, list) else ([pal] if isinstance(pal, dict) else [])
    for i, p in enumerate(pal_list):
        if isinstance(p, dict):
            if isinstance(p.get("primary"), str) and p["primary"] not in PRIMARY:
                add("WARN", f"theme.palette[{i}].primary", f"{p['primary']!r} is not a built-in colour: the build passes and the colour attribute styles nothing (use 'custom' plus CSS variables)")
            if isinstance(p.get("accent"), str) and p["accent"] not in ACCENT:
                add("WARN", f"theme.palette[{i}].accent", f"{p['accent']!r} is not a built-in accent colour: the build passes and nothing is styled")

    # ---- Markdown extensions
    exts = extension_table(mdx_raw)
    if "markdown_extensions" in cfg:
        defaults = live_exts or SNAPSHOT_DEFAULT_EXTENSIONS
        missing = [d for d in defaults if d not in exts and d not in ("toc", "pymdownx.superfences")]
        if missing:
            add("INFO", "markdown_extensions", "this table REPLACES Zensical's default extension set (omit it to keep the defaults). "
                                               "Not enabled here: " + ", ".join(missing) + ". Pages that use them render as plain text; "
                                               "copy the full list from assets/zensical.full.toml if that is not intended")
    tabbed = exts.get("pymdownx.tabbed")
    if tabbed is not None and tabbed.get("alternate_style") is not True:
        add("WARN", "markdown_extensions.pymdownx.tabbed", "Zensical supports only the alternate style: set alternate_style = true (docs)")
    hl = exts.get("pymdownx.highlight", {})
    if hl.get("linenums_style") == "inline":
        add("WARN", "markdown_extensions.pymdownx.highlight", "linenums_style = 'inline' is not supported: use 'table' or 'pymdownx-inline' (docs)")
    ml = exts.get("pymdownx.magiclink", {})
    if ml.get("user") == "squidfunk" or ml.get("repo") == "mkdocs-material":
        add("WARN", "markdown_extensions.pymdownx.magiclink", "user/repo still point at squidfunk/mkdocs-material (copied from the Material docs?)")
    if "pymdownx.snippets" in exts:
        add("INFO", "markdown_extensions.pymdownx.snippets", "snippet paths resolve from the working directory: run zensical from the project root")

    # ---- icons: a missing icon FAILS the build
    if not args.no_icons:
        ib = icon_base()
        if ib is None:
            add("INFO", "icons", "zensical_ui not installed: icon names not verified (pip install zensical, or scripts/find_icon.py --dir)")
        else:
            cust = (root / custom / ".icons") if isinstance(custom, str) else None

            def exists(p: str) -> bool:
                p = p.strip("/")
                return (ib / f"{p}.svg").is_file() or bool(cust and (cust / f"{p}.svg").is_file())

            def icon_values(node, where):
                if isinstance(node, str):
                    yield where, node
                elif isinstance(node, dict):
                    for k, v in node.items():
                        yield from icon_values(v, f"{where}.{k}")

            todo = list(icon_values(theme.get("icon", {}), "theme.icon"))
            for i, p in enumerate(pal_list):
                tg = p.get("toggle") if isinstance(p, dict) else None
                if isinstance(tg, dict) and isinstance(tg.get("icon"), str):
                    todo.append((f"theme.palette[{i}].toggle.icon", tg["icon"]))
            extra = cfg.get("extra") if isinstance(cfg.get("extra"), dict) else {}
            for i, s in enumerate(extra.get("social", []) if isinstance(extra.get("social"), list) else []):
                if isinstance(s, dict) and isinstance(s.get("icon"), str):
                    todo.append((f"extra.social[{i}].icon", s["icon"]))
            for where, p in todo:
                if "/" in p and not exists(p):
                    add("ERROR", where, f"icon {p!r} does not exist: the build fails. Try: python3 find_icon.py --check {p}")
            if docs:
                for md in sorted(docs.rglob("*.md")):
                    relp = md.relative_to(docs)
                    rel = relp.as_posix()
                    if any(part.startswith(".") for part in relp.parts) or excluded(rel, exclude):
                        continue
                    ic = front_matter_icon(md)
                    if ic and "/" in ic and not exists(ic):
                        listed = nav is None or rel in in_nav
                        add("ERROR" if listed else "WARN", f"{rel} (front matter)",
                            f"icon {ic!r} does not exist" + (": a page in the navigation with a missing icon FAILS the build" if listed
                                                              else " (not in the nav: probably harmless, still fix it)"))
    return source


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("config", nargs="?", default="zensical.toml")
    ap.add_argument("--strict", action="store_true", help="exit 1 on WARN too")
    ap.add_argument("--no-icons", action="store_true", help="skip icon verification")
    args = ap.parse_args()
    cfg = Path(args.config)
    if not cfg.is_file():
        print(f"{cfg}: file not found", file=sys.stderr)
        return 2
    if cfg.suffix != ".toml":
        print(f"{cfg}: only zensical.toml is checked here. For mkdocs.yml run `zensical build --clean --strict` and read "
              "references/migration-mkdocs.md.", file=sys.stderr)
        return 2
    source = check(cfg, args)
    order = {"ERROR": 0, "WARN": 1, "INFO": 2}
    for level, where, msg in sorted(findings, key=lambda f: order[f[0]]):
        print(f"{level:<5} {where}: {msg}")
    n = {k: sum(1 for f in findings if f[0] == k) for k in order}
    print(f"-- {n['ERROR']} error(s), {n['WARN']} warning(s), {n['INFO']} note(s) in {cfg} (plugin table: {source})")
    return 1 if (n["ERROR"] or (args.strict and n["WARN"])) else 0


if __name__ == "__main__":
    sys.exit(main())
