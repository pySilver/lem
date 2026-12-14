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

## The branch and its base, 604181197

The branch was rebased onto 604181197 after the read, and that base holds more tests than
887ac9dae: the merges of `main` between the two. So the branch is counted against 604181197 too,
the base of the pull request, by the same commands. Both were counted on 2026-12-14, each in a
probe (`lem probe add`, removed after the count): the branch at 49ef184aa, after the rows
`c023-the-text-before-the-recorded-change` of
`tests/unit/landing/green/test_checks.py::test_a_plan_whose_criteria_are_not_the_approved_ones_is_refused`
and `c013-must-fix-beside-a-stale-review` of
`tests/unit/landing/green/test_review.py::test_a_proposal_is_green_exactly_when_it_has_no_reason_key`
came back (c315bf48c) and the Inbox look of `tests/unit/board/duties/test_server_contract.py`
went again (49ef184aa; the commits after it change only this folder and the plan), and the base
at 604181197. Then the rows `c007-carry-on-another-base` and `c007-carry-on-another-tip` of
`tests/unit/landing/green/test_review.py::test_a_review_covers_a_new_tip_only_by_a_carry_git_showed`
came back (107e23467, review 3, must-fix 1). That commit changes only `tests/unit`, so the unit
level and the functions were counted again at 107e23467, in the worktree, by the same commands:
1,011 functions and 1,580 unit cases. The other levels are the counts of 49ef184aa.

**Test functions: 1,011 on the branch, 1,032 on 604181197**: the 21 that the record's read removes
(`check_record.py`: 15 for no topic and 6 for the same break). The 4 lines `removed: by main in
9eae02268` are tests that neither side holds. The 167 kept functions of the record stay, some
with fewer rows (decision 4 of the plan).

| Level | Folders | The branch | 604181197 | 887ac9dae |
|---|---|---:|---:|---:|
| gates | `tests/gates.py` | 8 | 8 | 8 |
| unit | `tests/unit tests/ledger` | 1,580 | 1,876 | 1,549 |
| model | `tests/model` | 33 | 33 | 33 |
| histories | `tests/histories` | 16 | 16 | 16 |
| contract | `tests/contract` | 84 | 89 | 61 |
| journeys | `tests/journeys` | 84 | 87 | 83 |
| hooks | `tests/hooks` | 66 | 69 | 56 |
| browser | `tests/browser` | 13 | 16 | 16 |
| release | `tests/release` | 4 | 4 | 4 |

All nine levels: 1,888 collected cases on the branch, against 2,198 on 604181197. Without
`release`: 1,884, against 2,194. No level reported an error of collection.
