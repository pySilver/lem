# The measures of the read

Criterion 11 of `docs/plans/2026-12-12-suite-tests-read-by-the-lens.md`: the count of
`def test_*` functions under `tests/`, and the collected cases of each level, for the base and the
branch, by the same commands. No level is timed (decision 5 of the plan).

## The commands

**Test functions**, from the checkout's root (for a copy of a commit's `tests/`, `list FOLDER`
reads `FOLDER/tests`):

```bash
.venv/bin/python -I -B docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/inventory.py list | wc -l
```

**Each level's collected cases**, from the checkout's root, one level at a time, each as its own
line, with FOLDERS the level's folders as `tests/levels.py` names them (`selection` and
`folders_of`): `tests/gates.py` for gates, `tests/unit tests/ledger` for unit (`BESIDE`), and the
level's own folder for each other level, `tests/release` too:

```bash
lem fence -- 'env -u PYTEST_ADDOPTS .venv/bin/python -I -B -m pytest --collect-only -q -p no:cacheprovider FOLDERS'
```

The count is pytest's last line, `N tests collected`. `env -u PYTEST_ADDOPTS` drops the plugins
that a developer's shell may name for pytest, which `-I` cannot import; `-p no:cacheprovider`
leaves no `.pytest_cache` in the worktree. Both are those of the plan's task 5 line, and neither
changes what pytest collects.

## The base, 887ac9dae

Counted on 2026-12-12 in the task's worktree at 41dd71087, whose `tests/` is the base's (`git diff
--stat 887ac9dae HEAD -- tests` prints nothing): the commits after 887ac9dae change only the
plan. The count of functions is also that of `inventory.py list` on a copy of 887ac9dae's
`tests/` (`git archive 887ac9dae tests`), 826, which `inventory.tsv` and `before.tsv` read.

**Test functions: 826**: 700 on its parent, 635 of them still there, 191 that the suite added
(`inventory.tsv`) and 65 that it removed, by a set difference in Python of the two lists.

| Level | Folders | Collected |
|---|---|---:|
| gates | `tests/gates.py` | 8 |
| unit | `tests/unit tests/ledger` | 1,549 |
| model | `tests/model` | 33 |
| histories | `tests/histories` | 16 |
| contract | `tests/contract` | 61 |
| journeys | `tests/journeys` | 83 |
| hooks | `tests/hooks` | 56 |
| browser | `tests/browser` | 16 |
| release | `tests/release` | 4 |

All nine levels: 1,826 collected cases, the sum of the table. Without `release`, which a full run
does not run: 1,822. No level reported an error of collection.

## The branch and its base, 001a4087b

The branch was rebased onto 001a4087b after the read, and that base holds more tests than
887ac9dae: the merges of `main` between the two. So the branch is counted against 001a4087b too,
the base of the pull request, by the same commands. Both were counted on 2026-12-13: the branch in
the task's worktree at 427e4f198, after the fix of review 1's findings brought back the five cut
inputs that catch a narrower break (the commits after it change only this folder and the plan),
and the base in a probe of 001a4087b (`lem probe add`, removed after the count).

**Test functions: 954 on the branch, 978 on 001a4087b**: the 24 that the record removes
(`check_record.py`: 15 for no topic and 9 for the same break). The 168 kept functions of the
record stay, some with fewer rows (decision 4 of the plan).

| Level | Folders | The branch | 001a4087b | 887ac9dae |
|---|---|---:|---:|---:|
| gates | `tests/gates.py` | 8 | 8 | 8 |
| unit | `tests/unit tests/ledger` | 1,497 | 1,799 | 1,549 |
| model | `tests/model` | 33 | 33 | 33 |
| histories | `tests/histories` | 16 | 16 | 16 |
| contract | `tests/contract` | 64 | 69 | 61 |
| journeys | `tests/journeys` | 84 | 87 | 83 |
| hooks | `tests/hooks` | 59 | 63 | 56 |
| browser | `tests/browser` | 13 | 16 | 16 |
| release | `tests/release` | 4 | 4 | 4 |

All nine levels: 1,778 collected cases on the branch, against 2,095 on 001a4087b. Without
`release`: 1,774, against 2,091. No level reported an error of collection.
