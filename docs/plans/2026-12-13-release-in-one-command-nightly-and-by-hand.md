# A release of Lem in one command, nightly and by hand

careful: yes, because the script pushes `main` and a tag to origin and pushes the tap's formula, also at night with nobody at the terminal ("Lem changes a developer's repository without his word: a push"), and a defect in its restore after a red step could throw away an edit of the owner's in his checkout ("Lem writes over something of the developer's"); task 3 also changes rulings of the owner, by his word of 2026-12-13 ("A change bends a ruling of the owner").

## Acceptance criteria

Size: full, because the script takes an irreversible push and the owner's rulings change with it.

1. One command makes the whole release: on `main` at `v0.4.32` with merges since, `.venv/bin/python -I -B scripts/release.py` takes the steps of "A release" in their order and ends with one line that names the release and each step it took.
   1. The checkout is on `main`, with no change in a tracked file, at the commit of `origin/main`; three commits came since `v0.4.32`.
   2. The script runs the full run on `main`; it is green.
   3. It sets the version `0.4.33` in `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json` (with the `ref` `v0.4.33`) and `.codex-plugin/plugin.json`, runs `uv sync --locked`, `tests/unit/store/move_before.py 0.4.32` and `--level release`; all are green.
   4. It commits `chore(release): Lem 0.4.33`, tags `v0.4.33` and runs `git push --atomic origin main v0.4.33`.
   5. It takes the steps after the push (criterion 6) and prints `Lem 0.4.33 is released` with the steps it took and each place that now names 0.4.33: the plugin's three manifests and the marketplace `ref` on the pushed tag, the tap's formula and the GitHub release.
   - test: `.venv/bin/python -I -B tests --level contract tests/contract/test_release_script.py::test_one_command_takes_the_steps_up_to_the_push_and_pushes_main_and_its_tag` in `tests/contract/test_release_script.py`
