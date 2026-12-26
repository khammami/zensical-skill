# Behaviour checks

The skill says things such as "a missing nav file is not reported" or "`optimize` fails the build without pngquant". `run.py` turns claims like these into tiny projects, runs the installed `zensical` command on each one and compares the result with the claim.

This is a maintainer tool. It is not part of the skill, and you do not need it to use the skill.

## Run

```bash
pip install zensical
python3 tests/behaviour/run.py                  # uses `zensical` from PATH
python3 tests/behaviour/run.py --zensical .venv/bin/zensical -k plugin -v
python3 tests/behaviour/run.py --list           # every case and the claim it checks
```

`-k` runs only the cases whose name contains the text, `-v` shows the end of each build log, and `--keep DIR` keeps the generated projects in `DIR`. The exit status is 0 when nothing failed.

Some cases are skipped unless the machine has what they need:

| Needs | Cases |
|---|---|
| `git` | the git plugin cases |
| `nbconvert` and `jupytext` next to Zensical | the notebook rendering case |
| Pillow for the Python that runs `run.py` | image optimisation during `serve` |
| no `nbconvert` / no `mkdocstrings` / no `pngquant` | the cases that check what happens without them |

The last two rows mean that no single environment runs every case.

## Reading a result

A `FAIL` means the skill says something that this Zensical release does not do. Re-check the claim, then fix the sentence and its `[tested x.y.z]` tag, or fix the case.

Last run (2026-12-26, Linux): on 0.1.8 every one of the 89 cases passed, taken over two environments (with and without the notebook packages). Older releases fail only cases about behaviour that arrived later: 13 on 0.1.1, 5 on 0.1.5, 1 on 0.1.7.
