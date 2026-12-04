# An answer of the owner is never lost without a word

careful: yes, because criterion 2 changes how Lem reads the owner's answer to a question, and the topic "A decision that is the owner's is taken without him" is in reach: an answer Lem drops with no word lets the task go on as if he never answered.

## Acceptance criteria

Size: full, because three repairs: the read of the question blocks, the read of an answer in words, and the tests and the page that pull request 206 left behind.

1. Lem sends a question only when the owner's Inbox reads each of its question blocks from the same first line to the same last line as Lem does: an ask "Which export form?" whose option B holds a code sample of backticks with a `:::` line in it is refused before it goes out, because the Inbox ends the question at that line and shows a text box in place of the three options.
   1. The session writes an ask with one `:::question` block, "Which export form?", with the options A, B and C.
   2. Option B holds a code sample in a fence of backticks, and one line of the sample is `:::`.
   3. `lem ask put` exits with code 1. The refusal names the line of that `:::`, says that the Inbox ends the question there, and says to keep every `:::` line out of a question block, also inside a fence.
   4. Nothing reaches the Inbox, and no page opens.
   5. The session writes the sample again with no `:::` line inside the block and sends the question. The owner sees only the fixed question, and nothing waits on him because of the refusal.
2. Lem takes no pick from the owner's words by itself, and the session says what Lem could not read and reads his words: the owner answers "Which export form?" with the words "the second one" and picks no option; `lem ask took` records no answer and names his words as words it could not read; the session takes B from them and says so in the task's Inbox thread.
   1. The question "Which export form?" has the options A, B and C.
   2. In the Inbox, or on the page, the owner writes "the second one" in the answer box and picks no option.
   3. `lem ask took` records no answer, and its `unread` says that his words "the second one" name no option of "Which export form?".
   4. The session reads his words. They name one option plainly, so the session takes B with `lem ask took --typed` and says in the task's Inbox thread that it took B from his words.
   5. When his words name no option, the session asks him once in the thread which option he means. Until then the question stays open in the Inbox.
3. The tests check again what pull request 206 stopped checking, where the code still does it: the document of a pick by time that lacks its first line or its part "The other options" is refused with that part named; the board's feed says "Lem took the recommended option, decision 1" for a pick; and an agent's line `:::note` in the grilling reaches the Inbox as `\:::note`, so it opens no block there. A task of Lem 0.4.19 can still hold a pick by time, and the release after it still reads that task, so its checks stay. The Inbox draws `\:::note` as the text `:::note`, with no backslash. The pull request lists each check that comes back and each one that stays gone, with the reason.
4. The page "When Lem needs you" says with one example what Lem does with a note that only gives a direction: the owner presses Approve and writes "keep the export in UTF-8", and this is his yes, and the note goes into `directions.md` in the task's folder, which never reaches git; he picks No and writes the same note, and this is his No: the session keeps the note as a direction, changes no criterion, and asks his yes again on the same text; a note that names a criterion changes that criterion.

## How it works

Criteria 1 and 2 together: a question reaches the owner only when the Inbox reads it as Lem does, and an answer reaches the task only as a pick, or as his words that the session reads.

```mermaid
flowchart TD
  A["The session writes an ask"] --> B{"Does the Inbox read each block from the same line to the same line?"}
  B -->|"no"| C["lem ask put refuses it and names the line"]
  C --> A
  B -->|"yes"| D["The question goes to the Inbox and the page"]
  D --> E{"Is his answer a pick of an option?"}
  E -->|"yes"| F["Lem records the pick"]
  E -->|"words with no pick"| G["Lem records nothing and names his words as unread"]
  G --> H{"Do his words name one option plainly?"}
  H -->|"yes"| I["The session takes that option and says so in the thread"]
  H -->|"no"| J["The session asks him once in the thread"]
```

## Tasks

