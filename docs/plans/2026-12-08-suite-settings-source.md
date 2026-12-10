# The source of the settings has its tests

careful: yes, because the task writes the tests that hold topic 10 ("Lem reads a project's settings wrong") and a new test that cannot fail lowers the bar of topic 1 ("A pull request says green when it should not").

## Acceptance criteria

Size: full, because it writes the tests of thirteen areas and the browser set of the merged list (`.claude/reviews/2026-12-08/minimal-suite/merged-list.md` of the main checkout), in fourteen parts.

1. Each kept row of area 7 (C111 to C125 without C120, and X027) has one test that fails when its rule breaks, or a kept test that holds it, named in the part's report: a branch that adds a topic to `flow.topics` in its `.lem/settings.toml` does not change the topics its landing reads, and that test goes red when the landing reads the branch's file.
   - test: `.venv/bin/python -I -B tests --level contract tests/contract/test_settings_source.py::test_a_read_of_the_bases_file_that_git_cannot_answer_is_refused` in `tests/contract/test_settings_source.py`
   - test: `.venv/bin/python -I -B tests --level contract tests/contract/test_settings_source.py::test_show_tells_a_name_that_is_not_there_from_an_object_git_cannot_read` in `tests/contract/test_settings_source.py`

## How it works

Area 7 of the merged list has fifteen rows. The suite that is left after the deletion of
2026-12-08 (commit `57b1fc8cc`) still holds five of them. The other ten get a new test or a new
row of a table test.

| Row | The rule | Held by |
| --- | --- | --- |
| C111 | the nearest file wins, each value names its file, no file gives Lem's default | kept: `tests/unit/settings/test_load.py::test_each_seat_from_each_of_the_four_places`, `::test_each_seat_comes_from_the_nearest_file_that_names_it`, `::test_with_no_file_every_value_is_lems_default`, `::test_the_machines_values_hold_with_their_source` |
| C112 | `land = "owner"` in the local, home or team file wins over the team's "agent" | new, task 1 |
| C113 | a file sets only what its place allows, and his own file refuses `land = "agent"`, a base and a protected list | kept for the tables: `::test_a_table_or_key_out_of_place_is_refused_with_the_place_or_the_nearest`; new rows for his own `[branch]`, task 1 |
| C114 | an unknown table or key is refused with the nearest | kept: the same guard as C113 |
| C115 | no `branch.base`, bad TOML, bytes that are not UTF-8, a wrong type: each refused | kept: `::test_team_of_reads_the_teams_file_and_base_of_names_the_base`, `::test_a_file_that_is_not_utf8_is_refused_by_name` (the local file), `::test_a_wrong_value_is_refused_with_what_its_key_takes`, the TOML row of the guard; new for the team's file that is not UTF-8, task 1 |
| C116 | `lem init` takes `--base`, then `origin/HEAD`, else refuses and writes nothing | kept for the refusal: `tests/unit/settings/test_init.py::test_init_refuses_a_checkout_whose_base_it_cannot_tell`; new for the order and "writes nothing", task 1 |
| C117 | a branch cannot set its own topics, checks, `land` or base | new, task 1 (unit, with the git port faked) |
| C118 | his edit in the main checkout counts while it is on the base | kept: `::test_the_main_checkout_on_another_branch_reads_the_bases_commit` (its second half) |
| C119 | a failed or missing read of the base's file is refused, with no fallback | kept for "missing": `::test_a_base_named_with_no_file_of_its_own_is_refused`; new for "failed", task 2 (real git) |
| C121 | the hook's reader of the team file and the app's give the same bytes in real git | new, task 2 |
| C122 | the hook's machine tables and its read of `collect` agree with the app's | new, task 1 |
| C123 | a set of `flow.topics`, `checks.commands` or `built.*` is refused with every flag | new rows of `tests/unit/settings/test_set.py::test_a_table_its_file_may_not_hold_is_refused_with_the_file_that_may`, task 1 |
| C124 | the rulings path comes from the main checkout's settings; an absolute or escaped path is refused | new, task 1 |
| C125 | from a task's worktree whose branch commits other checks, `land` and topics, the landing reads the main checkout's | new, task 2: the criterion's example |
| X027 | settings files in the form of `BEFORE` load with no refusal | new, task 2 (real git, the tag of `BEFORE`) |

The criterion's example is C125, told as one run:

