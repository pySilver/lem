# The no-workspace refusal says the true reason and a step that works

careful: no, because the change is the words of one refusal and of one line for the owner: no choice of where a session opens, no record, no merge, no check and no question changes, and no topic of `flow.topics` is in reach (checked against each of the thirteen).

## Acceptance criteria

Size: full, because the change has three rules (the true reason, the step that works, and the line of a fault of agterm's command kept), and a plan never takes the fast track.

1. When sessions of a task are on record but agterm no longer has the workspace they ran in, the refusal to open a session says that this workspace is closed, and gives the step that works.
   1. Lem opened the sessions of task fix-login in an agterm workspace.
   2. The owner closes that workspace in agterm.
   3. From his Inbox, where no agterm session runs the command, Lem tries to open a session of fix-login.
   4. The refusal says that the agterm workspace where the sessions of fix-login ran is closed, and that this did not run in a session of agterm.
   5. Its fix says that the owner runs `lem session open fix-login` in a session of agterm whose folder is in this repository, and that the task's session then opens in the workspace of that session.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/sessions/test_acts.py` in `tests/unit/sessions/test_acts.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/owner/test_later_go_alone.py` in `tests/unit/owner/test_later_go_alone.py`
2. When no session of the task or of the repository is on record, the refusal keeps its reason of today and gives the same step as criterion 1: a repository with no session of Lem on record, asked from no agterm session, gets "no session of it or of this repository is on record, and this runs in no session of agterm", and a fix that says the owner runs `lem session open SLUG` in a session of agterm whose folder is in this repository.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/sessions/test_acts.py` in `tests/unit/sessions/test_acts.py`
3. When Lem refuses to open a session after the owner's "go alone", his line gives the refusal's step that works, and does not say that his same word again opens one.
   1. Task fix-login waits at its plan with no stop and no live session, and its agterm workspace is closed.
   2. From his Inbox the owner says "go alone" for fix-login.
   3. His line says that Lem could not open a session of fix-login, with the closed workspace as the reason.
   4. The same line says that the owner runs `lem session open fix-login` in a session of agterm whose folder is in this repository, and that the task's session opens in the workspace of that session; he makes no workspace again.
   5. He does so in a session of another workspace whose folder is the repository, and the task's session opens there and builds the task.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/owner/test_later_go_alone.py` in `tests/unit/owner/test_later_go_alone.py`
4. When agterm does not take the wake or the open (a fault of agterm's command, not a refusal of Lem) and Lem saw no live session of the task, his line still says that his same word again wakes or opens one: after "the open of fix-login printed no session id" the line keeps that sentence.
   - no test: the change keeps behavior; the suite holds it

## How it works

```mermaid
flowchart TD
  A["The owner says go alone, and Lem must open a session"] --> B{"Did agterm's command fail?"}
  B -->|"yes"| C["His line: his same word again wakes or opens one"]
  B -->|"no"| D{"Is a workspace on record that agterm still has?"}
  D -->|"yes"| E["The session opens there"]
  D -->|"no, one is on record but agterm lists no session in it"| F["The refusal: no session is open there, or that workspace is closed"]
  D -->|"no session on record at all"| G["The refusal: no session is on record"]
  F --> H["His line: the reason, and lem session open typed in an agterm session of the repository"]
  G --> H
```

## Tasks

1. **The refusal says the true reason, and the owner's line gives the step that works** (criteria 1 to 4). In `src/lem/app/sessions/placing.py`, `workspace_for` refuses with two reasons: when `repository_newest` is `None`, the why of today; otherwise a why that says no session is open in the agterm workspace where the sessions of SLUG ran, or that workspace is closed (agterm lists sessions, so an open workspace with no session looks the same as a closed one), and that this did not run in a session of agterm (never that the owner asked: the board server's wakes reach the same refusal with no act of his, `src/lem/board/duties/wakes.py`). The fix of both says that the owner runs `lem session open SLUG` in a session of agterm whose folder is in this repository, and that the task's session then opens in the workspace of that session: that is the one step that works with no caller, since a workspace he opens afresh has an id that no session on record names, `workspace_for` takes only a workspace on record or the caller's, and the command binds to the shell's folder (`src/lem/cli/place.py`, `folder`; decision 3). Decision 7 of the task's record took this text of the criteria. The module docstring stays true. In `src/lem/app/tasks/alone_wake.py`, `stranded` keeps the refusal's fix beside its why when the error is a `Refusal` (a new field of `Roused`, `None` for a fault of the terminal), and `alone_one.Went` carries it the same way (`src/lem/app/tasks/alone_one.py`, the two places that copy `roused.stranded`). In `src/lem/app/tasks/alone.py`, `STRANDED` ends with that fix when there is one, and with "the owner's same word again wakes or opens one" for a fault of agterm's command (`Unanswered`), as today, and for a refusal `Unlisted` (`src/lem/app/sessions/seen.py`: agterm gave no list of its sessions), whose own fix, "the owner runs this again", names a command he did not run; the line comes only when Lem saw no live session, as `stranded` gives it today (decision 2). The module docstrings of `alone.py` and `alone_wake.py` say the same. Neither result is a stored record: check that `Roused` and `Went` are not written to a task's record or its journal before adding the field, and if one is, add the key beside the old ones under the two-release rule (`AGENTS.md`). `skills/lem/stages/correct.md` quotes the line (its paragraph on a later "go alone"): make it say both endings, within its limit of 3467 words in `tests/unit/texts/word_limits.toml`, taking the words out of the same file. The branch removes the backlog item `docs/backlog/the-no-workspace-refusal-says-no-session-is-on-record-when-their-workspace-was-closed.md`, whose whole run these criteria cover. Tests: in `tests/unit/owner/test_later_go_alone.py`, the case `test_a_go_alone_with_no_workspace_to_open_in_ends_with_its_line_and_the_same_word_opens_it` asserts the closed-workspace why and the line that ends with the fix (criteria 1 and 3), and the case of the open the terminal does not take keeps its sentence (criterion 4); in `tests/unit/sessions/test_acts.py`, the case `test_a_new_session_goes_to_the_callers_workspace_before_the_after_tasks` or a case beside it asserts the why of a repository with no session on record (criterion 2) and the why of a task whose sessions' workspace agterm no longer lists (criterion 1). Run `.venv/bin/python -I -B tests --level unit tests/unit/owner tests/unit/sessions tests/unit/texts` and `.venv/bin/python -I -B tests --level gates`.

## Decisions

1. **The closed workspace is named by where the task's sessions ran, not by its id.** Lem keeps only agterm's id of a workspace (`src/lem/app/sessions/acts.py`, `Open.workspace`), and agterm shows the owner a workspace's name, so an id in his line tells him nothing. "Where the sessions of fix-login ran" tells him which one.
2. **The line ends with the refusal's fix for a refusal of the open, and with "the same word again" for a fault of the terminal or for no list of its sessions.** A refusal of the open comes again on the same facts, so the same word fails the same way. A fault (agterm gives no answer) may pass, and so may `Unlisted` (agterm gave no list of its sessions in its time: `src/lem/app/sessions/seen.py`), whose own fix, "the owner runs this again", names a command the owner did not run when he said a word in his Inbox. This covers every refusal that `waking.carried` or `waking.wake` can raise, not only `no-workspace`.
3. **The step that works is `lem session open SLUG` typed in a session of agterm whose folder is in the repository, not "open a workspace".** `workspace_for` chooses the workspace of the task's newest session, the caller's, a task it is queued after, or the repository's newest session, each only while agterm lists it. From the Inbox there is no caller, so a workspace opened afresh is none of these. Typed in an agterm session, the caller's workspace is taken, and the command finds the repository from the shell's folder (`src/lem/cli/place.py`, `folder`).

## What it will not verify

- A real close of an agterm workspace and a real "go alone" from the Inbox on a phone: no real case is on record (the ask), and the unit cases model agterm's list of sessions with the fake terminal.
- Whether agterm keeps a workspace's id when the owner opens a workspace of the same name again: decision 3 does not rest on it.
