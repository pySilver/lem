# Lem

Lem is the `lem` skill and the skills it ships, and the app `lem` they call: one flow for a unit of
work in any repository, with each project's settings kept in that project's repository. The docs,
built from the pages of `docs/`, say what it does and how it works; the site's landing page and
`README.md` point to them; this file says how to change it.

## Rules for a change here

- **The skill knows no project.** No repository, product, path or person of a real project appears
  in `skills/lem/SKILL.md`, the stage files, the harness files or the templates, except as the
  dated source of a measurement ("convertiser-server, 2026-11-14"). What a project needs to say,
  it says in its own `.lem/` folder or its own `AGENTS.md`.
- **A stage names a capability or a role, never a tool.** `spawn-builder`, `second-opinion`,
  `ask-owner`, `fan-out`, `show-page`, `load-skill`; the question gate, the persona panel, the
  review tool. `skills/lem/harness/README.md` is the contract. A tool's name belongs in the one
  harness file of its agent. A skill this repository ships is named by its name, which is the
  same in every agent: `lem-NAME`, which the owner calls as `/lem NAME`. Every skill, agent and
  command of the plugin carries Lem's name, so that none meets a developer's own.
- **A harness file exists only for an agent the contract was checked in.** Do not write one from
  another project's notes about an agent.
- **A number in a skill file carries its source and date.** A rule that rests on a measurement
  says so; a rule that rests on a guess says that instead.
- **One stage file per subcommand, read only when it runs, and a part that only one path reads
  is a file of its own.** `SKILL.md` holds what is true in every stage. A rule that one stage
  needs goes in that stage. A part of a stage that only one of its paths needs (the interview,
  an investigation, the polish pass) is a file beside it, and the step that chooses the path
  names that file in one line: a task on the fast track reads nothing that only the standard track needs.
- **A task's phases stay apart.** `plan` and `build` are the lead's, in the build phase. A step
  that reads a task's code or its diff goes to the lead, a builder or a fresh agent (the
  investigator, the grilling agent, the review, the merge agent), never into the shape (`new`,
  `interview`) or the landing (`land`).
- **The app is Python 3.14 on the well-known library for each job, and its texts say "the
  owner".** Click for the command line, msgspec for every record and setting, tomlkit for a
  settings edit, Starlette, uvicorn and Jinja2 for the board, httpx beside them, Pillow for a
  picture's size, and the standard library only in a hook. `lem help` prints text. `lem version` prints JSON with no
  envelope. Wrong command syntax is a Click error on standard error with exit 2. A dispatched
  command prints the JSON envelope of `src/lem/kernel/envelope.py`: exit 0 on completion, exit 1
  on a refusal with its code, why and fix, or exit 3 on a fault with its traceback in `lem.log`. No
  silent default for a choice that is the owner's (`lem init` with no base it can tell asks for
  `--base`). Every string the app prints or writes for a person, its `--help` too, says "the
  owner"; comments, docstrings and the stage files keep their voice. The gates hold the style with
  no `noqa`: ruff, pyrefly, wemake-python-styleguide (up to 15 members and 20 imports a module) and
  import-linter (the layers of `docs/plans/2026-11-25-lem-built-again.md`, part 2).
- **A docstring says what the code does and why, in at most 15 lines for a module and 5 for a
  function or a class, and names no plan, no decision number and no date of a decision**: git and
  `docs/plans/` keep those. Keep each docstring you write or edit to it, and leave alone one you do
  not otherwise change. The docstring gate of the gates level fails a branch that adds one over its
  cap or makes one longer; one too long before the gate came passes until someone cuts it.
- **A change is measured by what it costs a developer on a small task** (the touches it asks of
  him, the waits, the agents it starts) as well as by what it guards.
- **Lem's own tasks take the same landing steps as any other project's tasks.** The landing
  runs the checks in the task's worktree.