1. The main checkout of a throwaway repository is on `main`, and its `.lem/settings.toml` has the topic "money stays whole".
2. The task's worktree is on the branch `feature/lift`, which commits a second topic "nothing else matters", other `checks.commands` and `land = "agent"` over the main checkout's `land = "owner"`.
3. The landing reads its settings from that worktree.
4. It gets one topic, the main checkout's commands and `land = "owner"`.
5. A copy of the reader that takes the worktree's own file gives two topics, and the test goes red.

## How it holds the load

The approval's load is the whole feature's: about 159 new test functions, and the six fast levels
of a landing in their time on main plus 1 to 2 minutes. This part adds about 10 functions
(unmeasured estimate): table rows in files that exist, and four contract tests and one row of the git suite in real git (C119, C121, C125, X027), each a
few `git` runs in `tmp_path` and no `sleep`. Task 2 runs in the contract level, which is one of
the six fast levels; it starts no Claude Code, `gh` or agterm. Each builder reports the time of
the files it runs, so the report can say what this part adds.

## Tasks

1. **The unit rows of area 7.** Serves criterion 1, rows C112, C113, C115, C116, C117, C122,
   C123 and C124. Files: `tests/unit/settings/test_load.py`, `tests/unit/settings/test_set.py`,
   `tests/unit/settings/test_init.py`, `tests/unit/settings/given.py`, a new
   `tests/unit/settings/test_team_file.py` for C117 with a faked git port, and a new
   `tests/hooks/test_machine_yes.py` for C122.
   - C112: a table test over the three files that may say `branch.land`: "owner" in any one of
     them gives "owner" with that file as its `from`; "agent" in the team's file and nothing else
     gives "agent". Each row also asserts what the landing takes,
     `settings.landing.landing_of(checkout).land`, and its `own_land`, true only where the local
     or the home file alone says "owner": `landing_of` joins the files by its own call of
     `land.owner_said`, apart from `load.settings_of` (question 4 of the plan talk).
   - C113: rows for the local and the home file that say `land = "agent"`, `base`, or
     `protected`: each refused with the fix of `personal.OWN_LAND`.
   - C115: `::test_a_file_that_is_not_utf8_is_refused_by_name` takes a row for the team's file
     too: the main checkout on its base, the working team's file with a byte that is not UTF-8,
     refused with `.lem/settings.toml` named. The team's file takes its own path in
     `reading.source` (`base.team_text`, then `files.decoded`), which the local file's row never
     reaches (question 7 of the plan talk).
   - C116: the checkout is on `main` and `origin/HEAD` names `trunk`, so that no case passes
     when init takes the checkout's own branch (the test's `repository` gives both `main` today):
     `--base release` writes `release`; with no `--base` the file names `trunk`; with neither, the
     refusal leaves no `.lem/` folder (question 8 of the plan talk).
   - C117: `settings.landing.landing_of` and `settings.load.team_of` on a checkout whose HEAD is a
     task's branch, with a faked git port that holds the base's file: topics, checks, `land` and
     base are the base's. Neither function takes a git: `base.team_text` makes
     `GitCli(environ=os.environ)` when it gets none, so the test puts the fake in its place with
     `monkeypatch` on `lem.settings.base.GitCli`.
   - C119: the failed read is a fact only real git shows, so its test is in task 2 (question 2
     of the plan talk). A faked `show` that raises `Unanswered` already stops
     `base.committed` today and proves nothing.
   - C122: `hooks/machine_yes.MACHINE_TABLES` equals the tables `settings/places.TABLES` gives to
     the machine's file alone, and `said_yes` agrees with `load.machine_of` on a set of machine
     files (yes, no, an unknown table, an unknown key of `[corrections]`). One more case holds
     the gap between the two reads (question 3 of the plan talk): a file with `collect = true` and
     `[load] start = -1`, which the hook reads as a yes and the app refuses. The test asserts that
     `corrections.worker.worked` on the correction the hook wrote for it gives `queued=False`, sends
     nothing to Jev, and leaves no file in the waiting folder (`worker.taken` removes it first).
   - C123: `flow.topics`, `checks.commands` and `built.PATH` with `--local`, `--home` and
     `--machine`: each refused, and the team's file stays byte for byte.
   - C124: `lem path rulings` from a task's worktree whose branch commits another `paths.rulings`
     gives the main checkout's file; `paths.rulings` absolute, or with `..` out of the checkout,
     is refused at load.
   - X027: its texts come from a tag, a fact only git shows, so its test is in task 2 (decision
     5, question 5 of the plan talk).
