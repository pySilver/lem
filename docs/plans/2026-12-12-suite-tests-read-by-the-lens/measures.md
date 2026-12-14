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

Counted on 2026-12-12 in the task's worktree at 3f30d7100 before the rebases, whose `tests/` were
the base's (`git diff --stat 887ac9dae HEAD -- tests` printed nothing): the commits after 887ac9dae
changed only the plan. The count of functions is also that of `inventory.py list` on a copy of 887ac9dae's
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

## The branch and its base, bb28670bf

The branch was rebased onto bb28670bf after the read, and that base holds more tests than
887ac9dae: the merges of `main` between the two. So the branch is counted against bb28670bf too,
the base of the pull request (`git merge-base HEAD origin/main`), by the same commands. Both were
counted on 2026-12-14, the branch in the task's worktree at 0045e2368, after the case and the rows
of review 7 came back (the commits after it change only this folder and the plan, so its `tests/`
are the tip's), and the base in a probe at bb28670bf (`lem probe add`, removed after the count).
The functions of the base are `inventory.py list` on its probe's folder.

**Test functions: 1,087 on the branch, 1,100 on bb28670bf**: the 13 that the record's read
removes (`check_record.py`: 11 for no topic and 2 for the same break). The 4 lines `removed: by
main in 9eae02268` are tests that neither side holds. The 175 kept functions of the record stay,
some with fewer rows (decision 4 of the plan).

| Level | Folders | The branch | bb28670bf | 887ac9dae |
|---|---|---:|---:|---:|
| gates | `tests/gates.py` | 8 | 8 | 8 |
| unit | `tests/unit tests/ledger` | 1,765 | 1,986 | 1,549 |
| model | `tests/model` | 33 | 33 | 33 |
| histories | `tests/histories` | 16 | 16 | 16 |
| contract | `tests/contract` | 92 | 93 | 61 |
| journeys | `tests/journeys` | 88 | 89 | 83 |
| hooks | `tests/hooks` | 66 | 69 | 56 |
| browser | `tests/browser` | 14 | 16 | 16 |
| release | `tests/release` | 4 | 4 | 4 |

All nine levels: 2,086 collected cases on the branch, against 2,314 on bb28670bf. Without
`release`: 2,082, against 2,310. No level reported an error of collection.