- **Documentation describes the current state.** No changelog paragraphs, no "previously". Lem's
  docs pages are the pages of `docs/` that the site builds (not `docs/plans/`, `docs/backlog/`,
  `docs/rulings/` or `docs/free-hour.md`), `README.md` and `landing/`. The pages of `docs/` are
  the one source of the docs, in ASD-STE100, each with one job, an aim of under 800 words and a
  soft line in `[guides]` of `tests/unit/texts/word_limits.toml`, with a ceiling of two times it.
  A page holds what a developer does, sees or types, and the fix when a step stops; internals
  (state files, locks, timers, retries, record fields) go to the stage files and the docstrings.
  The landing page and `README.md` hold only what a visitor needs before them. The guides, the
  landing page and `README.md` speak to “you” in a friendly tone within ASD-STE100. Use no
  contractions or idioms. Use at most 25 words in a description and 20 in an instruction.
  A flow picture on the site or in `README.md` is an SVG drawing in two files in `assets/`, one
  light and one dark, shown in a `<picture>`. In plans and task documents, a chart writes each
  node's and each edge's text in double quotes. A page that changes is looked at on the built
  site at the phone widths 375, 390 and 430, at a tablet's width and at a desktop's.
- **A maintainer's session with nobody at the terminal reads `docs/free-hour.md` first.** It changes
  no file that git tracks, makes no branch and no worktree, and never pushes; a task's own session
  is not one. Nor is the night's release ("A release"), a script with no session: its version
  branch, the merge of its pull request and its tag, with the push of the tap's formula, the GitHub
  release and the start of the site's build that come with it, are the one push a night makes.
  The scheduled `/lem night` of this repository takes its free hour as a search only, writes what
  it finds as proposals into the night's file of the day (`skills/lem/stages/night.md`), and opens
  no task here: asked on 2026-11-21 whether a night here may open pull requests, the owner
  answered "A3 no". The scheduled `/lem retro` of this repository takes no free hour: it is a
  retro only.
- **A change of the form of a record, an event or a state takes two releases.** It reads the form
  of the release before and writes one that the release before still reads: a new key goes beside
  the old one, and no key the old reader reads is renamed or removed; the next release may drop
  it. Its test reads a record of the old form, and finds each old key in one the new code writes.
  The release before also writes, and drops each key it does not know. A new key of a task's
  record that it must not drop goes into `NEEDS` of `src/lem/store/forms.py`, at a form above the
  highest form the newest release writes, with `NEWEST` beside it at least that form and never
  lower: the first write that gives the key a value raises the record's form, and that release
  then refuses to write the record (`record-form`). A key it may drop goes, with its reason, into the list beside
  `READ_NOW` in `tests/unit/store/test_release_pair.py`.
- **A new ruling of the owner is one bullet of `docs/rulings/rulings.md`**, under the heading of
  its group: the rule in one sentence, in bold; only where the sentence alone could mislead, at most
  three lines more, with his words in quotes only where they are the rule or its limit; his day in
  parentheses at the end. No history in a bullet.
- **A ruling that replaces another takes its bullet's place**, and git keeps the old one. A ruling
  that changes a part of another changes that bullet's words. A bullet leaves the list only on the
  owner's word.
- **A rule that a test or one place now holds may move to `docs/rulings/history.md`, on his
  word**: a line of its first part with the test's name, which `tests/unit/guides/test_rulings.py`
  finds or fails, or a line of its second part with the place's path. A rule goes back to the list
  when its test or its place no longer holds it: the session that sees it moves it at once and
  tells him.
- **A new choice of the maintaining session is a bullet of the list's last part**, "Choices of the
  maintaining session", with `decided` before its day, **when no code, test or text can show it**;
  otherwise it is in the message of the commit that made it. The `decided` lines of
  `docs/rulings/history.md` are choices of the maintaining session that a test or one place holds.

## A release

A release is one commit on `main` and its tag, made nightly and by hand with one command,
`.venv/bin/python -I -B scripts/release.py`: by hand on the owner's word, and at night by the
night's job once its full run on `main` is green. The commit comes to `main` as the squash merge
of a version pull request that the script opens and merges, never as a push of `main`; no other
merge writes a version, a tag or a marketplace entry. In the release, `version` in
`.claude-plugin/plugin.json`, in the `lem` entry of `.claude-plugin/marketplace.json` and in
`.codex-plugin/plugin.json` is `NUMBER`, and the entry's `ref` is `vNUMBER`. The entry's source is
the HTTPS clone URL, so an update needs no SSH key for GitHub. The Codex marketplace,
`.agents/plugins/marketplace.json`, names the plugin by its folder and carries no version: a Codex
install takes the tag with `--ref vNUMBER`.

