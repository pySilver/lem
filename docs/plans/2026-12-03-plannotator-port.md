# The Plannotator port

careful: yes, because of the owner's topic "A developer's typed messages leave the machine without
his yes": the port is the one place that starts every Plannotator page of Lem, and Plannotator
shares a page through its paste service unless `PLANNOTATOR_SHARE=disabled` is set, so a defect in
task 1 sends the owner's typed answers off the machine once steps 3 to 5 of
`docs/plans/2026-12-03-lem-on-plannotator.md` use it.

Step 2 of `docs/plans/2026-12-03-lem-on-plannotator.md`. The facts of Plannotator 0.29.17 that this
plan rests on (its commands, its output, its page endpoints, its environment) are in the task
directory's `plannotator-surface.md`, read from the tag `v0.29.17` of its source and from runs of
the installed program on 2026-12-03.

## Acceptance criteria

Size: full, because the port adds an adapter with its records, a contract suite, a browser case and doctor rows.

1. `lem doctor` says Plannotator is required, and the row fails when the program is missing or
   older than the release Lem was tested with.
   1. On a Mac with no `plannotator`, the row fails and names the command that installs it.
   2. With `plannotator 0.29.3`, the row fails and names 0.29.17 and the command that updates it.
   3. With `plannotator 0.29.17` or a newer release, such as 0.30.0, the row passes.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/settings/doctor/test_plannotator.py` in `tests/unit/settings/doctor/test_plannotator.py`, `tests/unit/settings/doctor/stage.py`, `tests/unit/plannotator/stand_in.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/guides/test_install.py` in `tests/unit/guides/test_install.py`
2. `lem doctor` says whether the Plannotator Inbox runs and whether its Board is on, each in its own
   row that says in one line what the Inbox or the Board is, with the fix when it fails.
   1. The owner's Inbox runs, and its Board is on: both rows pass.
   2. He turns the Board off in Plannotator's settings: the Board row fails and says how to turn it
      on.
   3. He stops the Inbox: the Inbox row fails and names the command that starts it.
   4. With the Inbox stopped, the Board row says that the Inbox does not run and points to the
      Inbox row, and names no fix of its own.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/settings/doctor/test_plannotator.py` in `tests/unit/settings/doctor/test_plannotator.py`, `tests/unit/settings/doctor/stage.py`, `tests/unit/plannotator/stand_in.py`
3. `lem doctor` finds the skill `plannotator-visual-explainer` only where Claude Code reads it, and
   says in one line why Lem uses it; `lem doctor` itself writes no file.
   1. On a Mac where the skill is only in `~/.agents/skills/`, the row says that Claude Code does
      not read it there, and its fix is a link in `~/.claude/skills/` to that folder, with the
      command that removes the link.
   2. On a Mac where the skill is in no folder, the row names the command that installs it.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/settings/doctor/test_explainer.py` in `tests/unit/settings/doctor/test_explainer.py`, `tests/unit/settings/doctor/stage.py`, `tests/unit/plannotator/stand_in.py`
4. Every Plannotator page Lem opens runs with sharing off and in local mode: with
   `PLANNOTATOR_REMOTE=1` and `PLANNOTATOR_SHARE=on` in the owner's shell, a question page starts
   with `PLANNOTATOR_SHARE=disabled` and with no `PLANNOTATOR_REMOTE=1`.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/plannotator/test_pages.py` in `tests/unit/plannotator/test_pages.py`, `tests/unit/plannotator/stand_in.py`
5. A page for a second Mac starts with `--tailscale`; a page for this Mac starts without it.
   1. A task runs on the Mac mini, and the owner answers at the MacBook.
   2. The page starts on the Mac mini with `--tailscale`, and opens at its address on the owner's
      tailnet.
   3. A task that runs on the MacBook, where he answers, starts its page without `--tailscale`.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/plannotator/test_pages.py` in `tests/unit/plannotator/test_pages.py`, `tests/unit/plannotator/stand_in.py`
6. Every document Lem writes for a page has a first heading of its own: a document whose first
   line is not a `# ` heading is refused before any page starts, as a fault of Lem that names the
   file; it is never a question to the owner and never a change to a file of his repository.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/plannotator/test_pages.py` in `tests/unit/plannotator/test_pages.py`, `tests/unit/plannotator/stand_in.py`
7. What Plannotator prints is read strictly, so a renamed or missing key fails loudly: when a
   release of Plannotator prints `"outcome":"approved"` in place of `"decision":"approved"`, the
   port fails with an error that names `decision`, and Lem never takes it as an empty answer.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/plannotator/test_records.py` in `tests/unit/plannotator/test_records.py`, `tests/unit/plannotator/stand_in.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/plannotator/test_pages.py` in `tests/unit/plannotator/test_pages.py`, `tests/unit/plannotator/stand_in.py`
   - test: `.venv/bin/python -I -B tests --level contract tests/contract/test_plannotator.py tests/contract/test_fakes.py` in `tests/contract/test_plannotator.py`, `tests/contract/test_fakes.py`, `tests/contract/suites/plannotator.py`, `tests/contract/plannotator_program.py`, `tests/unit/plannotator/stand_in.py`, `tests/unit/plannotator/test_records.py`