1. **Lem reads the blocks as the Inbox does** (criterion 1). `model/asks/inbox_blocks.py` walks the lines as `walkTopLevelLines` of Plannotator 0.29.18 does (`packages/core/question-block.ts` and `markdown-structure.ts`): a fence of backticks and display math are passed over only outside a block, and the text after a display math that closes inside a line is read again as a line of its own (`walkTopLevelLines`: `$$x$$ :::note` opens a note; `inbox_fences.math_close` gives that text today, and `passed` drops it); a directive opens only on a line that is `:::KIND` alone (`DIRECTIVE_OPEN_RE`), of any kind; a block ends at its first line that is `:::` alone, also inside a fence (`directiveCloseIndex`). It gives each question block's first and last line, not only its opener. `model/asks/checks.py` compares those lines with the first and last line of each of Lem's own blocks in the original text (`model/asks/reading.py` drops the fenced lines before it finds a block, so its own lines need the numbers of the text as written), and a block that differs is a fault that names the line where the Inbox ends or opens it. The comparison is one function of `model/asks/inbox_blocks.py` over the ask's text, and it runs at two places: `checks.faults`, so that `lem ask put` refuses the ask before it records it; and `app/asks/send.py`, `sent`, before `inbox.send`, on the stored text it sends, so that no path sends an ask the Inbox reads otherwise: the send again of `lem ask show` (`show.py`, `sent_now`) and of the board's server (`carried.py`, `unsent`) of an ask on record with no receipt, and the criteria's ask (`criteria_ask.py`), which `checks.faults` never reads. Criterion 1 says "Lem sends a question only when", so the check stands where each send passes. A refused send keeps the ask on record with no receipt and says the line, as `unsent` does. The test cases: a fenced `:::` inside a block (the case of criterion 1); a `:::note` block before a question with no `:::` of its own; a line `$$x$$ :::note` before a question; the cases the module already refuses (a `~~~` sample, an indented opener); an ask of today's form that still goes out; an ask on record with a fenced `:::` in a block and no receipt, whose send `sent` refuses with no call of the fake Inbox; the criteria's ask with a grilling line `$$x$$ :::note`, refused at its send. Files: `src/lem/model/asks/inbox_blocks.py`, `src/lem/model/asks/reading.py`, `src/lem/model/asks/checks.py`, `src/lem/app/asks/send.py` (the check before the send, and its docstring), and their unit tests under `tests/unit/asks/`.
2. **Words with no pick on a choice question are a fault** (criterion 2). In `model/asks/picked.py`, `words_fault` gives a fault when a `:::question` or `:::question-multi` gets his words (`said.text`) and no pick, in the form of the fault for his words under "Other": his words, and that the session reads them and takes them with `lem ask took --typed`. Both readers take it: `model/asks/page_read.py` (a page's answer; the page is then unread, `ask-unread`) and `app/asks/inbox_read.py` (the Inbox's record; `unread` of `lem ask took`). The test cases: the Inbox's record of a choice question with `text` and no `selected`, and a page's feedback with `Answer:` and a `> ` line under a choice question; a skip, a note alone and a question in words still read as before. Files: `src/lem/model/asks/picked.py`, its tests under `tests/unit/asks/`.
3. **The tests and the documents** (criteria 3 and 4). In `tests/unit/owner/test_pick.py`, assert again that `event.missing` names the first line and "The other options" when each is missing from the document of a pick, and that `tell_decisions.decision` gives the head "Lem took the recommended option, decision 1" for the pick of the old record. Bring back a test of `app/criteria/grilled_words.py` `grilled_of` that an agent's `:::note` line reaches the Inbox as `\:::note` (the deleted `test_the_grilling_stands_after_the_criteria_as_markdown_under_lems_lines` of `tests/unit/addons/outside/test_inbox_criteria.py` at `ed15c52ba` held it), where the code still holds it. Correct the documents the change makes false: `docs/when-lem-needs-you.md`, "Your yes to the criteria", to the rule of `criteria_took.READ` (criterion 4); `skills/lem/harness/claude-code/ask-owner.md`, which says a sample of a block goes in a fence of backticks, and must also say that no `:::` line stands inside a question block, also inside a fence (on that refusal the session writes the sample again and sends the question, criterion 1, step 5), and that his words with no pick come back as `unread`: the session takes the one option they name plainly with `lem ask took --typed` and says so in the task's Inbox thread, and when they name none asks him once there which option he means (criterion 2, steps 4 and 5). The page of criterion 4 gets its example, and says that `directions.md` is in the task's folder, which never reaches git. The builder's report lists each check of `tests/unit/owner/test_pick.py` before pull request 206 that comes back and each that stays gone, with the reason, for the pull request (criterion 3). Files: `tests/unit/owner/test_pick.py`, `tests/unit/criteria/test_grilling.py` or `tests/unit/addons/outside/test_inbox_criteria.py`, `docs/when-lem-needs-you.md`, `skills/lem/harness/claude-code/ask-owner.md`.

## Decisions of the plan

- The check compares the first and last line of each block, not only their count: the fenced `:::` gives the same count to both reads, and so does a `:::note` that runs over a question. It rests on `directiveCloseIndex` and `walkTopLevelLines` as read in Plannotator 0.29.18 at `~/.claude/plugins/marketplaces/plannotator` (commit `8c711002b`, 2026-12-04).
- Lem refuses such an ask and does not change its text: the ask is the session's own Markdown, and the fix (keep a `:::` line out of a block) is one the session makes in one edit. The criteria's own text is changed by `model/criteria/unblocked.py`, because the owner's criteria may hold such lines and Lem may not refuse them.
- His words with no pick are a fault, and the session takes them with `--typed`, as with his words under "Other": no new path, and an answer in words is never taken as a pick by a guess of Lem's.

- The check compares the ranges of the blocks, not the parse of each block's body. A block whose ranges agree but whose body Plannotator does not read as a question (a prompt that starts with `→`, which it reads as a recommendation) is no key in the Inbox's receipt, and the send already refuses a receipt with another number of keys than the ask's questions (`app/asks/send.py`, `keys_differ`), with the fix: the answers cannot bind to the wrong question there. The fenced `:::` of criterion 1 gives both reads the same count, so only the ranges catch it.

## What it will not verify

- An HTML block, which Plannotator passes over before it looks for a fence: `model/criteria/inbox_fences.py` does not model it today, and this task does not add it.
- A real reply in the owner's Inbox: the cases use the Inbox's record as the fake port gives it, in the form of `read_thread`.
