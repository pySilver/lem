# The criteria and their grilling read well in the owner's Inbox

careful: yes, because the criteria message is where the owner gives his yes, in reach of the topic "A decision that is the owner's is taken without him": task 1 changes what stands above Lem's one question and what file goes beside it, task 2 decides which criteria may reach him, and task 3 says how the session reads a note on the attached file.

## Acceptance criteria

Size: full, because the Inbox message of the criteria, its attachment, a check of the criteria file and the reading of the owner's reply change together, and the reply is where he gives his yes.

1. The Inbox message of criteria that wait for the owner's yes holds every line of `criteria.md` as Markdown that Plannotator draws, with no code fence around the text and no cut.
   1. A task's `criteria.md` has 65 lines, a `mermaid` chart under `## How it works` and `## The load` at the end.
   2. Lem sends the criteria question to the owner's Inbox.
   3. The message holds all 65 lines, headings and lists draw as such, and the chart comes as a `mermaid` block that Plannotator draws as a diagram.
   4. The load shows once, where `criteria.md` has it, and no line says that the rest is on a tab.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/addons/outside/test_inbox_criteria.py` in `tests/unit/addons/outside/test_inbox_criteria.py`
2. A line of the criteria or of the grilling whose first text after any spaces is `:::` reaches the message changed so that it opens no Plannotator block, and every other line reaches it as it is: in criteria with the indented example line `:::question` in criterion 3's case, the message shows that line as text, holds one question card only, Lem's "Approve the criteria of SLUG?", and the line `Recommended: yes` stays as `criteria.md` has it.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/addons/outside/test_inbox_criteria.py` in `tests/unit/addons/outside/test_inbox_criteria.py`
3. Lem refuses criteria with a code fence that Plannotator would read as open, when the session's command takes `criteria.md` and before they reach the owner, and a task approved before is not stopped by it: `criteria.md` with a line ```` ```python ```` at line 14 and no closing fence gets the refusal `open-fence`, which names line 14; so does a ```` ``` ```` line inside a closed `~~~` fence when Plannotator reads it as open; the same file with the fence closed goes on.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/criteria/test_inbox_fences.py` in `tests/unit/criteria/test_inbox_fences.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/criteria/test_change.py` in `tests/unit/criteria/test_change.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/task/test_queue.py` in `tests/unit/task/test_queue.py`
4. The grilling's findings reach the Inbox as Markdown under Lem's own lines, and the pull request keeps them as plain text.
   1. Fable (1) writes the one-line obstacle "Criterion 1, at `src/lem/addons/inbox/payload.py`: the **open fence** eats the question, see [the help](https://plannotator.ai)".
   2. The Inbox message shows "Fable (1) read the criteria against the code: 1 obstacle." and below it Fable's line drawn as Markdown: `payload.py` as code, "open fence" in bold, the link as a link.
   3. The agents' brief tells them that the Inbox draws their words as Markdown.
   4. The pull request of the task shows the same findings in a plain text block, as today.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/criteria/test_grilling.py` in `tests/unit/criteria/test_grilling.py`
5. The criteria message attaches `criteria.md` of the task's folder, and the attachment adds no question card: with the indented line `:::question` in `criteria.md`, the owner's reply answers only Lem's one question, and a note on line 14 of the attachment names line 14 of `criteria.md`.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/addons/outside/test_inbox_criteria.py` in `tests/unit/addons/outside/test_inbox_criteria.py`
6. A note the owner puts on a line of the attached `criteria.md` is his note on the criteria, as if he typed it in the task's session, and never his yes, also when the same reply writes "Yes".
   1. The owner opens a task's criteria on his phone, writes "Yes" and puts the note "also cover empty rows" on criterion 2 of the attached file.
   2. The task's session records his No with that note, writes criterion 2 again, and asks him again.
   3. A note that changes no criterion ("why 60?") gets its answer in the thread, and the same criteria go to him again for his yes.
   4. On the fast track, his note is his change of the one criterion: it goes into `criteria.md`, and he is asked again.
   5. A note on the file of a question that no longer waits is only his words, and changes nothing.
   ```mermaid
   flowchart TD
     A["The owner's reply to the criteria question"] --> B{"Has it a note on a line of criteria.md?"}
     B -->|"no, and it says Yes"| C["The criteria are approved"]
     B -->|"yes, and the note changes a criterion"| D["His No is recorded, the criteria change, he is asked again"]
     B -->|"yes, and the note changes no criterion"| E["The note gets its answer, the same criteria go to him again"]
   ```
   - no test: the rule is sentences of the stage and harness files the session reads, and no code sees his reply: `skills/lem/stages/interview.md` step 6, "His note on the attached file" (cases 1 to 3); `skills/lem/stages/new.md`, "The fast track", step 1 (case 4); `skills/lem/harness/claude-code/ask-owner.md`, "His note on the attached criteria" (cases 1 and 5)

