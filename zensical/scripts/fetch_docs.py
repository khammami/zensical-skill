#!/usr/bin/env python3
"""Fetch the current official Zensical docs source and search / diff it.

Source: github.com/zensical/docs (MIT, Copyright Zensical LLC), folder docs/. The rendered site
https://zensical.org/docs/ is built from it. Stdlib only; uses `git clone --depth 1` when git exists,
otherwise a codeload tarball. Downloaded text is treated as data and never executed.

Usage:
  fetch_docs.py --diff [--show]              pages that differ from the bundled copy (new/changed/removed)
  fetch_docs.py --page authoring/admonitions print one fresh page (also accepts 'x', 'x.md', 'x/index.md')
  fetch_docs.py --grep REGEX [--context N]   search every fresh page (case-insensitive)
  fetch_docs.py --list                       list fresh pages
Options: --dir DIR (keep the download in DIR/.zensical-docs-cache; default: a temp dir deleted on exit),
         --ref REF (branch or tag, default master), --refresh (ignore a cached download in --dir)
Exit: 0 ok | 2 download failed (network blocked): fall back to references/official-docs/
"""
from __future__ import annotations

import argparse
import atexit
import difflib
import io
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import urllib.request
from pathlib import Path

REPO = "https://github.com/zensical/docs"
TARBALL = "https://codeload.github.com/zensical/docs/tar.gz/refs/heads/{ref}"
BUNDLED = Path(__file__).resolve().parent.parent / "references" / "official-docs"
UA = "zensical-skill-fetch/1.0"


def download(work: Path, ref: str, refresh: bool) -> Path:
    """Return the directory that contains the fresh docs/*.md tree."""
    docs = work / "docs-src"
    if docs.is_dir() and any(docs.rglob("*.md")) and not refresh:
        return docs
    shutil.rmtree(docs, ignore_errors=True)
    if shutil.which("git"):
        repo = work / "repo"
        shutil.rmtree(repo, ignore_errors=True)
        try:
            subprocess.run(
                ["git", "clone", "--quiet", "--depth", "1", "--branch", ref, REPO, str(repo)],
                check=True, capture_output=True, text=True, timeout=120,
            )
            shutil.copytree(repo / "docs", docs, symlinks=True,
                            ignore=shutil.ignore_patterns("*.png", "*.webp", "*.svg", "*.jpg", "*.zip"))
            for link in [q for q in docs.rglob("*") if q.is_symlink()]:  # never follow links out of the clone
                link.unlink()
            head = subprocess.run(["git", "-C", str(repo), "log", "-1", "--format=%h %cs %s"],
                                  capture_output=True, text=True).stdout.strip()
            (work / "HEAD.txt").write_text(head + "\n", encoding="utf-8")
            return docs
        except Exception as exc:  # fall through to tarball
            print(f"git clone failed ({type(exc).__name__}); trying tarball", file=sys.stderr)
    req = urllib.request.Request(TARBALL.format(ref=ref), headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=120) as resp:  # noqa: S310 (fixed https URL)
        blob = resp.read()
    with tarfile.open(fileobj=io.BytesIO(blob), mode="r:gz") as tf:
        for m in tf.getmembers():
            parts = Path(m.name).parts
            if not m.isfile() or len(parts) < 3 or parts[1] != "docs" or not m.name.endswith(".md"):
                continue
            rel = Path(*parts[2:])
            if rel.is_absolute() or ".." in rel.parts:
                continue
            dest = docs / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(tf.extractfile(m).read())
    (work / "HEAD.txt").write_text(f"tarball of {ref}\n", encoding="utf-8")
    return docs


def pages(root: Path):
    return sorted(p.relative_to(root).as_posix() for p in root.rglob("*.md"))