8. An answer the owner sends on a page comes back to Lem as a typed record.
   1. Lem opens a question page for `criteria.md`.
   2. The owner presses Approve: Lem reads "approved".
   3. On another page he writes a note and sends it: Lem reads "annotated" with his note.
   4. On another page he closes it: Lem reads "dismissed", which is neither his yes nor his no.
   5. On an interview page he picks option A and submits: Lem reads option A for that question.
   6. On a facts page he accepts one fact and edits another: Lem reads both, with the new text.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/plannotator/test_pages.py` in `tests/unit/plannotator/test_pages.py`, `tests/unit/plannotator/stand_in.py`
   - test: `.venv/bin/python -I -B tests --level contract tests/contract/test_plannotator.py tests/contract/test_fakes.py` in `tests/contract/test_plannotator.py`, `tests/contract/test_fakes.py`, `tests/contract/suites/plannotator.py`, `tests/contract/plannotator_program.py`, `tests/unit/plannotator/stand_in.py`, `tests/unit/plannotator/test_records.py`
9. A real Plannotator page works in a browser: the page shows a question with options A and B, a
   person picks B and sends, and Lem reads B in the answer.
   - test: `lem serial -- .venv/bin/python -I -B tests --level browser tests/browser/test_plannotator_page.py` in `tests/browser/test_plannotator_page.py`
10. The Inbox and the Board's cards go through the same port: a message to a task's thread gives
    Lem its message id and thread id, a card made for a task gives its id and column, and a call
    when no Inbox runs is a refusal that names the Inbox, never an empty receipt.
    - test: `.venv/bin/python -I -B tests --level unit tests/unit/plannotator/test_inbox.py` in `tests/unit/plannotator/test_inbox.py`, `tests/unit/plannotator/test_records.py`, `tests/unit/plannotator/stand_in.py`
    - test: `.venv/bin/python -I -B tests --level contract tests/contract/test_plannotator.py tests/contract/test_fakes.py` in `tests/contract/test_plannotator.py`, `tests/contract/test_fakes.py`, `tests/contract/suites/plannotator.py`, `tests/contract/plannotator_program.py`, `tests/unit/plannotator/stand_in.py`, `tests/unit/plannotator/test_records.py`
11. No question, card or page of Lem moves onto the port in this task: the owner's questions, Inbox
    messages and board pages work as they did before, and the rows of `lem doctor` are the one
    change he sees.
    - no test: the change keeps the behavior of Lem's questions, Inbox messages and board pages; the suite holds it

```mermaid
flowchart LR
  A["A step of Lem needs the owner"] --> B["The Plannotator port"]
  B --> C["A page: annotate, interview or facts"]
  B --> D["A message in the task's Inbox thread"]
  B --> E["The task's card on the Board"]
  C --> F["The answer, read as a strict record"]
  D --> F
  E --> F
  F -->|"a key is renamed or missing"| G["A loud failure that names the key"]
  F -->|"every key is there"| H["A typed record for Lem"]