The script works in the checkout that holds it, with that checkout's `.venv`. It starts only on
`main`, with no change in a tracked file, staged or not, and at `origin/main` after
`git fetch origin main --tags`; else it says why and the fix, and changes nothing. An untracked
file does not stop it. The last release is the greatest `vX.Y.Z` that origin holds, `PREVIOUS` is
its number and `NUMBER` the next patch number; a local tag `vNUMBER` that origin does not hold
stops the start too. Then it asks GitHub for the pull requests of the branch
`release/vNUMBER`, and a fork's pull request of the same branch name does not count. One that is
still open stops the start, with `gh pr close` as the fix. One that GitHub merged is a release
that a red after its merge left with no tag: the script takes it up at the proof of step 4 and
goes on from there, with no new pull request, also when a docs merge came to `main` after it.
Before the tag it reads the two jobs of step 3 once on the pull request's head: a job that ended
in another way than `success` is red, and one not reported yet or still running is red with `run
the script again after the checks of #N pass`. Both tag nothing, keep the merge and move nothing
back.
When every commit since `vPREVIOUS` is a release commit, whose whole subject is
`chore(release): Lem NUMBER` with NUMBER of three numbers, or there is none, it prints
`no release: no new commit since vPREVIOUS`, runs no step and exits 0; any other commit counts, a
`docs` one too, and a `chore(release)` one with other words. A `release/vNUMBER` on origin with
no such pull request, which a stopped run left, the script then deletes with a lease on its commit,
and says so in one line, but only when that commit is one of its own: its subject is
`chore(release): Lem NUMBER`, it changes only the files that a release writes (the three files of
the version and the four of `move_before.py`, `RELEASED` in the script), and its parent is on
origin's `main`. Any other branch of that name stops the start, and the fix names it. Then it
takes each step in this order, prints each step's line as it ends, and stops at the first red
one:

1. The full run, `.venv/bin/python -I -B tests --level full` on `main`. A landing runs the fast
   levels and the task's own case files of journeys and browser. This run and the night's run
   those two levels whole on every change since the release before. The night's job, whose run
   of the full level was green on a commit, passes it as `--full-run-green COMMIT`, and the
   script skips its own run only when `COMMIT` names `HEAD`.
2. The version, in the three files and the entry's `ref`, then `uv sync --locked`, so that the Lem
   of the checkout's `.venv` says `NUMBER` too. Then
   `.venv/bin/python -I -B tests/unit/store/move_before.py PREVIOUS` (`0.4.30` for the release
   `0.4.31`): it sets `BEFORE` in `tests/unit/store/before.py` to `PREVIOUS` and writes the three
   files of `tests/unit/store/records/` again with the code of the tag `vPREVIOUS`, and the
   release's commit takes those four files with the version.
   Then `.venv/bin/python -I -B tests --level release`. It checks that the installed package
   and the running release say the plugin's version, the marketplace entry clones its tag,
   and `BEFORE` names the previous release tag; and, with `uv build`, that the sdist and the
   wheel carry the plugin's files and the wheel installs `lem` and `lem-hook`. When those checks
   are green, the same command runs the six fast levels on the checkout, as a landing runs them:
   the version edit and `move_before.py` change what those levels read since step 1's full run.
   It stops at the first level that fails, and a red release check runs none of them. Neither a
   landing nor a full run runs this level. Before the version, and again before
   `move_before.py`, a change in a tracked file that the script did not write is red: an edit
   made during the run stays as it is, in no commit.