2. **The contract rows in real git.** Serves criterion 1, rows C119, C121, C125 and X027. One new file,
   `tests/contract/test_settings_source.py`, with a throwaway repository and a linked worktree
   made with `git worktree add`, as `tests/unit/settings/test_load.py::test_a_tasks_branch_that_adds_a_built_file_adds_none_to_the_team` makes them;
   for C119 only, a row of `tests/contract/suites/git.py`, and the fix of decision 3 in the git
   port's `show` (`src/lem/adapters/git_cli_facts.py::Places.show`, the docstring of
   `src/lem/ports/git.py`'s `show`) and `src/lem/settings/base.py` when its test is red today.
   - C119: the failed read in real git. The main checkout is on another branch, so the base's
     commit counts, and the blob of `refs/heads/main:.lem/settings.toml` is removed from
     `.git/objects`; the working file holds a topic of its own. Today `git cat-file -e` exits 1
     there, as for a file that is not there (a probe in a throwaway repository, 2026-12-09), so
     `Places.show` gives None and the working file stands in. The test asserts that `team_of` of
     that checkout fails with `Unanswered` and gives no team with the working file's topic. The row
     of `tests/contract/suites/git.py` asserts that `show` of that blob raises `Unanswered`, while
     `refs/heads/gone` and a path that is not there still give None. A second case removes the
     base's commit object in place of the blob: `team_of` fails with `Unanswered` there too, and
     the git suite's row asserts that `show` raises `Unanswered` on that commit (decision 3).
   - C121: in each of five states (HEAD on the base; HEAD on another branch with `origin/HEAD`;
     the same with no `origin/HEAD`; a base that names another base; no commit of the file yet),
     `lem.hooks.team_file.team_text` and `lem.settings.base.team_text` give the same bytes. In
     each state the working file, the base's commit and, where a base names another, each of the
     two bases hold different bytes (a topic of their own), and the test asserts that both readers
     give the bytes of the source the state names, not only that they agree (question 6 of the
     plan talk).
   - C125: the run of "How it works". Each read goes through the code the landing runs, from
     the workspace of the worktree (`lem.store.places.workspace(worktree)`), and the test never
     writes the reader's expression again: checks and `land` through
     `lem.app.landing.world.rules(workspace)`; the topics through `lem.app.landing.review.briefed`
     itself, on a `frame.Context` with that workspace, where `jev_items.asked`, `propose_seen.span`
     and `review.known` are replaced with `monkeypatch`, and `review_brief.made` with a recorder
     that keeps the `topics` it gets and stops the call before anything is written. The test
     asserts the topics the recorder got. It proves it can fail in two ways: the branch's
     committed file, read with `git show feature/lift:.lem/settings.toml` and `tomllib`, holds the
     two topics; and with `lem.settings.base.team_text` replaced by a reader that returns the
     worktree's own bytes, the same `briefed` call gives the two topics. `team_of(worktree)` is no
     such proof: a linked worktree's `.git` is a file, so `base.team_text` finds no branch in it
     and reads the base's commit (question 1 of the plan talk).
   - X027: the files in the form of the release `lem.model.task.release.BEFORE` names load with
     no refusal, read at test time from this repository's tag `vBEFORE` (decision 5): its
     `.lem/settings.toml`, each TOML block of its `docs/settings.md`, and the team's file its init
     writes, made by its own `src/lem/app/init/template.py` (`written(base, codex)`, for
     `codex` "yes" and "no"), loaded by path from the bytes `git show` gives into `tmp_path`.
     Each loads with today's reader with no refusal, as the team's, the local, the home and the
     machine file where its tables allow. A tag that is not there fails the test, and never skips
     it: the release that moves `BEFORE` makes that tag.

## Decisions

1. **C120 has no test.** The approved criterion leaves it out, and the merged list says the owner
   has not answered whether its rule is right (Fable Doubt 3).
2. **A row that a kept test holds gets no new test.** The table above names the test, and the
   report repeats it. The criterion allows it ("or a kept test that holds it").
