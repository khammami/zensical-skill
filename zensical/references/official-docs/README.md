# Bundled copy of the official Zensical docs

- **Source:** https://github.com/zensical/docs, folder `docs/` on branch `master`. These are the
  Markdown pages behind https://zensical.org/docs/.
- **Snapshot:** commit `06654e982806236452be00b189c2dd933c4f079b` (2026-11-13), written for
  Zensical 0.1.1 (2026-11-10).
- **Licence:** MIT, Copyright Zensical LLC (`LICENSE-docs-mirror.md`).
- **Content:** the 57 Markdown pages, copied unmodified. Images, icons and CSS are not included, so
  image links and a few `![alt]` references point at files that are absent here. That is expected.
- **Page URL:** drop `.md` (and a trailing `index`), prefix `https://zensical.org/docs/`.
  `setup/navigation.md` is https://zensical.org/docs/setup/navigation/.

## How to use it

1. Search first, read second: `grep -rn -i "term" .` from this folder, then read only the matching
   section (Read with `offset`/`limit`, or `sed -n 'A,Bp'`). The pages are long.
2. `../docs-map.md` lists every page with its URL and a one-line description.
3. Code samples usually show `zensical.toml` and `mkdocs.yml` side by side. Use the TOML tab for a
   `zensical.toml` project. In these files `=== "tab"` and `!!! note` are the docs' own Markdown
   syntax, not something to copy into a user's config.
4. Pages tagged `status: new` or `_Since [0.x.y]_` describe features that need that Zensical version
   or newer: check the user's version first (`zensical --version`).

## Freshness

The docs change almost daily. When it matters (a feature question, a version question, something
that "should" work):

```bash
python3 scripts/check_latest.py             # newer release or newer docs commit?
python3 scripts/fetch_docs.py --diff --show # pages that differ from this copy
python3 scripts/fetch_docs.py --grep "term" # search the live docs source
python3 scripts/fetch_docs.py --page setup/navigation
```

If a fresh page and this copy disagree, the fresh page wins. Say which one an answer is based on.
