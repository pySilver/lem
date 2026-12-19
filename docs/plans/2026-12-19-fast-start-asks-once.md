# The owner answers each question at the start of a task once

Status: Built in `145cf2f68` on `feat/first-answer` (PR 446). The task stopped at decision 17
on the plan in `7c256036a`. The maintainers chose A under the board delegation and built the
change on a separate branch. The owner gave no answer to that stop. Criterion 7 has the two
limits under “Two releases”. The example in criterion 1 uses a sample request.

careful: yes, because one answer of the owner now sets the place, the track and the first settings
of a task, and an Inbox reply on a group of settings proves each of them ("A decision that is the
owner's is taken without him, or one taken for him is missing from the pull request he reads"),
and the merge in his name now binds his reply to the review his question showed ("The landing lets
through a change that should not land: one a person should merge").

The request: task `fast-start-asks-once`, from the cases of PR 424 and PR 429.
Fable's dissent on the joined line is answered in the ask: the one answer counts only in the
session that holds the task. Astra's agent evidence on PR 429 and on two reviews of one commit was
an agent's reading on 1778fbffa, which no file of the task keeps; the plan talk read the code at
4eaccd435 in its place (decision 5).

## Acceptance criteria

Size: full, because the change joins two lines of the start of a task, adds a proof of a group of settings to the owner's Inbox reply, binds a merge reply to its review, and changes three stage texts.

1. When the owner's request says fast, Lem asks one line that names the fast track and asks where the work runs, here or in a new session, and his one answer sets both: no second line "Go?" follows.
   1. The owner types `/lem widen the notes column, fast task` in a session of no task.
   2. Lem asks "widen-notes-column: fast track, ordinary review. Reply here or new; add careful to change it." Here means this session; new means a new session of its own; ordinary review is the one review of the fast track, and careful adds the full review and leaves the merge to him.
   3. He answers "here". The task runs in this session, Lem finds one plain change that reaches nothing that must never go wrong, and the one builder starts with no line "Fast track. Go?".
   4. A request whose words do not say fast gets today's two lines: "Shape SLUG here or in a new session? (here/new)", then the fast track's line when Lem reads one plain change.
   - no test: loud: the owner reads the line, and a second line "Go?" after his answer shows in the terminal; the line's text is `shape_place`'s, which `tests/unit/sessions/test_shape_place.py` holds for today's line
2. His one answer sets the track only when this session runs the task; when the task runs in a new session, or the change turns out bigger than one plain change, that session tells him the track it read, and he answers it once.
   1. He answers "new" to the line of criterion 1. The session he typed in runs no task: it records only where the work runs.
   2. The new session asks "I read this as one plain change, not careful: the fast track. Go? (y / n / careful)", and his answer there sets the track.
   3. He answers "here", but Lem cannot confirm his answer in this session: the task opens in a new session, one line says so in plain words, and that session asks the fast track's line.
   4. He answers "here", and Lem finds that the change reaches something that must never go wrong, or is more than one plain change: his answer sets only where the work runs, and Lem's first line about the task names the track it chose, which he corrects there in his own words.
   - no test: the move to a new session is stage text (`stages/new.md`, "Open the task", steps 4 and 5, task 3), whose test is a real task; the refusal of his words from a session that does not hold the task is caught by test_an_interview_decision_logged_with_task_session_needs_the_session_of_its_task in `tests/unit/owner/test_owner_word_decisions_proof.py`, run with `.venv/bin/python -I -B tests --level unit tests/unit/owner/test_owner_word_decisions_proof.py`
3. If he adds "careful" to his one answer ("here careful"), Lem uses one builder and the full review, then opens a pull request that waits for his review and his merge, as his "careful" to the line "Go?" does today; on "new careful", the new session asks the line "Go?" as criterion 2 says.
   - no test: the stage text logs the same decision "whether the task is careful" with "careful until its merge" that the fast track's line logs today, and `marks.marked` sets the mark from it as today
4. On the standard track, the first page of the interview asks careful, the stop after the plan and the brainstorm as one question that shows Lem's pick for each, with what each option does and costs in plain words; one pick keeps all three, he can tick any he wants to change in the same answer, and Lem records each setting as his and asks nothing again.
   1. Lem's picks for an ask are: no full review, build with no stop after the plan, and the interview with no brainstorm first.
   2. The first page shows one question with those three picks, and the options Keep all three, Careful, Stop after the plan, Brainstorm first, with "Recommended: Keep all three".
   3. He picks Keep all three and sends. Lem records three decisions of his, each with that reply as its proof: not careful, build, interview.
   4. Had he picked only Careful, Lem records careful, build and interview.
   5. Had he picked Keep all three and Careful together, his Careful wins: Lem records careful, build and interview, and asks nothing again.
   6. A question on the thing, and the mockup question when a person sees the outcome, stay questions of their own on that page.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/owner/test_owner_word_decisions_proof.py` in `tests/unit/owner/test_owner_word_decisions_proof.py`
5. When the owner approves the merge of a pull request on Lem's question and its commit and review do not change, that approval still counts after the task's session restarts, so he is not asked again.
   1. Task T is proposed at commit `eea87ce16`, and Lem's merge question asks the owner on review A.
   2. He picks Merge in his Inbox at 10:04.
   3. At 10:57 the task's session runs out of room and starts over, or a new session takes the task.
   4. Lem merges `eea87ce16` on his 10:04 answer, and no second merge question goes to his Inbox.
   - no test: caught by test_a_bare_repair_asks_what_with_no_fix_and_starts_only_the_shown_fix_once in `tests/unit/landing/test_owner_repair_word.py`, run with `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_owner_repair_word.py`: the base (4eaccd435) keeps a sent merge question through a session change (`addons/inbox/rules.py`, `matches`), and that case replays a new session on the merge question's wait (`bare_on_a_shown_fix`). The break is `matches` without its merge clause; the tester confirms that the case fails on it, else this criterion gets its row in task 1's table.
6. His Merge counts only for the commit and the review it was asked on: an answer to an older question merges nothing, his thread says so, and the new question waits for him. Once Lem has accepted his Merge and started the merge, a later move of main does not undo it, as the owner's rule for a moved main says.
   1. The merge question asks on review A of commit `eea87ce16`.
   2. Main moves, and a new review B reads the same commit.
   3. He picks Merge on the question of A, before or after Lem replaces it with the question of B.
   4. Nothing merges; his thread says that his answer was for an older review, and the question of B waits for his answer.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_owner_word_proof.py` in `tests/unit/landing/test_owner_word_proof.py`
7. A task or an Inbox question that is open while the owner moves between Lem 0.4.35 and this release keeps working in both, with nothing to redo.
   - no test: the group of criterion 4 is a `question-multi` block, a form 0.4.35 reads, and criterion 6 compares the `review_digest` that the Inbox's entry already holds; the review checks the diff of `src/lem/records/` for a key that changed. What each release does with the other's open question is in "Two releases" under "How it works".

## How it works

The start of a request whose words say fast:

```mermaid
flowchart TD
  A["The owner types a request that says fast"] --> B["One line: fast track, ordinary review. Reply here or new; add careful"]
  B -->|"here or here careful"| C["This session holds the task and reads the request"]
  B -->|"new"| N["The place is recorded; the new session asks the fast line as today"]
  C --> D{"One plain change, no topic in reach?"}
  D -->|"yes"| E["His answer is logged as the track and careful, proven in this session"]
  D -->|"no"| F["The place only; the first line says the track Lem read"]
  E --> G["The one builder starts, with no line Go?"]
```

### Two releases

- No record, event or Inbox entry gets a key, and no key changes: the group is a `question-multi`
  block in an ask that 0.4.35 stores and reads; the merge check reads the `review_digest` that the
  Inbox's entry holds since 0.4.35; the joined line is a text of `lem session place`.
- A merge question kept through a session change is the base's rule (`rules.matches`, 4eaccd435),
  not this plan's: 0.4.35 replaces such a question on a session change with or without this
  change, and no change of this release reaches what 0.4.35 does with its own question.
Criterion 7 has two exceptions when a task crosses releases with a question open.

1. **Keep all three.** From the time Lem sends the group until it logs the last decision,
   0.4.35 can read the reply but can prove only a label the owner selected. It refuses to
   log an implied choice with `owner-word-reply`. Use the original reply on the new release.
   If the task must continue on 0.4.35, explain the refusal and ask only for the settings
   that still lack proof. Log the labels in lower case. On 0.4.35, “Careful” can log the
   decision without setting the mark. “careful” sets it. Each logged choice survives.
2. **Merge on a review with a proposed fix.** Lem on `main` stores the review with `offer`.
   The owner switches to 0.4.35. Its server reads past `offer` and sends a merge question
   with the digest of the shorter review. The owner picks Merge and switches back before
   the session uses the reply. The check under the merge lock sees the full review.
   Lem refuses the reply with `repair-older-offer` and asks again. The refusal says the
   review changed. Here only the reader changed. Accepting the shorter digest would
   also accept a change of fix the owner never saw.

## Rules and their places

**A reply of the owner proves only the question he answered, with the review that question
showed, and a sent question keeps its identity through a session change.** Search:
`merge_put`, `merge_asked`, `review_digest`, `repair_put`, `stop_put`, `breaker_put`, `OLDER`,
`elsewhere` and `older` in `src/lem`, `repair-older-offer` and "older review" in `skills/lem`, and
one layer up, their callers in `src/lem/cli/land/` and `src/lem/app/landing/`, and one layer down,
`matches` and `same` in `src/lem/addons/inbox/rules.py`, `review_of` in
`src/lem/addons/inbox/merges.py`, `wait_of` in `src/lem/addons/inbox/source.py` and `reply` in
`src/lem/addons/inbox/replies.py`.

- `src/lem/cli/land/merge.py`, the read of the merge's question (`asked_for.merge_put`): task 1,
  which takes `asked_for.merge_asked` in its place.
- `src/lem/app/landing/owner_proof.py` `proven` and `src/lem/app/landing/merge.py` `locked`, the
  check under the merge lock: task 1.
- `src/lem/app/owner/word_reply.py` `read`, which today gives `reply_older.older` to a Repair
  alone: task 1 gives it to a Merge too.
- `src/lem/app/owner/reply_older.py` `older` and `src/lem/app/landing/owner_offer.py` `older`, the
  refusals with the code `repair-older-offer`: task 1 reuses both for a Merge, with words that
  say nothing merged, and keeps the code.
- `src/lem/cli/land/repair.py` and `src/lem/app/landing/owner_offer.py` `offered`, the Repair, which
  already compares the review: no change, and task 1 reuses it.
- `skills/lem/stages/land-owner.md` (the line on `repair-older-offer`),
  `skills/lem/harness/claude-code/ask-owner.md` (`inbox-reply`, the line on `repair-older-offer`)
  and `skills/lem/harness/codex.md`, its `inbox-reply`: they say what to tell him for his Repair on an
  older review; task 1 says the same for his Merge.
- `src/lem/addons/inbox/rules.py` `matches`: since 4eaccd435 a session change alone replaces no
  review stop's question and no merge question; task 1 adds the breaker's question.
- `src/lem/addons/inbox/merges.py` `review_of`, `source.py` `wait_of` and `replies.py` `reply`:
  read only; no change.
- `src/lem/addons/inbox/asked_for.py` `stop_put`: a stop is asked once per round, which
  `matches` keeps through a session change; no change.

**One reply on the first settings group proves each of its settings, by the options Lem sent.**
Search: `choice`, `picks_of`, `note_proves`, `reads`, `answers` and `put_of` in `src/lem/app/owner/`,
`act_of` in `src/lem/app/decisions/owner_word.py`, `received` and `question_of` in
`src/lem/model/asks/made.py`, `opener` in `src/lem/model/asks/reading.py`, the `what` names
"whether the task is careful", "the stop after the plan" and "brainstorm first, or the interview"
in `src/lem` and `skills/lem`, and one layer up, `src/lem/cli/decisions/log.py` `replied`.

- `src/lem/app/owner/word_reply.py` `choice` and `answers`: task 2.
- `src/lem/app/owner/asked_reply.py` `bound` and `put_of`, and `src/lem/cli/decisions/log.py`
  `replied`, which pass `--chose` and no `--what` to the proof today: task 2.
- `src/lem/app/decisions/owner_word.py` `act_of`: task 2.
- `src/lem/model/asks/made.py` `question_of` and `received`, which keep each block's options and
  the Inbox's key of each block in the task's record: read only; no change.
- `src/lem/model/asks/reading.py` `opener`: read only; the group block opens as `:::question-multi`.
- `src/lem/model/decisions/marks.py` `marked`: task 2, the mark for a `chose` that starts with
  "careful" in any case (decision 15); `CAREFUL`: read only.
- `skills/lem/stages/interview.md`, step 2: task 2.
- `skills/lem/SKILL.md`, "His word carries its proof", which says that with `--reply` the
  `--chose` is the option he picked: task 2 adds the kept pick of the group.

**One answer to the joined line is his answer to the fast track's line.** Search: "Go? (y / n /
careful)", `ONE_LINE`, `answered` and `FAST_STEPS` in `src/lem` and `skills/lem`, "here or in a new
session" and `--why here` in `skills/lem`, and one layer up, `composed` in
`src/lem/model/task/first_line.py`.

- `src/lem/app/sessions/shape_place.py` and `src/lem/cli/session/place.py`: task 3.
- `skills/lem/stages/new.md`, "Open the task", steps 2, 4 and 5, and "The request", steps 1, 7
  and 8: task 3.
- `skills/lem/stages/start.md`, step 4: task 3.
- `src/lem/model/task/first_steps.py` `fast` and `waits_for_him`: task 3, a fast task with his
  careful mark on record says careful in its first line (decision 16); `answered` and
  `src/lem/model/task/first_line.py` `composed`: read only; the log comes before the read that
  composes the first line, so `answered` holds then.
- `skills/lem/prompts/session.md`, "A queued task": read only; a queued task's session finds his
  answer on record at `stages/start.md`, step 4.
- `docs/flow.md`, "The fast track", its flow picture and the picture's text: task 4.

## Tasks

1. A merge reply is bound to the review its question showed, and a breaker's question keeps its
   identity through a session change (criteria 5, 6, 7). `lem land merge --by owner --reply ID`
   takes the question and its `review_digest` from one Inbox entry (`asked_for.merge_asked`), and
   under the merge lock compares it with the review Lem shows now (`owner_offer.shown_read`), as
   `owner_offer.offered` does for a Repair. Two cases refuse with the code `repair-older-offer`,
   and nothing merges:
   - before the Inbox replaced the question of review A (its entry is still the one at the tip,
     and review B is the one that counts now): the digest differs, and the refusal is
     `owner_offer.older`, with words for a merge ("nothing merged"), which says that the question
     of the newer review goes to his thread;
   - after the Inbox replaced it with the question of review B: his reply sent its answer on
     another message of the thread (`reply_older.elsewhere`), and `word_reply.read` gives a Merge
     the refusal it gives a Repair today, `reply_older.older`, which names the message that waits
     now. On the base that reply is refused too, with `owner-word-reply`, whose words name no
     older review.

   `skills/lem/stages/land-owner.md`, `skills/lem/harness/claude-code/ask-owner.md` (`inbox-reply`)
   and `skills/lem/harness/codex.md` (`inbox-reply`) say for his Merge what they say for his Repair
   on `repair-older-offer`: tell him in his thread that his answer was for an older review, and
   what the refusal's fix says: before the replacement, that the question of the newer review comes
   to his thread (`owner_offer.older`, no link, since only the old question has a message then);
   after it, the link of the message that `reply_older.older` names. Then wait (decision 12). A Merge
   already on record (the standing path) and the server's merge for the merge agent keep their
   paths. `addons/inbox/rules.py` `matches` keeps a breaker's sent question through a session
   change alone, as it keeps a review stop's and a merge's since 4eaccd435: the four things of
   this addition are the failure (his reply on the breaker's question is refused after its
   session is compacted or replaced, and he answers again, the PR 429 case on a breaker), its
   input (a breaker waits for him while its task's session is replaced, with the Inbox up:
   `held.breaker_rows` keeps the key, `source.wait_of` changes the session, and `same` withdraws
   the question), that it is realistic here (a breaker waits for him for hours, and sessions are
   compacted and replaced while it waits), and what breaks with no change (his first answer to a
   breaker does not count, against part 3 of the ask). It sits on the rule of 4eaccd435, at the
   cause. No test for it: his reply on the old question is refused out loud with
   `owner-word-reply`.

   Files: `src/lem/cli/land/merge.py`, `src/lem/model/landing/merge_asked.py`,
   `src/lem/app/landing/owner_proof.py`, `src/lem/app/landing/merge.py`,
   `src/lem/app/landing/owner_offer.py`, `src/lem/app/owner/word_reply.py`,
   `src/lem/app/owner/reply_older.py`, `src/lem/addons/inbox/rules.py`, and the three texts above.
   Tests in `tests/unit/landing/test_owner_word_proof.py`, one table of reviews A and B on one
   commit: a reply to A before the Inbox replaced its question, and after it. The helpers
   `asked`, `answered` and `shown_digest` of `tests/unit/landing/test_owner_repair_word.py` show
   how a test writes the Inbox's entry with its review. Tests first: the row before the
   replacement fails on the base by a merge (`merge.py:58` takes the question by the tip alone),
   and the row after it fails on the base by its code (`owner-word-reply`, not
   `repair-older-offer`); a red row tells the builder what to make. Criterion 5 has no row: see
   its line.
2. One reply on the first settings group proves each of its settings, by the options Lem sent
   (criteria 4, 7). The group is one `question-multi` block of the interview's first ask. Its
   options are the change of each setting, the label of the other option of that setting (with
   Lem's pick "Not careful", the option "Careful"; with "Build", "Stop after the plan"; with
   "Interview", "Brainstorm first"), and the keep option, "Keep all three", which is its
   `Recommended:` line. When the record holds his careful word (`owner_careful`), the group has no
   careful setting, as step 2 asks no careful question today, and its keep option is "Keep both":
   no answer to the group can log "not careful" over his mark, which nothing clears.

   The proof of `lem decisions log --by owner --reply ID --what WHAT --chose LABEL`, for a WHAT of
   the group's settings, finds the group in the task's record: the ask whose question has the
   keep option among its options (`made.question_of` keeps them), with its Inbox key
   (`made.received`). It reads his answer on that block alone (`word_reply.answers` with the
   block's key), never a note or a pick on another block of the ask. A fixed table in Lem's code
   holds, for each WHAT, its two labels. The block's options say which label was the change; the
   other label is Lem's pick, so the proof reads Lem's picks from what Lem sent, never from a
   fixed set. For that WHAT, a picked change proves the change; with no pick of its change, his
   pick of the keep option or of any other change proves Lem's pick; a picked change wins over the
   keep option for its setting; and a `--chose` that is neither of the table's two labels is
   refused. A reply on no block of the group, and a WHAT the group does not hold, take today's
   path (`asked_reply.bound`, `act_of`, `word_reply.choice`), with the interview's rule of a note
   (`interview.md`, step 2): a labeled setting is logged only from a label he picked on its own
   block, and a note proves only a decision with no label; a "Careful." note on another block
   logs nothing, and the session asks the setting (decision 13). The
   session gives `--what` to the proof (`cli/decisions/log.py` `replied`, `asked_reply`,
   `owner_word.act_of`), which today takes `--chose` alone.

   `skills/lem/stages/interview.md`, step 2, asks the settings in that one block and logs each
   from his one reply at once. `src/lem/model/decisions/marks.py` `marked` sets the careful mark
   on a `chose` that starts with "careful" in any case, so his picked "Careful", and his keep
   option when Lem's pick is careful, mark the task at the first log, as the proof compares labels
   with `folded`; its table checks the stored mark, set for careful and unset for not careful; and
   the branch removes the backlog item
   `docs/backlog/the-careful-answer-in-the-inbox-leaves-the-owner-mark-unset.md`, whose whole run
   this covers (decision 15); his typed "yes" or "careful, and build" in the session keeps
   today's path. `skills/lem/SKILL.md`, "His word carries its proof", says that his reply on the
   group proves Lem's pick of each setting he did not change. Files:
   `src/lem/app/owner/word_reply.py`, `src/lem/app/owner/asked_reply.py`,
   `src/lem/app/decisions/owner_word.py`, `src/lem/cli/decisions/log.py`,
   `src/lem/model/decisions/marks.py`, the backlog item above, a module for the table
   and the read of the group (its size cap keeps it out of `word_reply.py`),
   `skills/lem/stages/interview.md`, `skills/lem/SKILL.md`,
   `skills/lem/harness/claude-code/ask-owner.md` and `skills/lem/harness/codex.md` where they show
   the first page; tests in `tests/unit/owner/test_owner_word_decisions_proof.py`, one table. Before
   the code, read how Plannotator gives back an answer on a `question-multi` block that has a
   `Recommended:` line (`plannotator inbox --help`, the question blocks), and how
   `word_reply.answers` reads it, with no message to the owner's Inbox. Tests first: each row is a
   reply, a `--what` and a `--chose`; rows with Lem's picks "Not careful", "Build", "Interview" and
   with "Careful", "Stop after the plan", "Brainstorm first" (criterion 4.1, and its reverse), a
   change picked with the keep option (4.5), and "Careful." in the note of another block, which
   proves nothing of the group. The kept picks fail on the base.
3. The joined line of a request that says fast (criteria 1, 2, 3). `lem session place SLUG --fast`
   prints the line "SLUG: fast track, ordinary review. Reply here or new; add careful to change
   it." in place of today's, with the models part as today, and puts it on the board as the same
   wait. `skills/lem/stages/new.md`, "Open the task", step 2: when his words say fast (they name
   the fast track or a fast task), ask the joined line; his "here" or "new" (with "careful" or not)
   is the place, logged as today. On "here", today's two checks of "here" decide whether this
   session can take his answer: the read of this session's talk (step 4) and the open with `--why
   here` (step 5). A refusal at either takes today's path, the open with `--why new` and one line
   that says why (criterion 2.3); the new session finds no answer of his on record and asks the
   fast track's line at `stages/start.md`, step 4.

   "The request", step 1: once the read of his words names the fast track with no topic in reach,
   in a session that holds the task after his `here` to the joined line, log his answer before any
   `lem task read` of the task (step 7's queue, step 8's read), so that the first line those reads
   compose holds his answer (`first_steps.answered`). First
   `--what "whether the task is careful"`, `--chose "not careful"`, or `--chose "careful until its
   merge"` for "here careful", the decision `answered` counts and `marks.marked` reads; then
   `--what "the track" --chose "fast track"`; each with `--typed` and `--task-session`. A stop
   between the two leaves the track off his decisions and on the read; no recovery line logs it
   (decision 14). A fast task with his careful mark on record (`owner_careful`) says it in its first
   line, in place of the fast track's steps and "Nothing waits for you." (decision 16):
   "Fast track, careful by your word: one builder, the checks, the full review, then the pull
   request, which calls you for your merge." (`first_steps.fast` and `waits_for_him`; "Then the
   fast track" for a queued task, as today). `stages/start.md`, step 4, then says no second
   careful line when the mark came from his answer to the joined line, and starts the builder;
   with his "make it careful" said after the first line, it keeps today's line. A log of the first decision that is refused logs nothing more: the session says why
   in one line and asks the fast track's line in this session at `stages/start.md`, step 4, which
   finds no answer on record. That refusal is not realistic after both checks of "here" passed:
   the log takes the same sentence, from the session Lem has on record as the task's. A `new`, or a
   read that is not one plain change, logs nothing of the track, and the path goes on as today.
   `skills/lem/stages/start.md`, step 4, names the joined line beside the line it asks. Files:
   `src/lem/app/sessions/shape_place.py`, `src/lem/cli/session/place.py`,
   `src/lem/model/task/first_steps.py`, `skills/lem/stages/new.md`, `skills/lem/stages/start.md`; a row for the joined line in
   `tests/unit/sessions/test_shape_place.py` only if the rules of a test give it a place. Tests
   after: the criteria's checks are an existing test and the owner's eye, and the place of the
   flag decides what a row would hold.
4. The documentation. `docs/flow.md`, "The fast track": it says that Lem asks once before the
   builder starts, with the line "Go?"; add that a request that says fast gets one line for the
   session and the track, and that "careful" in the answer works as it does on "Go?". Its flow
   picture's text (the `alt` of its `<img>`, which shows `assets/flow-light.svg`) names "Go?": add the joined line there,
   and in the two drawings only if their words no longer hold. "The standard track": it says "You
   can accept them all with “yes” or change one in your reply"; say that the first choices are
   one question in the Inbox, with one choice that keeps them all. Check `docs/index.md` and
   `README.md`, whose example request does not say fast, so their two lines stay true; and
   `docs/when-lem-needs-you.md`, where it names the first questions.

## Plan talk

Who argued the plan: the reviewer, Codex `gpt-6.3-astra` at `high` (its pane's status line), on
the seat `codex/gpt-6.3-astra:high` of `.lem/settings.local.toml`, this machine's choice, a family
other than the defender's; the defender, Claude Code, Opus 5.5 at `high` (its pane's status line).
Six turns, within the bound of 42. The say-back agreed with the criteria and the code: no
question 1. The turns are in the task directory's `talk-turns.md`.

The list, as the reviewer gave it:

2. Criterion 7 across a move back to 0.4.35. A design choice. The plan: a new proof of a kept
   pick of the group ("Two releases"), so that on 0.4.35 the kept picks of a group this release
   sent are refused with `owner-word-reply` and asked again, from the group's send to the logs.
   The reviewer: a question asked again fails criterion 7's "nothing to redo", and separate
   questions fail criterion 4 (v0.4.35 `word_reply.choice` cannot prove "build" from "Keep all
   three"). The merge question that 0.4.35 replaces on a session change is that release's own
   rule (v0.4.35 `rules.py`:147-151), settled by the two, not checked by the review. Step 5 of
   the plan stage takes it.
3. A Merge on an older review. Repaired in b2976116e: `owner_offer.older` before the Inbox
   replaced the question, `reply_older.older` after it, both `repair-older-offer`, and the three
   texts of `inbox-reply`. Then a design choice on one point: before the replacement no command
   names B's message (`cli/land/next.py` `inbox_tip`, `app/landing/next.py` `asked_of` give the
   tip, the same for A and B). The plan: the base's text for that refusal of a Repair
   (`owner_offer.py`:65-67, `land-owner.md`:47-49), the link of the question that waits now. The
   reviewer: a notice that B's question follows, when only A has a message. Step 5: the gate
   (checkable, the two refusals' fix lines) took the line by the case, decision 12. The
   reviewer withdrew the case of a mockup reply, since the session passes only a reply that picks
   Merge (`land-owner.md`:153).
4. The proof of the group reads its own block. Repaired in b2976116e (the block by its Inbox key,
   `--what` to the proof, `SKILL.md`). Then a design choice: he skips the group and writes
   "Careful." in the note of another block. The plan: today's note rule (`SKILL.md`, "His word
   carries its proof"; `word_reply.choice`), which marks the task, the safe side
   (`marks.py`). The reviewer: `interview.md`, step 2, lets a note be `--chose` only for a
   decision with no label, and careful has one; more review does not show which question he
   answered. Step 5: the gate (checkable, `interview.md` step 2) took the interview's rule,
   decision 13.
5. Lem's picks from the options Lem sent. Repaired in b2976116e; closed, at the cause
   (`made.question_of`, `received`). Settled by the two, not checked by the review.
6. His careful word already on record. Repaired in b2976116e ("Keep both", no careful setting);
   closed, at the cause. Settled by the two, not checked by the review. Its note path is question
   4's decision.
7. A refused log on "here". Repaired in b2976116e (the two checks of "here", Open the task steps
   4 and 5, decide; a refusal takes `--why new`); held as a layer over "the two checks prove the
   later log", refuted (`new.md`, Open the task step 5: the here assignment lasts through the
   shape; `opening_here.put_on_record`), closed. Settled by the two, not checked by the review.
8. The order of the two logs. Repaired in b2976116e (careful first); then a design choice. The
   plan: careful first, which keeps the mark and the answer `first_steps.answered` counts, and the
   read keeps `--track small`. The reviewer: a stop after the careful log leaves the owner's
   track decision off the record and the pull request (`merge_decided.py`), since `start.md`,
   step 4, records nothing once careful exists; the base order instead can lose careful and ask
   again. Step 5: the gate (cheap) took careful first with no recovery line, decision 14.
9. The log before the first line. Repaired in b2976116e ("The request", step 1, before any read);
   then a design choice on what a person reads after "here careful": the plan, the first line's
   "one read" (`first_steps.FAST_STEPS`) and then `start.md` step 4's careful line, as today after
   "careful"; the reviewer, one first line that states the full review. Step 5: the gate held it,
   and the personas (developer and newcomer, on Opus and Codex, 4 of 4, sure) took one first line
   that says careful, decision 16.
10. A breaker's question through a session change. Repaired in b2976116e (`rules.matches`);
    closed, at the cause. Settled by the two, not checked by the review.
11. Criterion 5 on the base. Repaired in b2976116e (no new row: `rules.matches` at 4eaccd435 holds
    it, caught by `test_a_bare_repair_asks_what_with_no_fix_and_starts_only_the_shown_fix_once`;
    decision 5 cites the code it read) and 581455f30 (the opening paragraph's cite); closed.
    Settled by the two, not checked by the review.

Each mechanism a repair added: the breaker's clause of `rules.matches` (question 10), at the
cause, on the rule of 4eaccd435; the Merge's `repair-older-offer` refusals (question 3), at the
cause, on the base's refusals of a Repair; the read of the group by its block and the options Lem
sent (questions 4, 5), at the cause; the two checks of "here" as the proof of the later log
(question 7), a layer over the decision of `new.md`, Open the task step 5, which stays.

Raised, not argued: none. Refused as unpriced: none. After the talk, a maintainer's note and the
check of a panel's brief found that `marks.marked` reads a `chose` that starts with a lowercase
"careful" while the block's labels start with a capital; the lead's decision 15 puts the fix into
task 2 (no question of the talk).

What changed in the plan, by question and by task: task 1 (questions 3, 10, 11), the older-review
refusals of a Merge before and after the replacement, the breaker in `rules.matches`, no row for
criterion 5; task 2 (questions 4, 5, 6), the group read by its key and the options sent, "Keep
both", `--what` to the proof, `SKILL.md`; task 3 (questions 7, 8, 9), the two checks of "here",
the careful log first, the log at "The request", step 1; task 4 (question 9), the picture's text;
"How it works", "Two releases" (question 2); "Rules and their places", a third rule and the
missing places (questions 3, 4, 9, 10); the criteria's test lines of 2, 5 and 7 (questions 2, 7,
11); decision 5 (question 11).

## The decisions of the plan

- Decision 3 of the task: on "here", the session he typed in records the place, the track and
  careful from his one answer, once it holds the task; on "new", it records the place, and the new
  session asks the fast line. It assumes that "the session that holds the task" in his ask means
  Lem's rule of a session that holds a task (`app/owner/word_typed.py`), which `--task-session`
  enforces; it rests on his words in the ask and Fable's dissent.
- Decision 4: the group is one `question-multi` block. It assumes that Plannotator gives back the
  picks of a `question-multi` block as one answer, as its help says ("`:::question-multi` any
  number"), which task 2 checks first; a pre-ticked `- [x]` choice is out, since it comes back only
  when he changes it and would leave no proof of a kept pick.
- Decision 5: the merge reply compares the review under the lock. It rests on the code at
  4eaccd435, read in the plan talk: `cli/land/merge.py:56-58` takes the question by the tip alone,
  `asked_for.merge_asked` gives the question and its digest from one entry, and
  `word_reply.read` gives `reply_older.older` to a Repair alone. No probe ran on 4eaccd435: the
  row before the replacement is the first red. The PR 429 case itself, a merge question replaced
  on a session change, is repaired on the base (`rules.matches`, 4eaccd435).
- Decision 6: a picked change wins over Keep all three for its setting, and Lem asks nothing
  again; it rests on the developer persona's read and on a cheap undo (his careful word before the
  merge).
- Decision 7: the six criteria the personas flagged in their first read took their rewrites that
  keep each rule, by the owner's ruling on a persona's rewrite; the line of criterion 1 keeps his
  own words.
- How a request "says fast": the words name the fast track or a fast task ("fast task", "fast
  track", "fast"). The session reads his words, as it reads his order; no code matches words.

## What it will not verify

- The time of the group question and of the joined line in the owner's hands: measured on the next
  real tasks, as the owner's rule on Lem's changes asks (time, tokens, defects, repair rounds, his
  interventions). The pre-public review counts 12 selections where 4 would do in four simple
  batches, and 2 exchanges where 1 would do on PR 424; neither is a measure of time.
- A live Plannotator Inbox: the tests use the Inbox's records, and no test sends a message to the
  owner.