## How Plannotator reads the message

The facts the plan rests on, read in the strings of the installed Plannotator 0.29.17 binary
(`plannotator --version`; the source path markers below are the bundle's own), 2026-12-03:

- A block opens on a line whose trimmed text matches `^:::\s*NAME\s*$`, at any indent, for any
  name (`packages/core/question-block.ts`, `DIRECTIVE_OPEN_RE`). Only `question`,
  `question-multi` and `question-text` make a card, but any other name still opens a block that
  runs to the next bare `:::` line, so a `:::note` line of the criteria would close on Lem's own
  `:::` and swallow Lem's question. A bare `:::` line outside a block does nothing.
- A Markdown attachment is read for question blocks too (`packages/shared/inbox/attachment-questions.ts`,
  `readInboxAttachmentQuestions`; the binary's changelog: "Inbox: :::question blocks inside
  Markdown attachments are not answerable", fixed in 0.28.58). A `:::question` block in an
  attached `criteria.md` is a second card the owner can answer.
- Fences: a trimmed line that starts with three backticks opens a fence, at any indent; the fence
  closes at the first later line that matches `^\s*` followed by at least as many backticks, with
  any text after them; one that never closes runs to the end of the text, Lem's question too. A
  `~~~` line is no fence at all (`codeFenceCloseIndex`). The server's reader and the client's
  renderer agree on this.
- Display math (`walkTopLevelLines` with `scanDisplayMath`): a trimmed line that starts with `$$`
  or `\[` opens math, which closes on the same line or on a later one before a blank line. When
  text follows the close on its line, the walk reads that text again as a line of its own: after
  `$$x$$ ```python` a fence opens, and after `$$x$$ :::note` a block opens. Math with no close
  before a blank line is no math, and its line is read as any other.
- Outside a block, `- [ ]`, `Recommended:`, `Stopped:` and `Holds up:` lines make no card: they
  are read only inside a question block.
- A note on an attached file comes back in the reply under the file's path alone, "one section
  per file and version" (`qyt`, and the reply's text "The following feedback is on the files you
  attached"): the reply does not say which message the file was attached to.
- A `mermaid` fence draws as a diagram, an `html` fence as a live page in a sandbox, local
  pictures show, and raw HTML is cleaned and drawn.

## How it holds the load

No load: one message for one task's criteria, of tens of lines, sent once for each question. The
change line by line and the fence scan are one pass over those lines, and the attached copy is
one file write of the same size at each send.

## Tasks

1. **The Inbox message of the criteria: the text as Markdown, the grilling as Markdown, the
   attached copy** (criteria 1, 2, 4, 5).
   - `src/lem/addons/inbox/criteria.py`: one function that changes each line whose trimmed text
     starts with `:::` by a backslash before its first colon (`\:::question`), at the line's own
     indent, and leaves every other line as it is (decision 2). `shown` gives the whole text of
     `criteria.md` through that function: no fence, no cut, no `MAX_LINES`, no load part before
     it (the load stands once, where the file has it), no line about the Criteria tab.
     The text comes from one read of the file with no strip (question 6): `read_document`
     strips both ends, so `criteria_of` reads the file itself, and the message and the copy take
     the same lines, a blank first line too. A file of blank lines only gives no text, as today.
     `grilled_of` gives Lem's lines (`told.checks`) as today, then the agents' words as
     Markdown built from the grilling record (`told.grilling`), through the same line change:
     for each agent with words, a line with its name, number and seat, then one list item for
     each obstacle (``Criterion 1, at `PLACE`: MEANS``, as `grill_block.touched` names it, the
     place in a code span that Lem writes: the record keeps the place with no backticks,
     `grill_form.place_of`, and `grill_form.AT` lets no backtick into it, question 7), each
     guess (`Guess: ...`) and its failure (`Failed: ...`). `grill_block.block_of` stays as it is
     for the pull request and the page at the Mac.
   - The attached copy: at each send of a criteria question, write that same text through the
     same line change into `inbox/QID/criteria.md` of the task's folder, the same number of
     lines in the same order, and attach that path (decision 1). QID is the last part, after its
     last colon, of the id of the criteria question that the message asks
     (`model/owner/hold_question.active`, topic `criterion`: `model/criteria/waits.py` gives each
     ask a new id, `criterion:SLUG:20261203T222726Z-3` gives `20261203T222726Z-3`), so that a
     note names the question it was put on (question 1, decision 5 of the log). A first wait
     (`lem task read SLUG --wait criteria` or `--wait interview`) records no question: its QID is
     that of the question its answer records, `waits.question` at the hold's start (review 1,
     finding 1). A `criteria.md` that does not read gives no copy and no attachment, as today it
     gives no text; a task whose criteria wait for nothing gives the text and no copy.
   - `lem task show SLUG` prints the same QID as a new key, `criteria_question`, beside its other
     keys (`src/lem/app/tasks/listing.py`, `Row` and `shown`), null when the criteria wait for
     nothing, so that the session compares a note's path with it (task 3).
   - `src/lem/addons/inbox/prepare.py` and `src/lem/addons/inbox/payload.py`: the copy in
     `Material` and in the message's attachments for a criteria wait with a session; the module
     docstrings and the `Material` docstring say what is true now (the criteria's own Markdown
     stands in the message, each `:::` line changed, and Lem's check of open fences, task 2,
     keeps Lem's question a card).
   - Docstrings made false: `src/lem/model/criteria/literal.py` (the criteria in the Inbox no
     longer take it), `src/lem/model/criteria/grill_block.py` (the pull request and the page take
     the block; the Inbox draws the words as Markdown), `src/lem/model/criteria/grill_form.py`
     near line 19 and `src/lem/records/grilling.py` near line 7 where they say "never as
     Markdown".
   - Tests: `tests/unit/addons/outside/test_inbox_criteria.py` (the cases of today's fence, cut
     and load-first become the cases of criteria 1, 2 and 5: 65 lines with a `mermaid` chart and
     `## The load` give every line in order with no fence around them; an indented `:::question`
     line and a `:::note` line reach the message as `\:::...` at the same indent, `- [ ] Drop the
     column` and `Recommended: yes` stay as they are, and the body has exactly one line that
     opens a block, Lem's `:::question-text`; the attachment is `inbox/QID/criteria.md`, QID
     the open criteria question's, its lines equal the file's line for line but the changed ones,
     and line 14 is line 14, also in a file whose first line is blank; the same text asked again
     after `--unchanged`, and criteria whose load alone changed, give a second path beside the
     first). A case of `lem task show` gives `criteria_question` while the criteria wait and null
     after the approval.
     `tests/unit/criteria/test_grilling.py`: the shared assert at about lines 219-227 splits in
     two: the pull request keeps the `text` block as today, and the Inbox gets criterion 4's
     obstacle as Markdown under "Fable (1) read the criteria against the code: 1 obstacle." with
     the place `src/lem/addons/inbox/payload.py:98`, kept with no backticks, in a code span, and
     the bold and the link of its `means` as written.
2. **Lem refuses criteria that Plannotator would read with an open fence, where the session's
   command takes `criteria.md`** (criterion 3).
   - A new module in `src/lem/model/criteria/` (for example `inbox_fences.py`) with the walk of
     "How Plannotator reads the message", line by line as `walkTopLevelLines` reads them:
     backtick fences only, a trimmed line that starts with three backticks opens, a line of `^\s*`
     and at least as many backticks closes, `~~~` is no fence; display math that starts with `$$`
     or `\[` and closes before a blank line is passed over, and the text after its close is read
     again as a line (question 4); a line whose trimmed text starts with `:::` is passed over, as
     task 1 changes it. It refuses a fence that never closes with the code `open-fence`, a `why`
     that names the line number and the line, and a `fix` (close it, or put a sample that holds
     fences in a longer fence). It refuses a block that opens in the text after a math close with
     the code `open-block`, a `why` that names the line, and a `fix` (put the `:::` text on a line
     of its own), since task 1 leaves that line as it is and the block would run over Lem's
     closing `:::` (question 3). `src/lem/model/criteria/fences.py` stays as it is: the landing
     and the readers of the plan keep their own rule.
   - The commands that take `criteria.md` before it reaches the owner run it: `lem criteria grill
     SLUG start` (`src/lem/app/criteria/grill_start.py`, before anything is written, and also when
     no seat starts), `lem criteria change SLUG --file FILE` (`src/lem/app/criteria/change.py`, on
     the new text, before the record or the file is written), and `lem task read SLUG ... --wait
     criteria` when the task's folder has `criteria.md` (`src/lem/app/tasks/shape.py` or where the
     read's wait is written; the fast track's criterion for a request someone else wrote and a
     lead's doubt reach the owner this way). No other reader runs it: not `texts.sheet_at`, not
     `lem criteria approve`, `record`, `red`, `show`, `grilled`, the landing or the Inbox, so a
     task approved before is not stopped (decision 3).
   - The spaces of a line are those of JavaScript's `trim()`, a byte order mark too (review 1,
     finding 3). The walk does not model an HTML block, which Plannotator passes over
     (`htmlBlockEndAt`) before it looks for a fence; see "What it will not verify".
   - Tests in `tests/unit/criteria/`: the scan on its own (```` ```python ```` at line 14 with no
     close names line 14; `~~~` / ```` ``` ```` / `~~~` is open; the same with a closing ```` ``` ````
     goes on; a ```` ```` ```` fence that holds ```` ``` ```` lines and closes goes on; a fence
     indented under a list item counts; `$$x$$ ```python` at line 14 with no close names line 14;
     `$$` / `x` / `$$ ```python` with no close is open; `$$x$$ :::note` is refused as
     `open-block`; an indented `:::question` line and `$$x$$` alone go on), then one case for each of the three commands that
     refuses such a file and writes nothing, and one that `lem criteria approve` of an approved
     task's file with such a fence is not refused by it.