```

## How it works

A page is one run of the `plannotator` program:

1. The port writes the document or the question bundle to a file of its own in the task's
   directory, checks its first heading (the document's first line, or the bundle's `title`), and starts `plannotator annotate FILE --gate --json` (or
   `plannotator setup-goal interview|facts FILE --json`) with its own environment: no
   `PLANNOTATOR_` variable of the shell but `PLANNOTATOR_DATA_DIR`, then
   `PLANNOTATOR_SHARE=disabled`, `PLANNOTATOR_REMOTE=0`, `PLANNOTATOR_TAILSCALE=0`,
   `PLANNOTATOR_BROWSER=none`, and a `PLANNOTATOR_READY_FILE` of its own.
2. Plannotator writes one JSON line to the ready file with the page's address. The port reads it as
   a strict record and gives the caller the address. Showing that address in an agterm overlay is
   the caller's work, in step 3 of the plan. When the program exits before that line, the open is
   a fault with its exit status and its standard error. When no line comes in 10 seconds while the
   program runs, the port stops the program (SIGTERM, then a wait for its exit) and the open is a
   fault that says so. An open never returns with a live program and no address.
3. The owner answers. Plannotator prints one JSON line and exits. The port reads it as a strict
   record: `approved`, `annotated` or `dismissed` for a page, `submitted` or `dismissed` for an
   interview or the facts.

```mermaid
sequenceDiagram
  participant Lem
  participant Port
  participant Plannotator
  participant Owner
  Lem->>Port: open a page for this file
  Port->>Plannotator: annotate FILE --gate --json, sharing off, local mode
  Plannotator-->>Port: the ready line with the address
  Port-->>Lem: the address
  Owner->>Plannotator: Approve, a note, or Close
  Plannotator-->>Port: one decision line, then exit
  Port-->>Lem: the decision as a typed record
```

## Tasks

1. **The port and its adapter.** Serves criteria 4, 5, 6, 7, 8, 10 and 11.
   - `src/lem/ports/plannotator.py`, and its records in the `plannotator_*.py` modules beside it: the `Plannotator` protocol and its records (msgspec, frozen,
     `kw_only`, the `Frozen` base of `lem.records.base`): the version; the Inbox's status and
     capabilities; a page's opening (its address) and its end (the decisions of `annotate` and of
     `setup-goal`, a tagged union on `decision`); the receipts of `send_message`, `read_thread` and
     the card operations `create`, `move`, `say` and `list`. Each record holds only the keys Lem
     reads, each one required where Plannotator always prints it, so a renamed key is a
     `msgspec.ValidationError` that names it. Keys Lem does not read are ignored, so that a key
     Plannotator adds in a release does not fail every page (decision 2). The port's message to a
     task's thread takes the thread's name as a required field, so no call of it can leave the
     thread out.
   - `src/lem/adapters/plannotator_*.py`, with `bind(place)` as every adapter: one module for the
     program's runs and the page environment, one for pages, one for the Inbox and cards through
     `plannotator inbox call` and `plannotator card ... --json`, as small as the gates need. A
     decode error becomes a fault with the key's name and the command that printed it. The
     reader decodes the whole standard output as one JSON document, since `inbox status --json`
     and `card ... --json` print indented JSON over several lines; only a page's decision is the
     last line of its output. The exit status is read per command: `inbox status --json` prints
     its report with exit 0 (running), 1 (stopped or never started) and 2 (not answering), and each
     is a status, not a failure (Plannotator's `apps/hook/server/inbox-command.ts`,
     `statusCommand`); for `inbox call` and `card`, exit 1 or 2 is a refusal with the `CODE:
     message` of standard error. Each Inbox
     or card call reads `plannotator inbox status --json` first, and refuses with a refusal that
     names the Inbox when it does not run, so that no call of Lem starts an Inbox the owner
     stopped (decision 1).
   - The page environment is one function of the environment the command started with: it removes
     every `PLANNOTATOR_` variable but `PLANNOTATOR_DATA_DIR`, then sets
     `PLANNOTATOR_SHARE=disabled`, `PLANNOTATOR_REMOTE=0`, `PLANNOTATOR_TAILSCALE=0`,
     `PLANNOTATOR_BROWSER=none` and the ready file (decision 10). `--tailscale` is a
     parameter of the open, for a page of a second Mac; the flag wins over
     `PLANNOTATOR_TAILSCALE=0` (Plannotator's `packages/shared/config.ts`,
     `resolveSessionTailscale`), and with no flag the `0` wins over the `tailscale` key of the
     owner's Plannotator settings. Plannotator 0.29.17 takes `--tailscale`
     only for `review` and `annotate` (its `apps/hook/server/index.ts`, `TAILSCALE_COMMANDS`;
     `setup-goal` exits 1 on it): the open of an interview or facts page for a second Mac is
     refused before the program starts, with a refusal that names that limit (decision 9).
   - The open's end when no address comes ("How it works", step 2): the program's exit before the
     ready line is a fault with its exit status and standard error (a start error such as "File
     not found" exits 1); a program that runs with no ready line after 10 seconds is stopped and
     the open is a fault. Plannotator swallows an error of the ready file's write when the file
     comes from `PLANNOTATOR_READY_FILE` and keeps the page open
     (`packages/server/shared-handlers.ts`, `handleServerReady`), and with
     `PLANNOTATOR_BROWSER=none` nothing else would ever end that page. The 10 seconds are an
     unmeasured estimate, the same wait as `RUN_WAIT` of `src/lem/cli/doctor/look.py`. Unit
     cases with a stand-in program: one that exits 1 at once, one that sleeps with no line.
   - The first heading: the first line of an annotate page's file is a `# ` heading, or the open
     is a fault of Lem that names the file's path, before the program starts; a blank first line
     is refused too, as criterion 6 says "first line". An interview or facts bundle is JSON, so its
     heading is its `title`: Lem's bundle record makes `title` a required string that is not
     empty after its spaces are trimmed, and an open with an empty one or one of spaces is the
     same fault (decision 4), since Plannotator trims the title and drops it when empty
     (`packages/core/goal-setup.ts:204` and `:219`). A unit case: a title of spaces gives the
     fault that names the file. Each page gets a file of
     its own, because Plannotator keys an annotate page's history by its path (decision 4).
   - `tests/fakes/plannotator.py`: a fake that keeps the pages, messages and cards it was given,
     and answers as the test says.
   - Unit cases in `tests/unit/addons/` or a new `tests/unit/plannotator/` folder: each record
     reads the outputs of `plannotator-surface.md`, `inbox status --json` in its indented form with
     exit 0, 1 and 2; each fails with the key's name when `decision`,
     `message_id` or `column` is renamed; the environment of criterion 4 from a shell with
     `PLANNOTATOR_REMOTE=1` and `PLANNOTATOR_SHARE=on`; a page for this Mac from a shell with
     `PLANNOTATOR_TAILSCALE=1` runs with `PLANNOTATOR_TAILSCALE=0`; `--tailscale` only for a second Mac; the
     refusal of an interview or facts page for a second Mac; the heading refusal.
   - `Ports` in `src/lem/app/wiring.py` does not change: no use case takes the port yet (decision
     3).
