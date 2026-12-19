#!/usr/bin/env python3
"""Find or verify icons bundled with Zensical (material, fontawesome, lucide, octicons, simple).

A wrong icon path in zensical.toml / front matter FAILS the build ("template not found ...
.icons/material/....svg"), so verify before you use one. Uses the icon files shipped in the
installed `zensical_ui` package (pip install zensical). Stdlib only.

Usage:
  find_icon.py rocket                      icons whose name contains 'rocket' (all words must match)
  find_icon.py arrow right --set octicons  restrict to one set
  find_icon.py --check lucide/rocket material/numeric-11-circle-outline   exit 1 if any is missing
Options: --limit N (default 25) --dir ICON_DIR (override, also env ZENSICAL_ICONS_DIR)

Output gives both spellings:  config/front matter  `lucide/rocket`   Markdown  `:lucide-rocket:`
"""
from __future__ import annotations

import argparse
import difflib
import importlib.util
import os
import sys
from pathlib import Path


def icon_dirs(override: str | None):
    cands = []
    if override:
        cands.append(Path(override))
    if os.environ.get("ZENSICAL_ICONS_DIR"):
        cands.append(Path(os.environ["ZENSICAL_ICONS_DIR"]))
    for mod, rel in (("zensical_ui", "templates/.icons"), ("zensical", "templates/.icons")):
        spec = importlib.util.find_spec(mod)
        if spec and spec.submodule_search_locations:
            for loc in spec.submodule_search_locations:
                cands.append(Path(loc) / rel)
    return [c for c in cands if c.is_dir()]


def all_icons(base: Path, only_set: str | None):
    for svg in base.rglob("*.svg"):
        rel = svg.relative_to(base).with_suffix("")
        parts = rel.parts
        if only_set and parts[0] != only_set:
            continue
        yield "/".join(parts)


def shortcode(path: str) -> str:
    return ":" + path.replace("/", "-") + ":"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("words", nargs="*", help="search words (all must appear in the icon name)")
    ap.add_argument("--check", nargs="+", metavar="PATH", help="verify icon paths like lucide/rocket")
    ap.add_argument("--set", dest="only_set", choices=["material", "fontawesome", "lucide", "octicons", "simple"])
    ap.add_argument("--limit", type=int, default=25)
    ap.add_argument("--dir")
    args = ap.parse_args()

    if args.dir and not Path(args.dir).is_dir():
        print(f"--dir {args.dir!r} is not a directory", file=sys.stderr)
        return 2
    dirs = icon_dirs(args.dir)
    if not dirs:
        print("No icon directory found. Install Zensical (`pip install zensical`, which brings `zensical_ui`),", file=sys.stderr)
        print("or pass --dir /path/to/.icons. Without it, search the icon browser in the Zensical docs", file=sys.stderr)
        print("(authoring/icons-emojis) or use icons you already know exist.", file=sys.stderr)
        return 2
    base = dirs[0]

    if args.check:
        bad = 0
        for p in args.check:
            p = p.strip().strip("/")
            ok = (base / (p + ".svg")).is_file()
            print(f"{'OK     ' if ok else 'MISSING'} {p}")
            if not ok:
                bad += 1
                names = list(all_icons(base, p.split("/")[0] if "/" in p else None))
                hint = difflib.get_close_matches(p, names, n=5, cutoff=0.7)
                if hint:
                    print("        similar: " + ", ".join(hint))
        return 1 if bad else 0

    if not args.words:
        ap.print_help()
        return 0
    words = [w.lower() for w in args.words]
    hits = sorted((i for i in all_icons(base, args.only_set) if all(w in i.lower() for w in words)),
                  key=lambda i: (len(i), i))
    for i in hits[: args.limit]:
        print(f"{i:<48} {shortcode(i)}")
    extra = len(hits) - args.limit
    print(f"# {len(hits)} match(es){f', {extra} more not shown (--limit)' if extra > 0 else ''}; icons dir: {base}")
    return 0 if hits else 1


if __name__ == "__main__":
    sys.exit(main())