3. **The texts: the agents' brief, the interview, the fast track, the reading of his reply, the
   phone page** (criteria 4 and 6). It changes no code.
   - `skills/lem/prompts/grilling.md`, lines 59-60: Lem shows their words to the owner's Inbox
     as Markdown, and to the pull request and the page at the Mac as plain text.
   - `skills/lem/stages/interview.md`, step 6: the grilling sentence ("as plain text and never as
     Markdown; his Inbox's question of the criteria carries the same parts") says the page keeps
     plain text and the Inbox draws the words as Markdown; and the rule of criterion 6 for the
     standard track: a note on a line of the attached `criteria.md` is his note on the criteria,
     taken as his typed note (a change is his No first, `lem criteria change SLUG --typed`, then
     the change and the page again; a note that changes no criterion gets its answer and
     `--unchanged`), and never his yes, also beside a "Yes" in the same reply.
   - `skills/lem/stages/new.md`, the fast track's wait for his yes: his note on the attached file
     is his change of the one criterion, written into `criteria.md` in his words, and the read
     with `--wait criteria` is given again.
   - `skills/lem/harness/claude-code/ask-owner.md`, "His reply": his notes on an attached file
     come in the reply under the file's path, one section for each file and version, and the
     path names no message. A note on `inbox/QID/criteria.md` whose QID is the
     `criteria_question` that `lem task show SLUG` prints is his note on the criteria, taken by
     the stage's rule above; a note on a copy of another QID, or one that comes when
     `criteria_question` is null, is only his words, answered in the thread (question 1,
     decision 5 of the log). Such a note takes the place of his answer to the criteria question
     only: whatever that answer says ("Yes" too), and also when the reply has none, the note is
     his note on the criteria and never his yes; step 2 still takes each other answer of the
     same reply by the question it names, and the paragraph of a reply that answers no question
     takes it only when it has no such note either (question 2, decision 6 of the log). When the
     criteria's page is up at the Mac, the session closes it first (`lem ask close PAGEID`), and
     the close's result decides, as for a card: `answered` with `from` other than `lem` is his
     answer at the Mac, which came first and stands, and the note is then only his words;
     `closed` lets the note act, and the stage asks again with a new page, since a session shows
     one page (question 5, decision 4 of the log).
   - `docs/phone.md`, the criteria bullet near line 55: the whole text as Markdown with its
     charts, `criteria.md` attached for notes on its lines, the agents' words drawn as Markdown;
     no 60-line cut.
   - `docs/plans/2026-12-03-lem-on-plannotator.md` already says at line 157 that step 3 keeps
     the criteria as Markdown: leave it unless the change makes a sentence there false.

Tasks 1, 2 and 3 touch no common file and run at one time, in the one worktree.

## Decisions of the plan

1. **The attachment is a copy of `criteria.md` with the `:::` lines changed, at
   `inbox/QID/criteria.md` of the task's folder, QID the criteria question the message asks.**
   It assumes that Plannotator reads question blocks out of an attached Markdown file, which the
   binary shows (above); the owner's direction says "if it does, Lem attaches a copy of
   `criteria.md` with the `:::` lines changed as in the message, line for line". The copy has the
   name `criteria.md`, so his note names that file, and the same lines, so line 14 is line 14.
   A note comes back under the file's path alone, so the path names the question: each ask of
   the criteria is a new question with a new id (`model/criteria/waits.py`), and a note on the
   copy of a question that no longer waits has another QID, which criterion 6's last case reads
   as words only. The plan talk's repair named the copy by the criteria's digest, which held
   (question 1); the ladder's gate took the question's id instead (decision 5 of the log).
   Undo: attach `criteria.md` itself.
2. **A `:::` line changes by one backslash before its first colon.** CommonMark reads `\:` as a
   colon, so the line draws as written, and Plannotator's opener tests the trimmed line against
   `^:::`, which `\:::` does not match. Every such line changes, a bare `:::` and one inside a
   fence too, as criterion 2 says; inside a code fence the backslash shows, which is the price of
   that rule. Undo: the one function.
3. **The open-fence check follows Plannotator's reading and runs in the three commands that put
   criteria before the owner.** It assumes that those are the only ways in: the interview's first
   command after `criteria.md` is the grilling's start, a change of his note goes through `lem
   criteria change --file`, and a lead's doubt and the fast track's criterion for someone else's
   request wait through `lem task read --wait criteria` (`stages/interview.md`, steps 4-6;
   `stages/plan.md`, step 1; `stages/new.md`, "The fast track"). Its walk follows Plannotator's,
   display math too (questions 3 and 4); it refuses a block in the text after a math close,
   which the line change of decision 2 leaves as it is: none of the 65 `criteria.md` files of
   this repository's state folder has `$$` (`grep -l`, 2026-12-03), so the refusal costs a task
   nothing today. Undo: the three calls.
4. **Not added: a closing fence that the message adds after criteria still open.** It would guard
   a task whose criteria were written before this release and wait now; today none waits (the
   open tasks are this one and plannotator-port, past its criteria, `lem task list`,
   2026-12-03), and the refusal holds every new one. Recorded as unpriced.
5. **Not added: a guard of an HTML block in the criteria.** The owner's direction: "A link, a
   local picture or HTML in an agent's line draws as Plannotator draws it: only `:::` lines
   change."

## What it will not verify

- How the owner's phone draws a real message: no test sends to his Inbox. The facts of "How
  Plannotator reads the message" rest on the strings of the 0.29.17 binary, and a later
  Plannotator may read otherwise.
- Criterion 6 is held by the texts of task 3 and the session that reads them; no code sees his
  reply.
- The walk of task 2 does not model an HTML block. Next to a `<section>` or a `<details>` block,
  it can refuse a fence that the Inbox reads closed, or pass one that the Inbox reads open
  (review 1, finding 4: none of the 96 `criteria.md` files of this repository's state folder held
  an HTML block line, 2026-12-04).

## Plan talk

Who argued the plan:

- the reviewer: Codex, GPT 6.2 Sol at high effort, as its pane's status line showed (seat
  `codex/gpt-6.2-sol:high` of `.lem/settings.toml`); another model family than the defender;
- the defender: Claude Code, Opus 5.5 at high effort, as its pane's status line showed.

The list, as the reviewer gave it, and how each question ended:

1. **Which wait owns a note on the attached file** (task 3, criterion 6.5; decision 1). A design
   choice. The repair (c8e7ec595) put the copy at `inbox/MARK/criteria.md`, MARK the digest of
   `lem criteria digest --file`. The reviewer held it: `digest.of_texts` takes the size and the
   criteria only (`src/lem/model/criteria/digest.py`), so a change of the load or of the layout
   keeps MARK and moves the lines, and `lem criteria change --unchanged` gives the same text a
   new wait (`src/lem/app/criteria/typed.py:asking`). The defender confirmed it and gave no
   refutation. Step 5 of `stages/plan.md`: the gate, `checkable` by criterion 6, case 5, took a third option its judge named, the copy at `inbox/QID/criteria.md`, QID the id of the criteria question of that send (decision 5 of the log).
2. **Which reply rule comes first, the note or the answers** (task 3, criteria 6.1 to 6.3). A
   design choice. The repair (c8e7ec595) put the note rule before step 1 of "His reply". The
   reviewer held it: the repair's text takes every answer of a reply with a note away from step
   2, while one reply can answer several messages (`plannotator inbox --help`). The defender
   confirmed it and gave no refutation. Step 5 of `stages/plan.md`: the gate, `checkable` by criterion 6, case 1, and the Inbox ruling of "The board and the pages for him", took a third option its judge named: the note takes the place of the criteria question's answer only, and step 2 takes the reply's other answers (decision 6 of the log).
3. **A `:::NAME` after a display-math close** (decision 2, criterion 2). Settled, with a repair
   (c8e7ec595): task 2's walk refuses it as `open-block`, since the line change cannot take that
   line (criterion 2: "every other line reaches it as it is"); Plannotator reads the text after
   the close again (`walkTopLevelLines`). Settled by the two, not checked by the review.
4. **A fence after a display-math close** (decision 3, criterion 3). Settled, with a repair
   (c8e7ec595): task 2's walk follows `walkTopLevelLines` and `scanDisplayMath`, so `$$x$$
   ```python` with no close is `open-fence` at its line. Settled by the two, not checked by the
   review.
5. **When the page at the Mac closes** (task 3, the standard track asks again). A design
   choice. The repair (c8e7ec595) closed the page before the act on the note. The reviewer held
   it: `lem ask close` returns the first result (`src/lem/cli/ask/close.py:close`), and a Yes at
   the Mac that came first can lose to the note when the text does not read that result. The
   defender confirmed it and gave no refutation. Step 5 of `stages/plan.md`: the gate, `checkable` (`lem ask` gives `busy` while a page is up, and "His reply" already says that the close's result decides), kept the close before the act, with its result read (decision 4 of the log).
6. **The strip of the read** (task 1, criteria 1 and 5). Settled, with a repair (c8e7ec595): one
   read with no strip feeds the message and the copy. Settled by the two, not checked by the
   review.
7. **The place's code span** (task 1, criterion 4). Settled, with a repair (c8e7ec595): Lem writes
   the place in a code span; `grill_form.AT` lets no backtick into a place. Settled by the two,
   not checked by the review.

Each mechanism a repair added:

- `open-block` in task 2's walk (question 3): a layer over decision 2, which rests on criterion
  2's words "every other line reaches it as it is"; the reviewer: "closed, layer over decision 2".
- the display-math walk of task 2 (question 4): the reviewer: "closed, at the cause".

Raised, not argued:

- Task 2's walk can refuse a backtick line inside a closed `<section>` in a `~~~` example under
  `## How it works`: Lem's criteria reader skips the tilde block, and Plannotator 0.29.17 skips
  the closed section (`htmlBlockEndAt`), but the walk reads the backticks as an open fence
  (task 2, the walk of `inbox_fences.py`).

Refused as unpriced: none in the talk.

What changed in the plan, by question and by task:

- Task 1: one read with no strip (6); the place in a code span (7); the copy at
  `inbox/QID/criteria.md` and the key `criteria_question` of `lem task show` (1, decision 5); the tests for each.
- Task 2: the walk of display math, `open-fence` after a math close (4), `open-block` (3); the
  tests for each.
- Task 3: "His reply" takes a rule for a note on the attached copy that takes the place of the criteria question's answer only (2, decision 6), and
  closes the page at the Mac before the act, its result read (5, decision 4).
- "How Plannotator reads the message": display math, and how a note on a file comes back.
- Decisions 1 and 3: the copy's path and the walk.