2. **The contract suite.** Serves criteria 7, 8 and 10.
   - `tests/contract/suites/plannotator.py`: what every `Plannotator` does, run on the fake and on
     the adapter with the installed program.
   - On the adapter: open an annotate page, then post to its own endpoints with `httpx` and no
     `Origin` header: `/api/approve` gives `approved`, `/api/feedback` with a note gives `annotated`
     with that note, `/api/exit` gives `dismissed`. Open an interview and a facts page and post to
     `/api/goal-setup/submit`: the port reads the answer and the facts.
   - `tests/conftest.py`: `CLEARED_PREFIXES` takes `PLANNOTATOR_`, so that no variable of the
     owner's Plannotator reaches a test: `PLANNOTATOR_PAIRING` routes `inbox call` and `card` to
     his paired Inbox before the data folder is read (Plannotator's
     `apps/hook/server/inbox-call-command.ts`, `runInboxCallCommand`, and `card-command.ts`,
     `runCardCommand`), and `PLANNOTATOR_SESSION_TAG` names his session. The isolation list is
     where the test entry keeps what a test must never inherit. Each run of the program in a test
     then has `PLANNOTATOR_DATA_DIR` in the test's temporary folder, `DO_NOT_TRACK=1` and
     `NO_ANON_PING=1`, so that no case reads or writes the owner's Plannotator. A change of
     `tests/conftest.py` runs every level at the landing, by the rule of `tests/levels.py`. Every page a case opens ends through its own endpoint or
     its process is stopped in the case's teardown.
   - The Inbox and the cards: a stand-in `plannotator` program on the case's `PATH` prints the
     receipts of `plannotator-surface.md`, and the real program with an empty data folder gives
     the refusal of criterion 10. The stand-in also writes each call it got (its arguments and
     the JSON body it read) to a file of the case, and the case reads that file: a message to a
     task's thread carries the thread's name in `thread` and never a message id there, and a
     reply carries `reply_to`. A fixed receipt alone would pass an adapter that drops the thread,
     while the real Inbox starts a new thread for it and refuses an id in `thread`
     (Plannotator's `packages/server/inbox-mcp.ts`, `SEND_ROUTING_FIELDS` and
     `refuseIdShapedThread`). A stand-in whose status says `stopped` gives the same refusal,
     and the case finds that no `inbox call` or `card` ran. No case sends to the owner's Inbox
     (decision 6).
   - When `plannotator` is not on the `PATH`, a case of the adapter fails, on every machine, with a
     line that names the install (decision 5). `.github/workflows/shadow-ci.yml` gets a step
     before "The landing level" that installs Plannotator 0.29.17 with its own install script
     (fetched to a file under `$RUNNER_TEMP` and run with `--version v0.29.17 --minimal`, since
     piped into bash under the runner's pipefail it failed the step with curl's 56 after the
     install; `--minimal` installs the program alone, with no
     skill, hook or setting of an agent) and puts its folder on the job's `PATH`, so that the runner
     runs the cases the Mac runs. `ci.yml` runs `gates` and `unit` only, which use the fake and
     stand-in programs, and needs no step.