2. A red step before the push, or a push that origin refuses, stops the script there and puts back only what it made itself, so `main`, the tags, origin and the checkout's `.venv` are as they were.
   1. The script sets `0.4.33`, runs `uv sync --locked`, and runs `--level release`; a test fails.
   2. The script prints `red at: the release level` with the last lines of that step's output, and exits 1.
   3. No step after it runs: no commit, no tag, no push.
   4. The files the script changed are as they were at `v0.4.32`, it runs `uv sync --locked` again so the checkout's installed Lem says 0.4.32, `main` is at the commit it started on, `git tag` holds no `v0.4.33`, and an untracked file stays as it was.
   5. When the red is the push itself (origin's `main` moved meanwhile), the script also removes its local commit and its local tag, with no push of any kind, and origin holds neither.
   - test: `.venv/bin/python -I -B tests --level contract tests/contract/test_release_script.py::test_a_red_before_the_push_or_a_refused_push_puts_back_only_what_the_script_made` in `tests/contract/test_release_script.py`
   - test: `.venv/bin/python -I -B tests --level contract tests/contract/test_release_script.py::test_an_edit_nobody_committed_during_the_run_stops_it_and_goes_into_no_release` in `tests/contract/test_release_script.py`
3. With no new commit since the last tag, the script makes no release and says so: when every commit after `v0.4.32` is a `chore(release)` commit, or there is none, it prints `no release: no new commit since v0.4.32`, exits 0, and runs no step, not even the full run; any other commit (a `docs` commit too) counts.
   - test: `.venv/bin/python -I -B tests --level contract tests/contract/test_release_script.py::test_with_no_new_commit_since_the_last_tag_the_script_makes_no_release` in `tests/contract/test_release_script.py`
4. The script refuses to start, exits 1 and changes nothing when the checkout is not on `main`, has an uncommitted change in a tracked file (`README.md` edited and not committed), or is not at `origin/main` after a fetch; it names the reason and the fix, and an untracked file (`amp`) does not stop it.
   - test: `.venv/bin/python -I -B tests --level contract tests/contract/test_release_script.py::test_the_script_refuses_a_checkout_that_is_not_main_clean_at_origin_and_changes_nothing` in `tests/contract/test_release_script.py`
5. `--full-run-green COMMIT` skips the script's own full run only when `COMMIT`, short or full, names the checkout's `HEAD`; with any other commit the script exits 1 with the reason and runs nothing.
   1. The night's job runs the full level on `a1b2c3d4` of `origin/main`; it is green.
   2. It runs the script with `--full-run-green a1b2c3d4` in that clone, on `main` at `a1b2c3d4`.
   3. The script skips its full run and goes on from the version.
   4. Run with `--full-run-green 9f8e7d6c` on `main` at `a1b2c3d4`, the script refuses: `9f8e7d6c is not HEAD`.
   5. When `origin/main` moved to `e5f6a7b8` after the night's run, the checkout is no longer at `origin/main`, and the script refuses as criterion 4 says.
   - test: `.venv/bin/python -I -B tests --level contract tests/contract/test_release_script.py::test_full_run_green_skips_the_full_run_only_for_head` in `tests/contract/test_release_script.py`
6. After the push, the script takes the four steps that publish the release, in this order.
   1. When `lem use` says that this Mac runs `main`, it runs `lem use main`; when it says `release`, it skips that step and says so.
   2. It edits `Formula/lem.rb` of `pySilver/homebrew-tap`: the `url` of the archive of `v0.4.33`, `version "0.4.33"`, the `sha256` of that archive as GitHub serves it, and the release commit in the `build-commit` line and in the formula's test; it commits `lem 0.4.33` there and pushes the tap's `main`.
   3. It makes the GitHub release `v0.4.33`, titled `Lem 0.4.33`, whose body is the short changelog of criterion 7.
   4. It runs `gh workflow run pages.yml --ref main`.
   5. The script does not look at the published site: its last line names the look at a page the release changed as still owed, which a release by hand takes in the session that ran the script, and which the night's release leaves to the owner.
   - test: `.venv/bin/python -I -B tests --level contract tests/contract/test_release_script.py::test_after_the_push_the_script_publishes_the_release_in_its_order` in `tests/contract/test_release_script.py`
7. The short changelog lists each subject of the commits since the last tag once, as `git log` prints it (its `feat(board):` prefix too), with no hash and no `chore(release)` commit, under a heading for each type named as the commits name it (`feat`, `fix`, `perf`, `refactor`, `docs`, `test`, `chore` and each other type the subjects use), and `other` for a subject with no type: between `v0.4.31` and `v0.4.32` it holds a group `feat` of 7 subjects, `fix` of 10, `perf` of 7, `docs` of 1, `test` of 1 and `chore` of 1.
   - no test: the short changelog is the body of a GitHub release for a person; it pushes nothing, writes over nothing of the developer's, and no release before reads it, so it reaches no topic and not the two-release rule
8. A red step after the push says that the release is out, what is still owed, and that the owner finishes it by hand: when the tap's push fails, the script prints `Lem 0.4.33 is pushed; red at: the tap's formula`, the last lines of that step, each step that did not run with its command, and that the tag says 0.4.33 while the tap's formula still says 0.4.32; it removes its clone of the tap with the commit it did not push, undoes nothing else, and exits 1.
   - test: `.venv/bin/python -I -B tests --level contract tests/contract/test_release_script.py::test_a_red_after_the_push_undoes_nothing_and_names_what_is_owed` in `tests/contract/test_release_script.py`
9. `AGENTS.md` ("A release" and the rule of a maintainer's session with nobody at the terminal), `docs/free-hour.md` and `docs/rulings/rulings.md` say that a release of Lem is made nightly and by hand with `scripts/release.py`, and that the night's release is the one push a night makes: its push of `main` and the tag, with the push of the tap's formula, the GitHub release and the start of the site's build that come with it; the free hour still pushes nothing.
   - no test: a change of documents only; it reaches the topic of the owner's rulings by his own word of 2026-12-13, and whether a sentence says his ruling is a read of the review, which no test can make; the form of the rulings' list is held by tests/unit/guides/test_rulings.py on the base

## How it works

```mermaid
flowchart TD
  A["scripts/release.py starts"] --> B{"On main, clean, at origin/main?"}
  B -->|"no"| R["Refused: nothing changes"]
  B -->|"yes"| C{"A new commit since the last tag?"}
  C -->|"no"| N["No release, exit 0"]
  C -->|"yes"| D["Full run, version, uv sync, move_before, release level, commit, tag"]
  D --> E{"Every step green, and origin takes the push?"}
  E -->|"no"| U["Red: files, main, tags and the .venv as they were, origin unchanged"]
  E -->|"yes"| F["lem use main, the tap, the GitHub release, the site"]
  F --> G{"Every step green?"}
  G -->|"no"| O["Pushed, red at a step: the owner finishes the steps it names by hand"]
  G -->|"yes"| H["Lem 0.4.33 is released: the look at the site is still owed"]
```

## Tasks

1. **The script up to the push** (`scripts/release.py`, new): the start checks of criterion 4
   after a `git fetch origin main --tags` (a staged change counts as uncommitted, and `main`
   ahead of `origin/main` refuses as well as behind: the developer persona's third read); the count of commits since the last tag with the
   `chore(release)` ones left out (criterion 3); the full run `.venv/bin/python -I -B tests
   --level full`, or its skip by `--full-run-green` (criterion 5); the next patch number of the
   last tag; the version in the three files and the marketplace `ref`; `uv sync --locked`;
   `.venv/bin/python -I -B tests/unit/store/move_before.py PREVIOUS`; `.venv/bin/python -I -B
   tests --level release`; the commit, the tag and `git push --atomic origin main vNUMBER`
   (criterion 1, up to its step 4). Each step is one named entry, run in order, its output kept,
   and its line printed with a flush as it ends, as `tests/__main__.py` flushes each level's line,
   so a child killed at a time limit has given its lines so far (decision 19, question 7);
   the first red stops the run, prints `red at: NAME` and the output's last lines, and exits 1
   (criterion 2). Before the push, and at a push that origin refuses, a red moves the checkout
   back, and moves back only what the script made (question 3 of the plan talk): a file the
   script wrote goes back to its bytes before the script only while it still holds the bytes the
   script wrote, and one that changed since is left as it is and named in the red's lines; `main`
   is reset to the commit it started on only while `HEAD` is the release commit the script made,
   else the red names `HEAD` and resets nothing; the local tag is deleted only while it names
   that release commit; and `uv sync --locked` runs again once the files are back, so the `.venv`
   says the old version. It never pushes to undo, and it touches no untracked file. The start
   checks of criterion 4 make the start clean; the byte and commit checks keep an edit or a
   commit that came during the run. After the full run, before the version is written, and again
   before `move_before.py`, a change in a tracked file the script did not write is red, so an
   edit nobody committed goes into no release commit and is not written over (review 1,
   must-fix 1). One window stays (decision 17, question 3): an edit of
   `tests/unit/store/before.py` saved while `move_before.py` waits for its child is lost by
   `move_before.py` itself, as in a release by hand today; the release stays in the checkout that
   criteria 1, 2 and 4 name.
   **The commit that passed the full run is the commit that is released** (question 2): the
   script keeps the commit it started on, and after the full run, before the commit and before
   the push it checks that `HEAD` is the branch `main` (`git symbolic-ref`) and still that commit
   (then the release commit on it); a `HEAD` that moved, as the board server's `lem land merged`
   moves the main checkout after a merge (`src/lem/app/landing/merged.py:followed`), or a switch
   to another branch at the same commit, whose release commit `git push --atomic origin main
   vNUMBER` would leave off origin's `main` while it pushes the tag (decision 16), is red at
   `main moved during the release`, with the restore above.
   **The last release is origin's** (question 8): the last tag is the greatest `vX.Y.Z` that
   `git ls-remote --tags origin` lists, never a local tag alone; a local tag of the new number
   that origin does not hold refuses the start, with `git tag -d vNUMBER` as its fix.
   **A push whose answer is lost** (question 5): when `git push --atomic` exits non-zero, the
   script reads origin with `git ls-remote origin refs/heads/main refs/tags/vNUMBER`. When both
   name the release commit, the push went through: the release is pushed, and the script goes
   on to the steps after the push. When neither does, origin refused it: the restore above. When
   `ls-remote` fails too, or origin holds one ref and not the other, the script restores nothing,
   prints `red at: the push; origin's state is unknown` with the two refs to look at, and exits 1.
   **The repository is named, never taken from the environment** (question 4): each git and gh
   call runs with an environment that has no `GIT_DIR`, `GIT_WORK_TREE`, `GIT_COMMON_DIR`,
   `GIT_INDEX_FILE`, `GH_REPO` and `GH_HOST`, as `src/lem/adapters/forge_gh_shell.py:cleaned` and
   `tests/unit/store/move_before.py:git` drop them, and each gh call names its repository:
   `gh release create` and `gh workflow run` with `--repo pySilver/lem`, and `gh repo clone` by
   its positional argument `pySilver/homebrew-tap`, since it takes no `--repo` (decision 14).
   The no-release line says `no release: no new commit since vPREVIOUS`
   (criterion 3); `--full-run-green` takes a short or a full hash and compares what it names with
   `HEAD` (criterion 5).
   Each command runs in the checkout that holds the script (`Path(__file__).parents[1]`), with
   the checkout's own `.venv`, so a test can copy the script into a throwaway repository with
   stubs. Serves criteria 1 to 5. Tests after, because the shape of the steps decides how a test
   puts its stubs in. Files: `scripts/release.py`.
2. **The steps after the push** (`scripts/release.py`): `lem use`, read as JSON (`result.runs`),
   then `lem use main` when it says `main`; the tap's formula in a temporary clone of
   `pySilver/homebrew-tap` made with `gh repo clone`, edited by a pure function of the formula's
   text, the version, the `sha256` and the commit, committed and pushed, the clone removed at the
   end, green or red; the `sha256` of
   `https://github.com/pySilver/lem/archive/refs/tags/vNUMBER.tar.gz` as GitHub serves it after the
   push; `gh release create vNUMBER --title "Lem NUMBER" --notes-file FILE`, its body from a pure
   function of the commit subjects since the last tag (criterion 7); `gh workflow run pages.yml
   --ref main`. The last line names the places that say the new version and the look at the
   published site as still owed (criteria 1 and 6). A red here prints that the release is pushed,
   `red at: NAME`, the step's last lines, each step that did not run with its command, that the
   owner finishes by hand, and the tag's version against the version the tap's formula still
   says; at a red of the tap it also prints the `sha256` and the release commit it computed, so
   the owner can make the formula's edit by hand (the gap both experts named on criterion 8,
   decision 9); it removes its clone of the tap and undoes nothing else (criterion 8).
   **Each owed command is whole at any red** (question 9): the changelog's file is written before
   the push, as `lem-release-vNUMBER-notes.md` in the system's temporary folder (decision 24), kept after a red and removed after a green
   release, so the owed `gh release create` names a file that is there. The formula's version is
   the one the script read in its clone of the tap; a red before the clone says `the tap's
   formula: not read`, never a guessed version. A `sha256` not yet computed is given as its
   command, `curl -fsSL -o FILE URL && shasum -a 256 FILE`, which gives no digest when the
   download fails (decision 20). **A tap push whose answer is lost** (question 5):
   when the push of the tap exits non-zero, the script reads the tap's `main` with
   `git ls-remote`; when it names the script's commit, the tap step is green; when it names
   another commit, the red says the version read in the clone; when the read-back fails too, the
   red says that the tap's state is unknown, with the read-back command to run, and no version as
   the tap's (decision 18).
   The
   changelog's groups come in a fixed order, `feat`, `fix`, `perf`, `refactor`, `docs`, `test`,
   `chore`, then each other type by name, then `other`, and a group with no subject is left out
   (criterion 7). The builder shows the two pure
   functions on the real data of `v0.4.31..v0.4.32` and of the tap's formula of `v0.4.32` in its
   report, and pushes nothing. Serves criteria 1 (its step 5), 6, 7 and 8. Tests after, the same
   way as task 1. Files: `scripts/release.py`. The shared rule with task 1: one list of named
   steps, one `red at:` form, and the pushed release named on each red after the push.