3. The commit `chore(release): Lem NUMBER` of the files the script wrote, on a detached `HEAD`, so
   that the checkout's `main` stays at `START`, the commit the script started on. Until then `HEAD`
   has to stay `main` at `START`, or the run is red at `main moved during the release`. Then the
   changelog, the push of the branch alone, `git push origin COMMIT:refs/heads/release/vNUMBER`,
   `COMMIT` the release's, and the pull request into `main`, titled `chore(release): Lem NUMBER`,
   whose body names the start in a line `tested-base: START`. Then the script waits, for at most 30
   minutes (`--checks-limit SECONDS`), a guess at a run on GitHub's macOS runner, and reads again
   every 30 seconds (`--every SECONDS`; a value that is not a finite number of 0 or more is refused
   at the start). It merges only when the jobs `Lem / portable` and `Lem / full` passed on `COMMIT`
   and GitHub's `mergeStateStatus` of the pull request is `CLEAN`, `UNSTABLE` or `HAS_HOOKS`; this
   holds while `main` is unprotected too. The jobs are read with `gh api
   repos/pySilver/lem/commits/COMMIT/check-runs?check_name=NAME`, `NAME` URL-encoded: the name of a
   check run is the `name:` value of its job in the workflow, which here holds the slash. Only a run
   of GitHub Actions on `COMMIT` counts, its newest one. A job that is not reported yet, queued or running waits; any conclusion
   but `success`, `skipped` and `neutral` too, is red at once. A read that fails waits, and its
   error shows at the limit. `UNKNOWN` and `BLOCKED` wait, `BEHIND` and `DIRTY` are red at `main
   moved during the release`, and `DRAFT` and the end of the wait are red. Before the merge,
   origin's `main` has to be `START` still, or the run is red at `main moved during the release`,
   and the next run starts from the new `main`. The merge is `gh pr merge N --squash
   --match-head-commit COMMIT --subject "chore(release): Lem NUMBER"` with `--delete-branch`, and
   the script reads what GitHub did with `gh pr view`, whatever the merge answered. The changelog,
   the body of the GitHub release, is `lem-release-vNUMBER-notes.md` in the system's temporary
   folder: each commit subject since `vPREVIOUS` once, as `git log` prints it, under a heading for
   its type (`feat`, `fix`, `perf`, `refactor`, `docs`, `test`, `chore`, each other type by name,
   then `other`), and no release commit.
4. The proof and the tag. The merge commit is on origin's `main` as the script fetches it, a
   later merge on top too, and the pull request's base is `main` when `gh` names one. It has
   `START` as its first parent, the tree of the release commit, the release's subject, `NUMBER`
   in the three files, and against its parent it changes only the files that a release writes.
   The pull request's head has one parent, `START`. Else the run is red at `the proof` and tags
   nothing. Then the script pushes the tag alone,
   `git push origin MERGE:refs/tags/vNUMBER`, `MERGE` the merge commit, and moves the checkout's
   `main` to it with `git merge --ff-only`. A tag `vNUMBER` that origin holds on another commit is
   red.
5. `lem use main`, when `lem use` says that this Mac runs `main`; it skips the step when `lem use`
   says `release`. A push moves no build of `main`, and a merge of Lem or `lem use main` does.
6. The formula of `pySilver/homebrew-tap`, in a temporary clone of the tap: it takes the tag
   `vNUMBER` in its `url`, its `version`, the `sha256` of the tag's archive as GitHub serves it,
   and the merge commit in its `build-commit` line and in its test, and the script commits it
   as `lem NUMBER` and pushes the tap's `main`. The formula builds with uv from the release's
   `uv.lock`, and an install of it says `NUMBER` and that commit in `lem version`. On a Mac that
   runs `main`, `lem version` answers from the build, and
   `/opt/homebrew/opt/lem/libexec/bin/python -I -m lem version` from the installed app.
7. The GitHub release `vNUMBER` of `pySilver/lem`, titled `Lem NUMBER`, with the changelog as its
   body.
8. The site: `gh workflow run pages.yml --repo pySilver/lem --ref main`, which nothing else
   starts.

Its last line names the release, the steps it took, the places that say `NUMBER`, and what is
still owed: the look at a page that the release changed on the published site. A release by hand
takes that look in the session that ran the script; the night's release leaves it to the owner.

A red step before the merge prints `red at: NAME` with the last lines of the step, and the script
exits 1. It moves back what it made, and only that: it closes its pull request, deletes its branch
on origin while the branch names the release commit, puts `HEAD` back on `main` from the release
commit, puts back a file it wrote while the file still holds the script's bytes, then runs
`uv sync --locked` again, so that the `.venv` says `PREVIOUS`. It never touches `main` on origin,
and it touches no untracked file. A push or a merge whose answer is lost is read back: the branch
with `git ls-remote`, the merge with `gh pr view`. A pull request that GitHub merged goes on to
step 4, an open one is red and moved back, and one that cannot be read is red at
`the merge; GitHub's state is unknown`, with nothing moved back; so is a merged one whose merge
commit cannot be read. A fault of a step that is no red of its own (an error of the operating
system or of Python) is a red of that step. A stop signal, SIGINT or SIGTERM, is a red like any
other: before the merge the script ends its child, moves back what it made, and ignores a second
signal from the first line of the red on; after the merge it names what is owed. SIGKILL cannot be caught, so a caller with a time
limit, as the night's job is, gives the script at least 40 minutes when it passes
`--full-run-green`: the 30 minutes of the wait, the release level (the six fast levels have
5 minutes of budgets in `tests/levels.py`, and its own checks and `uv build` are unmeasured), and
the push and publish steps (unmeasured). A caller that runs the full level in the script adds its
time.