3. **The browser case.** Serves criterion 9.
   - `tests/browser/test_plannotator_page.py`: the adapter opens a real annotate page for a document
     with one `:::question` block of options A and B; Playwright opens the address, picks B and
     sends; the port reads `annotated`, and the feedback's "Answers to your questions" part says
     B. Plannotator shows a first-visit quiz in a fresh browser; the case closes it as a person
     would, and says so in a comment.
   - It uses the browser level's fixtures (`tests/browser/conftest.py`); it adds no Chromium of its
     own. Its part of the browser level is the board's, by the rule of `tests/levels.py` for a case
     file that is not the site's.
4. **The rows of `lem doctor`.** Serves criteria 1, 2 and 3.
   - `src/lem/cli/doctor/`: the `plannotator` tool becomes required (the ruling "agterm, the
     mailbox chat, revmux and Plannotator, with its Inbox and its Board, are required",
     2026-12-03). Its row fails with the install command when the program is missing, and with
     the update command when `plannotator --version` is older than 0.29.17; 0.29.17 and every
     newer release pass (a compare of the numbers, never of the text).
   - A row for the Inbox from `plannotator inbox status --json`, and a row for the Board from
     `plannotator inbox capability`, each with one line of what the Inbox or the Board is (the
     Board is Plannotator's, not Lem's board). The Board row runs `inbox capability` only when
     the status says the Inbox runs, since that command starts a stopped Inbox (decision 1).
     With the Inbox stopped, the Board row says that the Inbox does not run, points to the Inbox
     row and names no fix of its own. The builder reads
     `plannotator inbox --help` for the command that starts the Inbox and the setting that turns
     the Board on, and writes each into its row's fix.
   - A row for `plannotator-visual-explainer` that looks only where Claude Code reads a skill:
     the `skills` folder of Claude Code's own folder as `claude_home` of
     `src/lem/adapters/claude_plugin.py` gives it (`CLAUDE_CONFIG_DIR` when set, else
     `~/.claude`), the repository's `.claude/skills`, and a plugin that carries it and that
     `plugins.reaching` and `plugins.enabled` of `src/lem/cli/doctor/` say this repository gets
     and turns on. It does not use `skill_row` of `src/lem/cli/doctor/skills.py`, whose `HOMES`
     read `~/.agents/skills` and whose `in_cache` finds a plugin that is off. With one line of why Lem uses it (the page for a merge that comes to the owner, step 5
     of the plan). Found only in `~/.agents/skills`: its fix is the `ln -s` line that links it
     into that `skills` folder of Claude Code's own folder, and the `rm` line that removes that
     link. A unit case for each place: `CLAUDE_CONFIG_DIR` set to another folder that holds the
     skill passes; a plugin that carries it and is off in `enabledPlugins` fails. Found nowhere: its fix
     is `npx skills add backnotprop/plannotator/apps/skills/extra --global` (Plannotator's install
     script names it), then the link when that command puts the skill in `~/.agents/skills`; the
     builder checks where it puts it from that tool's own help, without running the install. The
     row writes no file.
   - Each row reads through the adapter of task 1, bound to the `Look`'s environment and home, so
     that doctor and Lem read Plannotator's output with the same records. A refusal or a fault of
     the adapter (an output that does not decode, a program that does not answer in time) becomes
     that row's failure with the adapter's words in its detail, never an error that stops
     `lem doctor` before its other rows (`src/lem/cli/doctor/rows.py`, `guarded`, catches only a
     `Refusal`, so the row's own code turns a fault into its row).
   - The fix of each row names its commands. The skill row is recommended, not required, since only
     step 5 of the plan uses it (decision 7).
   - Unit cases with stand-in programs on the `Look`'s `PATH`, as the cases of
     `tests/unit/settings/doctor/test_tools.py` do.
5. **The documents.** `docs/install.md` names Plannotator as recommended for plans and code reviews
   and its Inbox as optional; the change makes Plannotator, its Inbox and its Board required, and
   adds the visual explainer and its install for Claude Code. In `docs/phone.md` only the word
   that called the Inbox optional changes, to required; the rest stays until step 3 of the plan,
   since the Inbox's role there does not change in this task. The minimum version goes into
   `docs/install.md` with its date.

## Decisions

1. **Plannotator's own program, not its HTTP endpoints, is the port's way in for pages, the Inbox
   and cards, and an Inbox or card call runs only after `plannotator inbox status --json` says the
   Inbox runs.** Its CLI checks the session and the project, and its output is the documented one.
   But `inbox call`, `card` and `inbox capability` start an Inbox that is turned on and stopped
   (Plannotator's `apps/hook/server/index.ts`, each branch's `ensureRunning`, and
   `inbox-command.ts`, `ensureInboxRunning`), and `inbox status` is the one of them that starts
   nothing (`statusCommand`). So the port reads the status first and refuses, naming the Inbox,
   when it does not run (criterion 10), as `src/lem/addons/inbox/door.py`, `status`, already does
   for Lem's HTTP path ("with no command that can start the Inbox"). The Inbox calls of
   `src/lem/addons/inbox` stay on their HTTP path and are not touched (criterion 11); step 3
   moves them.
2. **A record ignores keys it does not read.** A record that forbids unknown keys fails on every
   release of Plannotator that adds a key; a required key that is renamed or missing still fails
   loudly, which is what criterion 7 asks.
3. **No field in `Ports` yet.** Six places build `Ports`, four of them journeys. The field comes
   with the first use case that takes the port, in step 3.
4. **The first heading is kept, and each page also gets a file of its own.** The plan of 2026-12-03
   said Plannotator groups a document's versions by its first heading; the source shows that only
   the plan-review flow does so, and that an annotate page is keyed by its file's path. The rule
   costs one check, so it stays as the owner approved it, and the file of its own holds the history
   apart. A `setup-goal` bundle is a JSON object (`packages/core/goal-setup.ts`) and cannot open
   with `# `; the heading of its page is its `title`, which Plannotator takes as optional and Lem
   makes required, not empty after a trim (the gate's decision of question 7 of the plan talk).
5. **A missing `plannotator` fails a case everywhere, and Shadow CI installs it.** The ruling
   makes Plannotator required, and a skip on the owner's Mac would hide the night's check of a
   Plannotator update. A skip keyed on `CI` cannot work: Shadow CI runs the landing level with
   `env -u CI -u GITHUB_ACTIONS` (`.github/workflows/shadow-ci.yml`, "The landing level"), so
   the cases would fail on every pull request there. Shadow CI is a measure to read beside the
   Mac's run, so its runner gets Plannotator at the minimum version and runs the same cases.
6. **No test sends to the owner's live Inbox or Board.** The Inbox and the Board hold his real
   threads and cards. The Inbox and card calls are checked against a stand-in program with the
   receipts read from the source, and against the real program's refusal with no Inbox.
7. **The visual explainer's row is recommended.** Only step 5 of the plan uses the skill; a
   required row would fail `lem doctor` on the owner's Mac today, where the skill is in
   `~/.agents/skills` only.
8. **`PLANNOTATOR_REMOTE=0` is set, not only removed.** With no value, Plannotator takes remote
   mode from `SSH_TTY` or `SSH_CONNECTION`, so a page started over ssh would be remote.

9. **An interview or facts page for a second Mac is refused, not opened local.** Plannotator
   0.29.17 publishes only `review` and `annotate` sessions over the tailnet. A local `setup-goal`
   page on the Mac mini is out of the owner's reach at the MacBook, so it would wait for ever; a
   loud refusal keeps criterion 5 (every page that starts for a second Mac starts with
   `--tailscale`). Step 3 of the plan chooses what an interview on a second Mac uses (an annotate
   page with `:::question` blocks, or the Inbox).

10. **A page starts from no `PLANNOTATOR_` variable of the shell but the data folder.**
    Plannotator 0.29.17 reads about forty of them, and several move a page off this Mac or off
    its loopback port: `PLANNOTATOR_TAILSCALE` and the settings' `tailscale` key publish an
    annotate page on the tailnet with no flag, and `PLANNOTATOR_PORT`, `PLANNOTATOR_URL_HOST`,
    `PLANNOTATOR_PUBLIC_URL` and `PLANNOTATOR_ALLOWED_HOSTS` change where it answers. The page
    sets each value it needs, and `PLANNOTATOR_TAILSCALE=0` outranks the settings' key.
    `PLANNOTATOR_DATA_DIR` stays, so a page reads the same Plannotator settings as the owner's
    own pages.

## The bar

- tests/unit/settings/doctor/test_tools.py: `test_plannotator_is_optional_with_its_guide_and_the_version_found`
  and `test_without_plannotator_the_row_says_that_nothing_goes_to_the_inbox` are removed with
  what they tested, the optional tool row `tool_words.PLANNOTATOR`, which task 4 replaces by the
  required rows of `src/lem/cli/doctor/plannotator_rows.py` (the ruling of 2026-12-03). The new
  rows are held in `tests/unit/settings/doctor/test_plannotator.py`:
  `test_without_plannotator_its_row_fails_and_names_the_install` for the row of a Mac with no
  program (its need, its install line and its guide), and
  `test_the_tested_release_and_every_newer_one_pass` for the version found.

## What this task does not verify

- A page started with `--tailscale` on the Mac mini, and `PLANNOTATOR_REMOTE=0` together with
  `--tailscale`: the source allows both, and no case runs a second Mac.
- A live send to the Inbox and a live card through the port: decision 6.
- A goal-setup page whose tab closes without Close: the source says it waits for ever, and step 3
  owns how Lem ends a page.

## Plan talk

Who argued the plan:

- Reviewer: Codex, `gpt-6.2-sol` at `high` (its pane's status line: "GPT 6.2 Sol high"), the
  seat `codex/gpt-6.2-sol:high` from `.lem/settings.toml`. One reviewer sat. Another family than
  the defender's.
- Defender: Claude Code, Opus 5.5 at `high` (its pane's status line: "Opus 5.5 high").

Seven turns, ten questions in the reviewer's first list, none raised after it. Each fact the
reviewer named was checked against the source of Plannotator's tag `v0.29.17` (commit 8c3193a7)
and Lem's code before the answer.

The list, as the reviewer numbered it:

1. **How does an interview or facts page open on the second Mac?** Settled: Plannotator 0.29.17
   takes `--tailscale` only for `review` and `annotate` (`apps/hook/server/index.ts`,
   `TAILSCALE_COMMANDS`), so the port refuses an interview or facts page for a second Mac before
   the program starts (decision 9), and a question from a second Mac can use an annotate page in
   step 3. Settled by the two, not checked by the review.
2. **What stops a call from starting an Inbox that the owner stopped?** A design choice. The
   plan: an Inbox or card call runs only after `plannotator inbox status --json` says the Inbox
   runs (decision 1, citing criterion 10 and `src/lem/addons/inbox/door.py`, `status`); a stop in
   the moment between that status and the call lets `ensureInboxRunning` start the Inbox again.
   The reviewer: a call that cannot start the Inbox, as `src/lem/addons/inbox/client.py` sends
   over HTTP after its status read. The ladder took it: the gate judged it cheap (no call moves
   onto the port before step 3, which reopens this path), and the plan's position stands, the
   CLI after a status read. Decision 3 of the task's record, `--by gate`.
3. **What keeps a same-Mac page off the tailnet when the shell sets `PLANNOTATOR_TAILSCALE=1`?**
   Settled: the page starts from no `PLANNOTATOR_` variable but the data folder and sets
   `PLANNOTATOR_TAILSCALE=0`; the flag outranks it and it outranks the settings' key
   (`packages/shared/config.ts`, `resolveSessionTailscale`; decision 10). Settled by the two, not
   checked by the review.
4. **What keeps the real refusal case away from the owner's Inbox if the shell has
   `PLANNOTATOR_PAIRING`?** Settled: `CLEARED_PREFIXES` of `tests/conftest.py` takes
   `PLANNOTATOR_` (task 2). Settled by the two, not checked by the review.
5. **How does an open fail and release the program before it returns an address?** Settled: an
   exit before the ready line is a fault, no line in 10 seconds stops the program and faults, and
   "An open never returns with a live program and no address" covers a ready line that does not
   decode ("How it works", step 2; task 1). Settled by the two, not checked by the review.
6. **How does the reader tell a valid nonzero status from a failed command?** Settled: the whole
   output is one JSON document; `inbox status --json` exits 0, 1 and 2 with its report, each a
   status; for `inbox call` and `card` exit 1 or 2 is a refusal that keeps all of standard error;
   a doctor row turns a fault of the adapter into its own failure (tasks 1 and 4). Settled by the
   two, not checked by the review.
7. **Which input does the heading check read?** A design choice. The plan: an annotate file's
   first line is a `# ` heading, and a bundle's `title` is a required string that is not empty
   (task 1, decision 4). The reviewer: a title of spaces passes that check, and Plannotator trims
   it away (`packages/core/goal-setup.ts:204` and `:219`). The defender had no refutation. The
   ladder took it: the gate judged it checkable by criterion 6, and the reviewer's position is
   taken, a `title` that is not empty after a trim (task 1, decision 4). Decision 1 of the
   task's record, `--by gate`.
8. **How does a case know the GitHub runner of the landing level?** Settled: no skip anywhere,
   and Shadow CI installs Plannotator 0.29.17 before the landing level (decision 5, task 2).
   Settled by the two, not checked by the review.
9. **How does the visual-explainer row tell that Claude Code loads the skill?** A design choice.
   The plan: loose skills from `claude_home` (`CLAUDE_CONFIG_DIR` or `~/.claude`), plugins through
   `plugins.reaching` and `plugins.enabled`, which read `HOME/.claude` for every plugin row of
   `lem doctor` today; `CLAUDE_CONFIG_DIR` is not set on the owner's Mac. The reviewer: the new row
   checks the active configuration for both sources (`src/lem/adapters/claude_plugin.py`,
   `selected`). The ladder took it: the gate judged it cheap (a later fix changes the shared
   helpers and adds one unit case; nobody sees the gap meanwhile), and the plan's position
   stands. The judge noted that criterion 3's words lean to the reviewer's position for this row.
   Decision 2 of the task's record, `--by gate`.
10. **What makes the stand-in fail if the adapter sends to the wrong thread?** Settled: the
    stand-in writes each call it got, the case checks `thread` and `reply_to`, and the send record
    requires the thread's name (tasks 1 and 2). Settled by the two, not checked by the review.

The mechanisms the repairs added, with the reviewer's word:

- The status read before each Inbox or card call (question 2): a layer over decision 1, which
  cites criterion 10 and `door.py`, `status`. Open as a design choice.
- The 10-second limit and the stop of an open with no address (question 5): a layer over "How it
  works", step 2, which rests on Plannotator's ready file (`handleServerReady`). Closed.
- The Plannotator install step of Shadow CI (question 8): at the cause, decision 5 changed.
- The other repairs (questions 1, 3, 4, 6, 7, 9 and 10): at the cause.

No addition was refused as unpriced.

What changed in the plan:

- "How it works": step 1 (the page environment, the heading of a bundle), step 2 (an open with
  no address).
- Task 1: the refusal of a goal-setup page for a second Mac, the environment from no
  `PLANNOTATOR_` variable, the status read first, the whole-output reader and the exit codes, the
  end of an open with no address, the first line and the bundle's `title`, the required thread
  name; its unit cases.
- Task 2: `tests/conftest.py` clears `PLANNOTATOR_`; no CI skip and the Shadow CI install; the
  stand-in records each call; the stopped-Inbox case.
- Task 4: the Board probe only when the Inbox runs; a fault of the adapter is its row's failure;
  the skill row reads `claude_home` and the plugins that are on, with two more unit cases.
- Decisions 1, 4 and 5 changed; decisions 9 and 10 are new.
- After the talk, the ladder: question 7 changed task 1 and decision 4 (a bundle's `title` not empty after a trim); questions 2 and 9 left the plan as it was.
