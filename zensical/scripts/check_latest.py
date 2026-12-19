#!/usr/bin/env python3
"""Compare this skill's bundled Zensical snapshot with what is current upstream.

Checks (stdlib only, short timeouts, never crashes on network errors):
  1. latest Zensical release on PyPI (+ every release newer than the snapshot, with dates)
  2. release notes of newer versions (GitHub API, best effort)
  3. whether the official docs repo (github.com/zensical/docs) moved past the bundled commit

Usage:   python3 check_latest.py [--json] [--no-notes]
Exit:    0 current | 10 newer release or newer docs exist | 20 no source reachable | 21 only partly checked
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.request

# ---- snapshot bundled in this skill (update together with references/official-docs) ----
SNAPSHOT = {
    "zensical_version": "0.1.1",
    "zensical_released": "2026-11-10",
    "docs_commit": "06654e982806236452be00b189c2dd933c4f079b",
    "docs_commit_date": "2026-11-13",
}
PYPI_JSON = "https://pypi.org/pypi/zensical/json"
DOCS_REPO = "https://github.com/zensical/docs"
DOCS_API = "https://api.github.com/repos/zensical/docs/commits/master"
RELEASE_PAGE = "https://github.com/zensical/zensical/releases/tag/v{v}"
RELEASE_API = "https://api.github.com/repos/zensical/zensical/releases/tags/v{v}"
UA = "zensical-skill-check/1.0"


def http_get(url: str, timeout: int = 20) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310 (fixed https URLs)
        return resp.read().decode("utf-8", "replace")


def vtuple(v: str):
    m = re.fullmatch(r"(\d+)\.(\d+)\.(\d+)", v)
    return tuple(int(x) for x in m.groups()) if m else None


def installed_version():
    try:
        from importlib import metadata

        return metadata.version("zensical")
    except Exception:
        return None


def check_pypi():
    """Return dict with latest, requires_python, newer=[(version, date)] or {'error': ...}."""
    try:
        data = json.loads(http_get(PYPI_JSON))
    except Exception as exc:  # network, TLS, JSON ...
        return {"error": f"{type(exc).__name__}: {exc}"}
    snap = vtuple(SNAPSHOT["zensical_version"])
    newer = []
    for ver, files in data.get("releases", {}).items():
        t = vtuple(ver)
        if not t or not files or all(f.get("yanked") for f in files):
            continue
        if t > snap:
            date = min(f["upload_time_iso_8601"] for f in files)[:10]
            newer.append((ver, date))
    newer.sort(key=lambda x: vtuple(x[0]))
    info = data.get("info", {})
    latest_date = None
    for ver, files in data.get("releases", {}).items():
        if ver == info.get("version") and files:
            latest_date = min(f["upload_time_iso_8601"] for f in files)[:10]
    return {
        "latest": info.get("version"),
        "latest_date": latest_date,
        "requires_python": info.get("requires_python"),
        "newer": newer,
    }


def release_notes(version: str, max_lines: int = 40):
    try:
        body = json.loads(http_get(RELEASE_API.format(v=version))).get("body") or ""
    except Exception:
        return None
    lines = [ln.rstrip() for ln in body.splitlines() if ln.strip()]
    return lines[:max_lines]


def docs_head():
    """Return (sha, date_or_None, subject_or_None) of the docs repo master, or None."""
    if shutil.which("git"):
        try:
            out = subprocess.run(
                ["git", "ls-remote", DOCS_REPO, "refs/heads/master"],
                capture_output=True, text=True, timeout=25, check=True,
            ).stdout.split()
            if out:
                return out[0], None, None
        except Exception:
            pass
    try:
        j = json.loads(http_get(DOCS_API))
        c = j.get("commit", {})
        return j.get("sha"), c.get("committer", {}).get("date", "")[:10], (c.get("message") or "").splitlines()[0]
    except Exception:
        return None


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    ap.add_argument("--no-notes", action="store_true", help="do not fetch release notes")
    args = ap.parse_args()

    result = {"snapshot": SNAPSHOT, "installed": installed_version()}
    pypi = check_pypi()
    result["pypi"] = pypi
    head = docs_head()
    result["docs_head"] = {"sha": head[0], "date": head[1], "subject": head[2]} if head else None

    newer_release = bool(pypi.get("newer"))
    docs_moved = bool(head and not head[0].startswith(SNAPSHOT["docs_commit"][:7]))
    reached_pypi = "error" not in pypi
    reached_docs = head is not None
    reached_any = reached_pypi or reached_docs
    if newer_release and not args.no_notes:
        result["notes"] = {v: release_notes(v) for v, _ in pypi["newer"][-3:]}

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        s = SNAPSHOT
        print(f"Bundled snapshot : Zensical {s['zensical_version']} ({s['zensical_released']}), "
              f"docs commit {s['docs_commit'][:7]} ({s['docs_commit_date']})")
        print(f"Installed here   : {result['installed'] or 'not installed (pip install zensical)'}")
        if "error" in pypi:
            print(f"PyPI             : NOT REACHABLE ({pypi['error']})")
        else:
            tail = "same as snapshot" if not newer_release else "NEWER than snapshot"
            print(f"PyPI latest      : {pypi['latest']} ({pypi['latest_date']}), "
                  f"Python {pypi['requires_python']} -> {tail}")
            for v, d in pypi["newer"]:
                print(f"  newer release  : {v} ({d})  {RELEASE_PAGE.format(v=v)}")
        if head is None:
            print("Docs repo        : NOT REACHABLE (github.com/zensical/docs)")
        else:
            extra = f" {head[1]} {head[2]}" if head[1] else ""
            state = "moved on" if docs_moved else "same as bundled docs"
            print(f"Docs repo HEAD   : {head[0][:7]}{extra} -> {state}")
        for v, lines in (result.get("notes") or {}).items():
            print(f"\nRelease notes v{v} (first lines):" if lines else
                  f"\nRelease notes v{v}: not fetched (API unreachable or rate limited), open {RELEASE_PAGE.format(v=v)}")
            for ln in lines or []:
                print("  " + ln[:200])
        print()
        if not reached_any:
            print("VERDICT: could not reach PyPI or GitHub. Answer from the bundled snapshot, say it may be")
            print("         outdated, and ask the user to paste the relevant live page or release notes.")
        elif newer_release or docs_moved:
            print("VERDICT: upstream is ahead of the bundled snapshot.")
            if newer_release:
                print("  -> read the release notes of every newer version (URLs above) before answering.")
            if docs_moved:
                print("  -> run: python3 scripts/fetch_docs.py --diff --show   (changed doc pages)")
            print("  -> tell the user which source each statement comes from (live vs bundled).")
        elif reached_pypi and reached_docs:
            print("VERDICT: bundled snapshot is current for this check; bundled docs can be trusted.")
        elif reached_pypi:
            print("VERDICT: no newer release on PyPI, but the docs repo could NOT be checked, so doc pages may be")
            print("         newer than the bundled copy (they change almost daily). Prefer a live page when you can")
            print("         fetch one, and say which source you used.")
        else:
            print("VERDICT: the bundled docs match upstream, but PyPI could NOT be checked, so a newer release")
            print("         may exist. Say so, or ask the user for `pip index versions zensical` output.")

    if not reached_any:
        return 20
    if newer_release or docs_moved:
        return 10
    return 0 if (reached_pypi and reached_docs) else 21


if __name__ == "__main__":
    sys.exit(main())