A red step after the merge undoes nothing, since the release is on `main`: the script prints
`Lem NUMBER is merged in #N; red at: NAME` and the last lines of the step, and exits 1. From the
merge to the push of the tag, `main` holds a `marketplace.json` whose `ref` is `vNUMBER`, a tag
that origin does not hold yet; a red there leaves it so until the next run tags the merge. A red at
the proof tags nothing, and each next run stops at the same proof until the owner looks at the pull
request. A red before the tag is on origin asks only for the next run, which takes the release up
at the proof. After the tag, the script prints each step that did not run with its command, and
the version the tap's formula still says against the tag's. The owner takes those steps by hand:
a second run finds no new commit since `vNUMBER` and makes no release.

A red full run stops the release. A case that failed is a defect: the session finds the merge that
broke the level, a task repairs it, and the full run on `main` goes again after that task lands. A
level with no result, or a failure the fixtures give as a fault of the machine (no Chromium for the
browser level, no Claude Code, or one that can not start, for the journeys level's check of the
plugin), is no defect of a merge: the session puts the machine right with the step the fault names
and runs the full level again. Only a red that stays after that is a defect.

An update installs that tag, so a merge to `main` reaches no user of the release. A Mac runs
`main` once its switch says so (`lem use main`, `docs/update.md`, "Run main"): each merge
of Lem on that Mac moves Lem's own build of `main` in Lem's home folder, the board server and each
new task session follow it, and `lem use release` takes the Mac back. A release reads the records of
the release before; a record that it cannot read, its task's own session repairs
(`skills/lem/stages/record.md`). The owner's Mac takes each release first, and a newer one
repairs a bad one.

## The owner's rulings

`docs/rulings/rulings.md` lists the owner's rulings in force under the twelve groups, and in its
last part the maintaining session's choices open to him. Read it whole once in a session, before a
change to Lem. A change that adds a part to Lem (a skill, a hook, a command, a key of the settings,
a tool it needs) reaches each bullet of "What Lem is, and who it is for". A ruling is reopened only
by asking him.

`docs/rulings/history.md` holds what left the list, still in force, each with the test or the one
place that holds it: read it when a change touches one.

## Checks

```bash
uv sync --locked                                     # .venv: Lem from this checkout, editable, and its tools
npm ci                                               # ESLint and neostandard, for the gate of the JavaScript and TypeScript
.venv/bin/python -I -B tests --level gates           # ruff, pyrefly, wemake, import-linter, ESLint, the test budget, the docstring gate
.venv/bin/python -I -B tests --level unit [PATHS]    # the unit level, or the files of it named
.venv/bin/python -I -B tests --level release         # the version and archive checks of step 2 of "A release", then the six fast levels
.venv/bin/zensical build --clean                     # the docs into _site/docs/, which git ignores
```