3. **Documentation, by the writer.** `AGENTS.md`, "A release": the steps 1 to 4 and the site are
   now one command, `.venv/bin/python -I -B scripts/release.py`, made by hand on the owner's word
   or by the night's job after a green full run with new merges, and the text says what the
   script does at a red (criteria 2 and 8) and with no merge (criterion 3), and keeps the facts
   of each step the script takes (which files the version is in, `move_before.py`'s number, the
   tap's fields, and the look at a changed page of the published site: a release by hand takes
   it in the session that ran the script, and the night's release leaves it to the owner, as the
   script's last line says). Its first
   sentence, "made by hand on the owner's word; no merge makes one", is false: a release is made
   nightly and by hand. `AGENTS.md`, the rule "A maintainer's session with nobody at the terminal
   reads `docs/free-hour.md` first ... never pushes": the night's release job is a script, no
   session, and its release is the one push a night makes: its push of `main` and the tag, with
   the push of the tap's formula, the GitHub release and the start of the site's build that come
   with it. `docs/free-hour.md`, "Why the hour makes no branch": "A release is one push of a
   commit and its tag, on the owner's word" becomes nightly and by hand, said the same way; the
   hour still makes none, and its rule "never push" stays.
   `docs/rulings/rulings.md`: a new bullet under "The lessons, the correction queue, the naps, the
   night and the free hour", the rule in bold in one sentence, his words "we can release nightly
   and by hand. If nightly turns out to be unstable we will revert the process to manual", and
   (2026-12-13); its rule names "the night of Lem's own repository", the words of the night bullet
   beside it, since the list's other night bullets speak of any repository, where a night opens
   a pull request (decision 11). The bullet "A release publishes the site" takes the night's
   case: the night's release starts the build, and its look waits for the owner.
   `AGENTS.md`, "Layout": one line for `scripts/`. Two more texts say "by hand" (question 10):
   `docs/main.md` ("Lem's maintainer makes each release by hand") says nightly and by hand, and,
   as a page of the docs, is looked at on the built site at the widths of `AGENTS.md`; the
   comment of `.github/workflows/pages.yml` ("Started by hand only") names the release script
   as its other start. Serves criterion 9.

## Decisions

- **A script of this repository, no command of Lem.** The ask names `scripts/release.py`; the
  ruling "Release, last-tag and the review of another person's pull request leave the core"
  (`docs/rulings/history.md`) keeps a release out of Lem's stages and commands, and a script of
  the maintainer is neither.
- **The night hands over its full run.** The night's job runs the full level already, and the
  script's own full run would repeat it; `--full-run-green COMMIT` skips it only for that exact
  commit, and the start check of criterion 4 refuses a checkout that moved since. The option is
  for the night's job; the script's `--help` says so. By hand it is the owner's own word that a
  full run was green, and the script cannot check a run it did not make (the developer persona's
  second read asked for it).
- **Every commit counts, a `docs` commit too.** The ask's "no merge since the last tag" counts
  the work since the tag, and a `docs` commit changes the site and the plugin's skill texts that
  a release carries; the only commit left out is `chore(release)`.
- **The night's result reaches the owner through the job.** The script prints its lines to
  standard output; the night's job sends its last lines to the owner's Inbox on every exit of the
  script, green (the release, with the look at the site still owed) and red, as it does for the
  full run (question 7). The report gives the job's change, in as few lines as it needs:
  - before its full run, the job fetches `origin main` with `--prune --prune-tags --tags
    --force` (decision 15: `--prune-tags` acts only with `--prune`, git-fetch(1)), so its
    clone holds origin's tags and no tag a killed run left (question 6: today its clone's newest
    tag is `v0.4.3`, and its full run of 2026-12-13 was red at the cases that read `v0.4.30` and
    `v0.4.31`, `~/.cache/lem-full-on-main/last-run.log`);
  - it puts its clone on `main` at the tip it tested (`git checkout --force -B main TIP`), since
    the script runs only on `main`;
  - after a green full run, it runs the script with `--full-run-green TIP` and a time limit of
    its own of 90 minutes, not the 1200 seconds of the job's `run`: the six fast levels alone
    took 1329 seconds in that log (the sum of their times, not a release's measurement);
  - it writes `last-green` for the full run as today, and the script's red is in the Inbox
    message; the next night with no new tip does nothing, and the owner finishes by hand;
  - a `--dry` run of the job runs no script: today only its `send` reads `--dry`, so its new
    call of the script would make a real release in a dry run (raised after the plan talk's
    list, not argued).
- **One last line.** The script's last line names the release, the steps it took, the places
  that say the new version and the look at the site still owed, in that order (criteria 1 and 6;
  the developer persona's second read asked which came last).
- **The script moves back what it did, and only that** (criterion 2). It starts only on a clean
  `main` at `origin/main`, and its restore checks each file's bytes and the commit at `HEAD`
  before it moves them (task 1), so an edit or a commit that came during the run stays.
- **No resume after the push.** A red after the push names each owed step with its command; a
  second run then finds no new commit since the new tag and makes no release, so the owed steps
  are taken by hand, as the red's lines say. A resume option would be a second path for a rare red: unpriced, left out.
- **No `brew upgrade`.** The ask names the formula's edit, not the install; the board's Update
  button is a task of its own. The last line names the places that say the new version and no
  claim of what `brew upgrade` gives, since Homebrew reads a tap again only once each 24 hours by
  default (`man brew`, `HOMEBREW_AUTO_UPDATE_SECS`; decision 10).
- **The tap in a temporary clone.** Homebrew's own tap folder stays as Homebrew keeps it; the
  clone goes at the step's end.
- **The night's clone is on a detached `HEAD`.** The job checks out `origin/main` detached; the
  job's change in the report puts the clone on `main` at that commit before it runs the script,
  so the script keeps one rule: on `main`.

## What it will not verify

- A real release: no task pushes `main`, a tag or the tap. The tests run the script in a
  throwaway repository with a bare origin and stubs for `uv`, `gh`, `lem` and the test entry; the
  steps after the push are checked by the builder's look at their pure functions on real data.
- The look at the published site, which a script cannot make: the script names it as owed.

## Plan talk

Who argued the plan: the reviewer, Codex, GPT 6.3 Astra at high (its pane's status line; the
seat `codex/gpt-6.3-astra:high` of `.lem/settings.toml`), the one reviewer that sat; the
defender, Claude Code, Opus 5.5 at high (its pane's status line). Six turns. The reviewer's
say-back agreed with the criteria and the code: no question 1.

The list, as the reviewer gave it:

2. **The commit that passed the full run is not tied to the push** (task 1): the board server's
   `lem land merged` fast-forwards the main checkout (`src/lem/app/landing/merged.py:followed`).
   Repaired in 73c05705d (HEAD checked after the full run, before the commit and before the
   push). Held: another branch at the same commit passes the check, and `git push --atomic origin
   main vNUMBER` then pushes the tag at the release commit and leaves `main`. Held a second time:
   a design choice. Kept: the HEAD-commit checks of task 1, a layer over the owner's checkout that
   criteria 1, 2 and 4 fix. Reversed: the checks also take the branch (`main`), and the push names
   the release commit. The ladder decides it (`stages/plan.md`, step 5).
3. **The restore can throw away an edit of the owner's** (task 1, "The script moves back what it
   did"). Repaired in 73c05705d (a file goes back only while it holds the script's bytes; `main`
   reset only while HEAD is the release commit). Refuted on hold by the text ("its bytes before
   the script" are those the script found). Held a second time: an edit of
   `tests/unit/store/before.py` saved while `move_before.py:move` waits for its child (read at
   its line 99, written at its line 131) is lost. A design choice; the ladder decides it.
4. **The repository taken from the environment** (`GH_REPO`, `GIT_DIR`; tasks 1 and 2).
   Repaired in 73c05705d (cleaned environment, `--repo` on each gh call). Held: task 1 asks
   `--repo` of the tap's clone too, and `gh repo clone --repo` is an unknown flag. Refuted on
   hold (task 2 names the clone with the repository as its argument). Held a second time: the two
   lines of the plan conflict. A design choice; the ladder decides it.
5. **A push whose answer is lost** (the chart, task 1, task 2). Repaired in 73c05705d (a read-back
   with `git ls-remote`). The read-back of Lem's push is accepted by the reviewer. Held: the tap
   takes the commit, its reply and its read-back both fail, and the red says the clone's old
   version as the tap's. The chart part refuted (it is the criteria's summary). Held a second
   time for the tap: a design choice, a layer over criterion 2; the ladder decides it.
6. **The night's clone has no tags** (Decisions, the job's change). Repaired in 73c05705d (the
   job fetches with `--tags --prune-tags --force`). Held: `--prune-tags` acts only with
   `--prune` (git-fetch(1)), so a killed run's local tag survives and refuses the next start. Not
   refuted: a design choice; the ladder decides it.
7. **The night's result may not reach the owner** (Decisions, the job's change). Repaired in
   73c05705d (a 90-minute limit, the last lines sent on every exit). Held: a timeout after the
   push may leave no lines. Refuted on hold (the job reads `late.stdout`). Held a second time:
   with no flush, `late.stdout` is `None` (the reviewer's run); task 1 promises no flush of each
   step's line, as `tests/__main__.py` flushes each level's. A design choice, a layer over the
   job's time limit; the ladder decides it.
8. **The last tag may be a local one** (task 1). Repaired in 73c05705d: origin's greatest
   `vX.Y.Z`, and a local tag of the new number refuses the start. Closed, at the cause; settled
   by the two, not checked by the review.
9. **An owed command may be incomplete after a red** (task 2). Repaired in 73c05705d (the notes
   file before the push, the formula's version as read, the `sha256` as its command). Held:
   `curl -sL URL | shasum -a 256` gives the digest of an error page. Not refuted: a design
   choice, a layer over criterion 8; the ladder decides it.
10. **Two more texts say "by hand"** (task 3): `docs/main.md:38` and the comment of
    `.github/workflows/pages.yml`. Repaired in 73c05705d. Closed, at the cause; settled by the
    two, not checked by the review.

The ladder after the talk (`stages/plan.md`, step 5) settled each design choice at its first
level, the question gate, and the plan takes each pick (`lem decisions list`):

- question 2, decision 16, checkable: the reversed side, the checks also take the branch
  `main` (a probe: the push of `main` and the tag from another branch at the start commit
  exited 0 with origin's `main` left behind and the tag on the release commit);
- question 3, decision 17, cheap: the kept side, with the window inside `move_before.py`'s run
  named in task 1 (a release by hand today has the same window);
- question 4, decision 14, checkable: the reversed side, `--repo` for `gh release create` and
  `gh workflow run`, the positional argument for `gh repo clone` (`gh repo clone --help`);
- question 5, decision 18, checkable: the reversed side, the tap's state is unknown when its
  push and its read-back both fail (the plan's own "never a guessed version");
- question 6, decision 15, checkable: the reversed side, `--prune --prune-tags --tags --force`
  (git-fetch(1));
- question 7, decision 19, checkable: the reversed side, each step's line flushed as it ends (a
  probe: a plain `print` left `late.stdout` `None` at a timeout, a flushed one did not);
- question 9, decision 20, checkable: neither drafted side; the judge's third option, `curl
  -fsSL -o FILE URL && shasum -a 256 FILE` (a probe: both piped forms printed the digest of
  empty input after a failed download, with exit 0).

Each mechanism a repair added, with the decision it sits on and the reviewer's word:

- the HEAD checks (question 2): on the run in the owner's checkout, which criteria 1, 2 and 4
  fix; a layer over that decision, with its cite;
- the byte and commit checks of the restore (question 3): on "The script moves back what it
  did" (criterion 2); at the cause;
- the cleaned environment and `--repo` (question 4): at the cause;
- the read-back of a push (question 5): on criterion 2's rollback at a refused push; a layer
  over that decision, with its cite;
- the job's fetch of tags (question 6): on "The night's result reaches the owner through the
  job"; at the cause;
- the job's limit and its message on every exit (question 7): on the job's time limit in
  `lem-full-on-main.py:run`; a layer over that existing code;
- origin's greatest tag (question 8): on `AGENTS.md`, "A release", step 2; at the cause;
- the notes file before the push and the said values (question 9): on criterion 8; a layer
  over that criterion.

Raised, not argued: `lem-full-on-main.py:send` alone reads `--dry`, so the job's new call of
the script after a green full run can make a real release in a `--dry` run of the job
(the job's change in Decisions).

Refused as unpriced: none.

What changed in the plan, by question and by task: task 1 took the questions 2, 3, 4, 5 and 8
(the HEAD checks, the restore of only what the script made, the named repository, the
read-back of the push, origin's greatest tag); task 2 took 5 and 9 (the tap's read-back, the
notes file before the push, the values said or given as commands); task 3 took 10
(`docs/main.md`, `pages.yml`); Decisions took 3, 6 and 7 ("The script moves back what it did",
"The night's result reaches the owner through the job" with the job's change, the night's
clone on `main`).