3. **A new test that is red on the base shows a defect, and this task fixes it in a commit of its
   own.** The merged list says C119's "failed read" fails today (Opus S11, from a read of the
   code): `git_cli_facts.show` takes any failure of `git cat-file -e` for "no file", so the
   working file stands in. A skip or an expected failure would lower the bar of topic 1, and the
   criterion needs a test that holds the rule. The builder confirms the red on the base first.
   The fix tells "not there" from a failed read: `git rev-parse --verify --quiet REV:PATH` that
   exits 1 is "not there" (None); any other exit, and a `git cat-file blob` that fails after it,
   raise `Unanswered` (the probe of 2026-12-09: `rev-parse` exits 0 and `cat-file blob` exits 128
   on the removed blob, and `rev-parse` exits 1 on a missing ref and on a missing path). A
   `REV:PATH` that exits 1 is "not there" only when the commit reads: when `REV` resolves and
   `REV^{commit}` does not (`rev-parse --verify --quiet`, exit 0 and exit 1 on a commit object
   removed, the probe of 2026-12-09), `show` raises `Unanswered` too (the gate's pick on question
   2 of the plan talk, from row C119 and the shared rule "no silent fallbacks"). It
   reaches each caller of `show` (20 lines in 9 files of `src/lem/app/landing/`, `grep -rn "\.show(" src/lem/app/landing`):
   each then fails loudly on an object git cannot read, where it took "no file" before, as the
   shared rule "fail loudly" asks. When the fix reaches past the settings reader and the git
   port's `show`, the builder stops and reports, and the lead takes it up the ladder.
4. **No guard of `docs/rulings/history.md` moves.** Each guard this area touches stays by its
   name (the merged list, part 5: rows 4, 21, 28, 30, 31 and 32). `history.md` does not change.
5. **The test of X027 reads the texts of `BEFORE` from its tag, each run.** A copy of the
   0.4.26 texts would hold 0.4.26 after `BEFORE` moves on, and a loader that refuses a key added
   after it would still pass (question 5 of the plan talk). The read costs no step at a release:
   a release already moves `BEFORE` and makes the tag (AGENTS.md, "A release"). The tag's
   template is code, so the test runs it from the tag's bytes; when its `written` takes other
   arguments in a later release, the test fails and names it, and that release's task changes
   the call.

## What it will not verify

- C120, by decision 1.
- That the correction hook says no to every machine file the app refuses. The hook reads the
  tables and `[corrections]` only, on the standard library (AGENTS.md: "the standard library only
  in a hook"), and the app checks each value with msgspec. On a file with `collect = true` and a
  wrong value in another table, the hook writes the owner's words into a file only he reads and
  starts the worker, and the worker removes the file and stops on the app's no
  (`worker.py::worked`, the C122 case above): nothing leaves the machine. A copy of the app's value
  checks in the hook is refused as unpriced: it prevents a file that lives until the worker reads
  it, on a machine file the owner edited by hand with a wrong value, which every other command of
  Lem refuses at once (question 3 of the plan talk).
- That a home or a machine file in the form of `BEFORE` loads: X027 reads the team files of the
  tag `vBEFORE` only, since its `docs/settings.md` documents the home and machine keys in
  Markdown tables (the gate's pick on question 5 of the plan talk).
- That the load fence of the hook uses the team's file it reads: C121 holds that the two readers
  agree, and the fence's own tests are another area of the merged list (area 9).

## Plan talk

Who argued the plan:

- the reviewer: Codex, GPT 6.2 Sol at high effort, as its pane's status line showed it (the seat
  `codex/gpt-6.2-sol:high` of `.lem/settings.toml`; no stand-in);
- the defender: Claude Code, Opus 5.5 at high effort, as its pane's status line showed it.

Two families. Seven turns, inside the bound of 4 × 8 + 2. Agreement carries no authority: the
review before the pull request reads each settled position as a claim.

The reviewer's list, numbered as it came:

1. **C125: can the red check reach the code that puts the topics into the review's brief?**
   Settled, at the cause. The test calls `review.briefed` itself, and its proof of failure
   replaces `base.team_text`. `team_of(worktree)` was no proof: a linked worktree's `.git` is a
   file, so the reader finds no branch and reads the base's commit (`src/lem/settings/base.py::team_text`).
   Repair 795fdbf87. Settled by the two, not checked by the review.
2. **C119: where does the test give the failed read?** A design choice. The repair a7d1dbab8 moved
   the test to real git (a blob removed from `.git/objects`) and named the fix of
   `Places.show` in decision 3: `rev-parse --verify --quiet REV:PATH` exit 1 is "not there".
   The reviewer's hold: a commit object git cannot read also gives exit 1 there (reproduced in a
   throwaway repository, 2026-12-09: the ref alone exits 0, `REV:PATH` and `REV^{commit}` exit
   1), so the fix still gives None and the working file stands in. Positions: the plan, decision 3
   as repaired (`src/lem/adapters/git_cli_facts.py::Places.show`); the reviewer, a fix that also
   tells an unreadable commit from a missing path. The ladder's gate settled it as checkable:
   row C119 ("with no fallback") and the shared rule "no silent fallbacks" pick the reviewer's
   position, which is now decision 3 and task 2's second C119 case.