`tests/__main__.py` is the one entry. Its docstring, `tests/levels.py`, `tests/conftest.py` and
the comment of `[checks]` in `.lem/settings.toml` say what each level runs, what a landing adds
and what a run counts. A landing runs the six fast levels, then the task's own case files of
journeys and browser, those its diff changes or adds. It stops at the first failed level.
Journeys and browser run whole in the full level each night on `main` and before a release.
A level that an agent runs through `lem fence` or `lem serial` fails when it reaches 30 minutes:
the run stops it (`fence_run.limit_of`). The test entry and the landing's own checks set no limit.
Each level's line ends with its time against its budget (`in 41 s, budget 60 s`, and `over its
budget` past it), and the last line of a full run, a landing or a release names each level over
its budget: a warning that fails nothing. The budgets are `BUDGETS` in `tests/levels.py`, each
level's time in one timed full run times 1.5, a guess; the release level has none.

The loop: the unit level of the files a change touches after each edit; at its end, for a builder of
a lead's plan as for the fast track's builder, only the test files of the code it changed, those it
changed or added, those of the direct callers of that code and the gates, never a whole folder (on
PR 203, the 11 journey cases of a one-line change, not the 252 of the folder). The tester and the
polish pass run no `--level gates`, but the tools of `tests/gates.py` that check one file of each
kind, on their own files alone: `.venv/bin/ruff format --check`, `.venv/bin/ruff check` and
`.venv/bin/pyrefly check` on a Python file, `.venv/bin/flake8` (wemake) too on a file under
`src/lem`, `node_modules/.bin/eslint` on a JavaScript or TypeScript file, and `shellcheck hooks/run`
when they changed that file (skipped where the machine has no ShellCheck, as the gate skips it). The lock
check, import-linter, the test budget and the docstring gate read the whole project or the whole
branch, so they run at the landing. `--level landing` runs once before `main` moves, which the landing's check runs: the fast levels whole and the journey and
browser files the diff touches; the night's full run takes the rest. `--level full` runs once on
`main` before a release ("A release"), one at a time on a machine (the entry takes
`/tmp/lem-full-run.lock`). Use the counts of the last full run as the baseline.
The suite is the one the owner's word of 2026-12-08 asked for ("Delete now, write after"): the
gates, the guard tests that `docs/rulings/history.md` names with the files they need, the model
and histories levels, and the cases of the merged list,
`.claude/reviews/2026-12-08/minimal-suite/merged-list.md`, area by area; an old case is read at
2b0b24b0c, the commit before the deletion. A new test proves one criterion at the cheapest level
that can show its failure: a new journey or browser case is only for an effect no faster level
can show; one case proves two criteria only when the review names the check of each and shows
that each fails on the code before the change; and the review flags a new case that repeats a check a faster case already makes.
Run one journey for the path. Test its other inputs at a lower level.
A rule that takes facts and returns a result is a unit
case, a call of its function; a fact only git can show is a contract or journey case, in a
throwaway repository. A check that makes a dated name or reads the time keeps the value it made and
checks that value. Never make a timing assertion depend on a step that finishes in less than
one second.

A browser case covers one of the board's ten main screens, a fixed set: the workspaces index; the
board with its columns; the waits, backlog, activity and done views; and the task panel's
overview, criteria, checks with timeline, and artifacts tabs. A change of the board edits the case
of the screen it touches, and adds a browser case only when it adds a main screen. The list of
guards is the first part of `docs/rulings/history.md`, "Held by a test or by the code": a guard
named there goes only when its replacement guards the same rule, and the commit that removes it
names the replacement on its line, or `tests/unit/guides/test_rulings.py` fails.

A change gets a test only for a break worth catching: a criterion whose change could break
silently what a topic of `flow.topics` in `.lem/settings.toml` names, or Lem's compatibility rule,
the two-release rule of "Rules for a change here" (an older release still reads what a new one
writes), or that is the one journey of a main path. A silent break shows no error, no refusal and
no red check where it happens. A bug fix gets a test only when its bug was silent and broke a topic
or that rule, and the lead (on the fast track, the session) logs that reason as a decision, which
the pull request lists. Such a criterion gets a new test only for a break that no test on the base
catches: the agent that writes its test first breaks its code in a throwaway copy of the branch.
When a test on the base fails there, the criterion gets no new test, keeps the break as a patch,
and says `- no test: caught by NAME in `FILE`, run with `COMMAND``; the review replays that patch,
and a NAME that does not fail on it is a must-fix. Each other criterion says `- no test: REASON`, and a loud one names what shows
the break (`- no test: loud: lem land refuses with no-tip`). Similar cases share one table test,
each row a `pytest.param(..., id="...")` on lines of its own, so that the review names a row out of
reach as `test_x[ID]` and the repair deletes that row alone. Rule 2 of "The rules of a test" in
`agents/lem-tester.md` holds the rule, and rule 4 the table. A change to a stage file has no test:
its test is a real task, so say in the commit which task showed the need.

The suite holds at most `BUDGET` test functions, the constant of `tests/budget.py`: each function
whose name starts with `test_`, at any depth of a `.py` file under `tests/`, counted by `ast`. The
gates level fails a branch over it with `1,188 test functions, budget 1,176` and the two ways out.
Anyone lowers it. It goes up only on the owner's word: the task's session logs it with `lem
decisions log SLUG --by owner` and its proof, and the repair builder raises it to his number with a
line under `## The bar` that names that decision. Otherwise the branch removes tests that the
rules of a test give no place, with one line for each file under `## The bar` (`- PATH: N tests
removed, REASON`). The gates level also runs the docstring gate of `tests/docstrings.py` on the
Python files the branch changes, and fails a docstring that the branch adds over its cap or makes
longer, one line each (`PATH:NAME: N lines, cap C`).

