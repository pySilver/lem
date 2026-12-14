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

Counted on 2026-12-12 in the task's worktree before the rebases, when the branch stood on
887ac9dae and its `tests/` were the base's (`git diff --stat 887ac9dae HEAD -- tests` printed
nothing): the commits on 887ac9dae changed only the plan. The rebases made 847586f88 of the commit
counted at, and it stands on 430149347 now, with other `tests/`. The count of functions is also
that of `inventory.py list` on a copy of 887ac9dae's `tests/` (`git archive 887ac9dae tests`), 826,
which `inventory.tsv` and `before.tsv` read.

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

## The branch and its base, 430149347

The branch was rebased onto 430149347 after the read, and that base holds more tests than
887ac9dae: the merges of `main` between the two. So the branch is counted against 430149347 too,
the base of the pull request (`git merge-base HEAD origin/main`), by the same commands. Both were
counted on 2026-12-14. The base was counted at 430149347 in a probe of its own (`lem probe add
--at`, removed after the count): its functions are `inventory.py list PROBE`, the script of the
task's worktree on the probe's `tests/`, and each count of a level is pytest's `--collect-only`
line of the command above, run in the probe with its own `.venv`, without `lem fence`, which
changes no count. The branch was counted again in the task's worktree at 86351daf1, after the
journey, the row and the rows of review 9 and the owner's repair at round 11 came back (the
commits after it change only this folder and the plan, so its `tests/` are the tip's), by the
same commands through `lem fence`.

**Test functions: 1,114 on the branch, 1,116 on 430149347**: the 2 that the record's read
removes (`check_record.py`: 1 for no topic and 1 for the same break). The 4 lines `removed: by
main in 9eae02268` are tests that neither side holds. The 186 kept functions of the record stay,
some with fewer rows (decision 4 of the plan).

| Level | Folders | The branch | 430149347 | 887ac9dae |
|---|---|---:|---:|---:|
| gates | `tests/gates.py` | 8 | 8 | 8 |
| unit | `tests/unit tests/ledger` | 1,819 | 1,993 | 1,549 |
| model | `tests/model` | 33 | 33 | 33 |
| histories | `tests/histories` | 16 | 16 | 16 |
| contract | `tests/contract` | 109 | 109 | 61 |
| journeys | `tests/journeys` | 89 | 89 | 83 |
| hooks | `tests/hooks` | 67 | 69 | 56 |
| browser | `tests/browser` | 16 | 16 | 16 |
| release | `tests/release` | 4 | 4 | 4 |

All nine levels: 2,161 collected cases on the branch, against 2,337 on 430149347. Without
`release`: 2,157, against 2,333. No level reported an error of collection.