3. **C122: do the hook and the app agree on a file with `collect = true` and a wrong value in
   another table?** A design choice. The first answer was a refutation (the row names the tables
   and the read of `collect`; a hook is standard library only, AGENTS.md; the worker checks the
   app's yes first, `src/lem/addons/corrections/worker.py::worked`). It held: the hook writes the
   owner's words and starts the worker before that check (`src/lem/hooks/handoff.py::handed`), and
   the ruling says "the hook works only on its yes". The repair 2a3243f2e added a C122 case of the
   worker's no and a line of "What it will not verify". It held a second time: a worker that exits
   in its start, before `worker.taken`, leaves the words on disk
   (`src/lem/cli/corrections/worker.py::run` imports the worker first). The ladder's gate settled it as cheap (a later task adds or drops the value checks of `machine_yes.py` at little cost; every other command refuses that file, and nothing leaves the machine): the plan as the talk left it stands.
4. **C112: does the test check who merges as the landing reads it?** Settled, at the cause:
   each row also asserts `landing_of(checkout).land` and `own_land`. Repair 00dd4b1d9. Settled by
   the two, not checked by the review.
5. **X027: what holds the form of `BEFORE` after it moves past 0.4.26?** A design choice. The first
   answer was a refutation (decision 5 priced the copy; AGENTS.md's rule of two releases). It held:
   a loader refactor can refuse a key that the release before writes. The repair f2df91a2c and
   3b439546d changed decision 5 (root): the test reads the texts of `vBEFORE` at each run, in the
   contract level. It held a second time: the tag's `docs/settings.md` has one TOML block, the
   team's `[built]`; the home's `auto_pick.on` and the machine's `corrections.collect` are in
   Markdown tables, so no home or machine file is read, and a loader that refuses
   `auto_pick.on = true` in the home file passes. The ladder's gate settled it as cheap (a home and a machine file go into the one test later at little cost; X027's failure, "an update that refuses every repository's settings", is the team's file): the plan as the talk left it stands.
6. **C121: which bytes tell the sources apart in each state?** Settled, at the cause: the working
   file, the base's commit and each of two bases hold their own bytes, and the test asserts the
   source the state names. Repair e7c03edef. Settled by the two, not checked by the review.
7. **C115: which kept case fails when the team's file takes bytes that are not UTF-8?** Settled, at
   the cause: a row for the team's file, which goes through `reading.source` and
   `base.team_text`. Repair be2caac6f. Settled by the two, not checked by the review.
8. **C116: does the case with no `--base` give `origin/HEAD` another branch than HEAD?** Settled,
   at the cause: HEAD on `main`, `origin/HEAD` on `trunk`, `--base release`. Repair 01516244d.
   Settled by the two, not checked by the review.

Mechanisms a repair added: none. The fix of `Places.show` (question 2) is decision 3's, which rests
on criterion 1 (row C119) and the shared rule "fail loudly", and reaches every caller of
`GitFacts.show`; the reviewer called it at the cause.

Raised after the first turn, not argued: none.

Refused as unpriced: a copy of the app's value checks of the machine's file in the correction
hook (question 3).

What changed in the plan:

- question 1: task 2, C125;
- question 2: task 1 and task 2 (C119 moved to real git, with a row of
  `tests/contract/suites/git.py`), the table's C119 row, decision 3;
- question 3: task 1, C122; "What it will not verify";
- question 4: task 1, C112;
- question 5: task 1 and task 2 (X027 moved to the contract level), the table's X027 row,
  decision 5, "How it holds the load";
- question 6: task 2, C121;
- question 7: task 1 (C115 added), the table's C115 row;
- question 8: task 1, C116;
- no question: task 1, C117 names where its faked git goes, since `team_of` and `landing_of` take
  none (4fbae7aab, the defender's read).