To run a clone of Lem in one session, load its folder as the plugin
(Claude Code 2.1.325, 2026-11-17: the session listed every `lem:` skill and `lem:lem-builder`):

```bash
claude --plugin-dir /path/to/lem   # for this session only
```

The `lem` on that session's `PATH` is still the installed app, which starts Lem's own build of
`main` on a Mac that runs `main`: put the checkout's `.venv/bin` first on the `PATH` to try the
app of the clone. Codex runs each shell command as `/bin/zsh -lc`, whose `path_helper` puts
`/opt/homebrew/bin` first again (codex-cli 0.176.0, 2026-12-11): there the project's own
`.codex/config.toml` does it, with `shell_environment_policy.set` naming `PATH` and a `ZDOTDIR`
whose `.zprofile` puts the `.venv/bin` first, and Codex reads that file only in a folder the owner
trusts.

On a Mac that runs `main`, `lem session open` always adds `--plugin-dir` with the link `current`
of Lem's own build, and `LEM_PLUGIN_COMMIT=COMMIT` beside `LEM_TASK`. Elsewhere, when the project
has no enabled install of `lem@lem`, it adds `--plugin-dir` with the app's own data folder,
through Homebrew's `opt` link when that link holds it (`kernel.paths.lasting`), so that the folder
outlives an upgrade. The lead reads the folder for the plan talk's pair from `lem session
plugin-dir`.

A task session that the clone's `lem session open` opens gets the clone's `skills/lem/SKILL.md`,
`skills/lem/harness/claude-code.md` and `skills/lem/prompts/session.md` in its system prompt,
from a file in `system-prompts/` of Lem's home folder whose name holds the release and a digest of
its bytes (`skills/lem/harness/claude-code/task-session.md`). An edit of those texts reaches the
next task session the clone opens; a session already open keeps the texts it started with, also
when agterm starts it again.

## Layout

Each module's docstring says what it does and why, in at most 15 lines ("Rules for a change
here"), and `ls` shows where each thing is. Part 2 of `docs/plans/2026-11-25-lem-built-again.md`
gives the package tree, and the contracts of `[tool.importlinter]` in `pyproject.toml` hold its
layers. This list keeps what none of them says.

- `skills/lem/assets/`: `lem.css` and `lem.js` are the look and the palette every page of Lem
  shares, and a new page for the owner links both and brings no style of its own.
- `docs/plans/`: the plans that built Lem, each finished one with a status line that names its
  commits and where later decisions changed it.
- `zensical.toml`, `overrides/` and `docs/assets/`: the docs.
- `scripts/`: the maintainer's scripts, outside the sdist and the wheel of Lem's package:
  `release.py` makes a release ("A release").
- `landing/`: the site's landing page, by hand: the pitch, the scene, the board's pictures, the
  install lines of `docs/install.md`, short sections with their figures, and links into the
  docs, with no guide text.
- `.claude-plugin/` and `hooks/`: the plugin `lem`. Every text and message says `lem NAME`, so one
  permission rule, `Bash(lem *)`, covers them on every machine and after every update.
  `hooks/mod/` is its hooks module, TypeScript with erasable syntax only, which Claude Code and
  Node run as it is: ESLint checks it in the gates, and the unit level runs its cases,
  `node --test tests/unit/hooks/reloader.test.ts`, through `tests/unit/hooks/test_reload_module.py`.
  An interactive Claude Code writes `.claude-plugin/types/` and `tsconfig.json` into the plugin
  folder it loads; git ignores both, and ESLint the first.
- `.codex-plugin/`, `.agents/plugins/` and `hooks/codex.json`: the same plugin for Codex, its
  marketplace and its hooks, with the skills of `skills/`. One Codex rule,
  `prefix_rule(pattern=["lem"], decision="allow")`, lets Codex run every `lem` command.

## The shipped skills are copies, not yet under the rules above

Each was copied from where it worked and changed only as far as the new layout needed. Their text
still names Claude Code's tools. Bring one under the capability rule when a second agent has to run
it, not before.

The set is deliberately small. A tool with its own life (revmux, agterm, the mailbox chat, the
backlog recipe, cronn, plannotator-tui, Plannotator, Codex) is checked for by `lem doctor` and
never copied in. The backlog's item format is the recipe's, and Lem's builders read
it in rule 6 of `agents/lem-builder.md`; no builder loads the recipe's skill, which is the owner's
own tool.