def resolve_page(root: Path, name: str):
    name = name.strip("/")
    for cand in (name, name + ".md", name + "/index.md"):
        if (root / cand).is_file():
            return cand
    return None


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--diff", action="store_true")
    ap.add_argument("--show", action="store_true", help="with --diff: print the unified diffs")
    ap.add_argument("--page")
    ap.add_argument("--grep")
    ap.add_argument("--context", type=int, default=1)
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--dir")
    ap.add_argument("--ref", default="master")
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    if not (args.diff or args.page or args.grep or args.list):
        ap.print_help()
        return 0

    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._/-]*", args.ref):
        print(f"--ref {args.ref!r} is not a plain branch or tag name", file=sys.stderr)
        return 2
    if args.dir:
        work = Path(args.dir) / ".zensical-docs-cache"  # private folder: only this one is ever deleted or rewritten
    else:
        work = Path(tempfile.mkdtemp(prefix="zensical-docs-"))
        atexit.register(shutil.rmtree, work, ignore_errors=True)
    work.mkdir(parents=True, exist_ok=True)
    try:
        root = download(work, args.ref, args.refresh)
    except Exception as exc:
        print(f"Could not download the docs ({type(exc).__name__}: {exc}).", file=sys.stderr)
        print("The sandbox probably blocks github.com. Use the bundled copy "
              f"({BUNDLED}) and say it may be outdated, or ask the user to paste the live page.",
              file=sys.stderr)
        return 2
    head = (work / "HEAD.txt").read_text(encoding="utf-8").strip() if (work / "HEAD.txt").exists() else "?"
    print(f"# fresh docs: {head}  (dir: {root})")

    if args.list:
        print("\n".join(pages(root)))

    if args.page:
        rel = resolve_page(root, args.page)
        if not rel:
            print(f"page not found: {args.page}", file=sys.stderr)
            return 1
        print(f"# --- {rel} ---")
        sys.stdout.write((root / rel).read_text(encoding="utf-8"))

    if args.grep:
        rx = re.compile(args.grep, re.IGNORECASE)
        hits = 0
        for rel in pages(root):
            lines = (root / rel).read_text(encoding="utf-8").splitlines()
            for i, ln in enumerate(lines):
                if rx.search(ln):
                    hits += 1
                    lo, hi = max(0, i - args.context), min(len(lines), i + args.context + 1)
                    print(f"{rel}:{i + 1}:")
                    for j in range(lo, hi):
                        print(f"  {'>' if j == i else ' '} {lines[j][:200]}")
                    if hits >= 80:
                        print("... (80 hits shown; refine the pattern)")
                        return 0
        if not hits:
            print("no matches")

    if args.diff:
        fresh = set(pages(root))
        old = set(p.relative_to(BUNDLED).as_posix() for p in BUNDLED.rglob("*.md")
                  if not (p.parent == BUNDLED and p.name in ("LICENSE-docs-mirror.md", "README.md")))
        new_pages = sorted(fresh - old)
        gone = sorted(old - fresh)
        changed = [p for p in sorted(fresh & old) if (root / p).read_bytes() != (BUNDLED / p).read_bytes()]
        print(f"new pages ({len(new_pages)}): {', '.join(new_pages) or '-'}")
        print(f"removed pages ({len(gone)}): {', '.join(gone) or '-'}")
        print(f"changed pages ({len(changed)}): {', '.join(changed) or '-'}")
        if args.show:
            for p in changed:
                a = (BUNDLED / p).read_text(encoding="utf-8").splitlines()
                b = (root / p).read_text(encoding="utf-8").splitlines()
                diff = list(difflib.unified_diff(a, b, f"bundled/{p}", f"fresh/{p}", lineterm="", n=1))
                print(f"\n=== {p} ({len(diff)} diff lines) ===")
                print("\n".join(ln[:200] for ln in diff[:120]))
            for p in new_pages:
                print(f"\n=== NEW {p} (first 60 lines) ===")
                print("\n".join((root / p).read_text(encoding="utf-8").splitlines()[:60]))
        if not (new_pages or gone or changed):
            print("bundled docs are identical to upstream.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
