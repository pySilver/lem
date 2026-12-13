# Each repository gets one review with at most 5 questions

careful: yes, because the owner called the feature careful on 2026-12-13, and this part reaches three of his topics: the judge's pass stops writing a Backlog item, which changes the words of his ruling on the agreed paths ("A change bends a ruling of the owner"); the review chooses which findings reach him and withdraws the ones it no longer asks ("A decision that is the owner's is taken without him"); and the day records and the told files get new writers that the release before must still read ("A task's record is lost or wrong", Lem's two-release rule).

## Acceptance criteria

Size: full, because the records of the night, the retro and the scan change form over two releases, a new reader takes his picks from the Inbox, and the scan's message moves, in three parts.

1. A night, a retro or a scan writes its record as a markdown file for agents, and the review's Inbox message links to that file: the retro of lem on 2026-12-14 writes its record, and lem's review message links to it.
2. A repository has one current review, in one Inbox thread: after a night and a retro of lem on the same day, with no answer of his, lem's thread holds one review that waits, not two messages in two threads.
3. A review asks at most 5 keep-or-drop questions, one for each finding, chosen by harm among the new findings and the open ones; the others stay in the record, unasked.
   1. On Monday lem's review asks 4 findings, and he does not answer.
   2. On Tuesday the night passes 3 more, and the judge reads Monday's 4 again on the code: 1 is fixed.
   3. Tuesday's review asks the 5 most harmful of the 6 open findings, and the sixth is only in the record.
4. A run whose chosen questions are the same as those of the review he has sends nothing; a run that changes the choice sends one new review, which replaces the old one, and the old one's questions read "Replaced by the review of DATE": on Wednesday the night passes nothing new and the 5 stay the same, so no message comes.
5. When the judge leaves no finding open, Lem sends no question and withdraws the open questions of the review; a retro still sends its count of builder decisions: the retro of 2026-12-15 counts 7 builder decisions and passes nothing, so he gets one message with the count and no question.
6. The run's agent makes the review's explainer with the visual explainer skill, and the review's message carries it: Tuesday's review carries the explainer of Tuesday's run, which names Tuesday's 5 findings.
7. The release before this change still reads the records of the night, the retro and the scan that the new release writes: the release before reads a day's record of lem that the new release wrote, with no refusal.

## How it works

One retro of lem, from the judge to the message. The keep and the drop of his picks are the next part's (`review-picks-keep-or-drop`); in this part a finding leaves `open` only when the judge reads it again on the code and finds it fixed.

```mermaid
flowchart TD
  A["The retro adds its run"] --> B{"A proposal waits for a verdict?"}
  B -->|"yes"| C["The judge refutes or passes each, with a harm, and closes the open findings the code fixed"]
  B -->|"no"| D["lem proposals review"]
  C --> D
  D --> E{"What is due?"}
  E -->|"nothing"| F["No message"]
  E -->|"count"| G["The count goes alone in the review thread"]
  E -->|"withdraw"| H["The count goes and withdraws the open questions"]
  E -->|"review"| I["The agent makes the explainer page"]
  I --> J["lem proposals tell --explainer"]
  J --> K{"Each chosen finding still open, and named on the page?"}
  K -->|"no"| I
  K -->|"yes"| L["One review replaces the old one, with the count inside"]
```

A review of a repository moves through these states in `review/sent.json`:

```mermaid
stateDiagram-v2
  state "Chosen: lem proposals review wrote its findings" as C
  state "Pending: its body and keys written, not yet sent" as P
  state "Sent: the Inbox took it" as S
  state "Replaced: a newer review replaced it" as R
  state "Withdrawn: no finding is open" as W
  state "Set aside: the next review chose again before any send" as X
  C --> P
  C --> X
  P --> S
  S --> R
  S --> W
```

## How it holds the load

12 runs in 10 days made 146 proposals in lem, and 59 passed the reviewer (the talk of 2026-12-13). Under this part those 59 are open findings in `review/findings.json`, and each review asks the 5 most harmful; the rest wait there with no message. The choice is a sort of the open findings of one repository (tens, not thousands) by harm, then the older pass, then the name, so the same open findings give the same 5 and send nothing. A repository has one review thread, `proposals-review`, so a week of skipped days leaves one review with at most 5 questions, never a pile of messages. A run reads `findings.json` and `sent.json` once each, under the records' lock.

## Tasks

The decisions of the plan of the whole, `docs/plans/2026-12-13-periodic-review-one-message.md` (on `feature/periodic-review-one-message`, which this branch starts from), are this part's own, with the plan talk's repairs and the ladder's picks in its `## Decisions`; each task names the ones it builds. Read that plan's decisions before the code: a task here repeats none of them. Each code task is tests after: the shape of the new records decides where their tests go, as the plan of the whole says for this part. The shared rules of all five code tasks:

- No class of `src/lem/addons/proposals/record.py` changes, and no key is added to a day record (decision 1; `forbid_unknown_fields` on each class, which the release before holds too). The new state is only in `review/findings.json` and `review/sent.json` of the state folder, read with no `forbid_unknown_fields`, which no reader of the release before opens (decision 4).
- A finding of a repository is known by its proposal's name, `KIND of DAY #N` (`names.name_of`); a repository's review holds one checkout (decision 4).
- Each write of these files and of the day records is under the records' lock, `reviewer_items.held` (`days.py`'s docstring names the lock's holders).
- The day record is the one authority of a pass: a finding is open only when its day record holds its `passed` entry, no `dropped` one, and `findings.json` gives it `open` (decision 1).

1. **The judge's pass writes a harm and no item** (criteria 3, 7; decisions 1, 2, 6). `lem proposals verdict` takes, for each passed proposal, a `harm` from 1 to 5 and one line `why`, and beside `verdicts` a list `fixed` of open findings the judge read again on the code, each with its reason; `titles` is read past. A pass writes no item file: it chooses the item path `proposal-KIND-DAY-N.md` (`item_files.free_name`, with `taken_names` counting each path a day record names in `passed` or `dropped`, decision 2), writes the finding's entry into `review/findings.json` first (state `open`, harm, why, day), then the day record's `passed` entry with that path, each pass with its own path (`verdicting.recorded` and `entered`, never `plan.made` by area). A refuted proposal keeps its `worth: no` item as today (decision 16). `lem proposals list` gives each pass its review state and harm (`listing.py`, `listed.py`, decision 5's list, decision 3's last sentence), so the judge reads them. New module `review_findings.py`; changes in `verdicts.py`, `judging.py`, `planning.py`, `verdicting.py`, `judgment.py`, `item_files.py`, `listing.py`, `listed.py`, `record.py` (docstrings only). Case that proves it: a verdict that passes two proposals of one area writes two findings and two `passed` entries with two paths and no file in `backlog/`, and the day record it writes reads with the classes of the release before.
2. **The choice and `lem proposals review`** (criteria 2, 3, 4, 5; decisions 7, 8, 13). New modules `review_choice.py` (the open findings of the repository by harm, highest first, then the older pass, then the name; the first 5; whether they are the findings the current review asks) and `review_sent.py` (`review/sent.json`: each review's number, its key `lem-review-HASH-N` with the checkout's hash as `told_message.key_of` makes it, its state `chosen`, `pending`, `sent`, `replaced` or `withdrawn`, its findings with each question's key, its message, thread, link and explainer, and the review that replaced it). The command `lem proposals review` (`src/lem/cli/proposals/review.py`, a verb in `verbs.py`) prints what is due: `review` with the chosen findings and their texts (written into `sent.json` as `chosen`), `withdraw`, `count` or `nothing`; a `pending` review comes first, as due again as it is; a `chosen` review no tell sent is replaced by the new choice. It runs also with no proposal and no judge (decision 7). Case that proves it: criterion 3's case, as states of `findings.json` (4 open, then 3 more open and 1 fixed), gives the 5 of the 6 by harm, and Wednesday's same 5 give `nothing`.
3. **The told file is the run's record for agents** (criteria 1, 7; decision 5). `told_text.py`: the head says the file is for agents, and each proposal carries its verdict, its harm and its review state, never "the Backlog item it became" for a pass with no item. `told_plan.py`: a told file for each day record with a run not told yet, an empty run too, with the line "The KIND's run at MOMENT proposed nothing" for each run that proposed nothing, and each retro run's count line under its own moment, not only the newest run's (`counted_of`); `told_sends.told_runs` reads the proposed-nothing lines beside the count lines, so each run is told once. A told file is written only in the call that sends the message that carries it, and its receipt (`told_record.py`) names that message. The file's name and its headings stay as they are, so `told_files.numbers_in` of the release before reads its numbers (pinned by `tests/unit/addons/flow/test_told_line.py`). Case that proves it: two runs of a retro day, one with no proposal, give one told file with both runs' lines, and a second plan of that day writes no new file.
4. **The review's message and `lem proposals tell --explainer`** (criteria 1, 2, 4, 5, 6; decisions 8, 10, 13). New module `review_message.py`: the one message of a run in the thread `proposals-review` of the repository's project, the review's key as its idempotency key; "This review replaces the review of DATE." when it replaces one; one `:::question` block for each chosen finding, Keep and Drop, its prompt opening with "The review of DATE: ", with `Replaces: OLD/KEY` for a finding the old review asked, and the first question naming each other open question of the old review; a link in its text to each told file it attaches; the explainer and the told files attached; the retro's count inside it. A count with no change of the 5 goes alone in the same thread with no question; a withdrawal names the old review's message in `supersedes` (criterion 5). `lem proposals tell` (`telling.py`, `src/lem/cli/proposals/tell.py`) takes `--explainer PATH`: it refuses a due review with no explainer, or one whose page does not name each chosen finding by its name (criterion 6's check); at the send it leaves out each chosen finding no longer `open`, and when it left one out it refuses the page with their names, so the agent makes it again (decision 8, the dialectic's pick D). It writes the review whole as `pending` before the send and sends a `pending` one again as it is first; after the send it writes its message, thread, link and the Inbox's question keys (`Sent.questions`, in the order of the blocks), and marks the old review `replaced`. Reading the old review's picks before and after the send, and closing it, is the next part's (decision 9). Case that proves it: on the fake Inbox (`tests/fakes/plannotator.py`), Tuesday's review replaces Monday's in the same thread, each prompt opens with "The review of 2026-12-15: ", its `Replaces:` lines name Monday's keys, and a second tell sends nothing.
5. **The texts of the run** (criteria 3, 5, 6; decisions 3, 6, 7, 8, 13). `skills/lem/prompts/proposals.md`: the harm from 1 to 5 in five steps (5 when a decision of the owner or a record goes wrong, 1 when only a reader of the text meets it), one line of why, the read again of each open finding on the code with `fixed` and its reason, no item at a pass, and rule 1's new words of decision 3. `skills/lem/stages/learn.md`, retro steps 6 to 8: the reviewer writes no item; step 7 runs `lem proposals review`, makes the explainer with `load-skill` of the visual explainer skill when it prints `review`, then runs `lem proposals tell --explainer PATH`, and again after a refusal for a finding left out; the closing report says what the review asked. `skills/lem/stages/night.md` ("A night that proposes"): its findings reach the owner in the next retro's review. `skills/lem/stages/status.md` ("A reviewer's item") and `skills/lem/commands.md` lines 18, 21 and 23: a pass waits for his Keep in the review, and no item comes at the verdict. A text change has no test: its test is a real retro, named in the commit.
6. **The documentation** (no criterion). The writer brings in line each document this part makes false: `docs/night.md`, `docs/board.md`, `docs/pull-request.md`, `docs/settings.md` and any other docs page that says a pass becomes an item at the verdict or that each run sends its own message (a search for "told", "proposals tell" and "Backlog item"), and `docs/rulings/rulings.md`: the bullet "A project that uses Lem gets Lem's improvements only through the agreed paths" takes decision 15's new words, and decision 15's new bullet goes under the same heading, both as the owner read them before his Build. A changed docs page is looked at on the built site at the widths the project's `AGENTS.md` names.

## Decisions of this part

Beside the decisions of the plan of the whole, this part takes these:

1. **The verdict file's new keys go beside the old ones.** A passed verdict reads `{"proposal": "retro of DATE #N", "passed": AREA, "harm": N, "why": "..."}`, and the file may carry `"fixed": [{"proposal": ..., "reason": ...}]`. `harm` and `why` are required on a pass and refused on a refute; `titles` is read past. It rests on `verdicts.VerdictsGiven` being the one reader of that file, which only the reviewer's prompt of the same release writes.
2. **A replaced review is marked `replaced` in this part, and the next part closes it.** Decision 9 closes the old review after the read just after the send; that read is part 2's. Until it lands, a replaced review stays `replaced`, which no choice reads as current. It rests on `review_choice` comparing only with the newest `sent` review.
3. **The night sends nothing of its own.** Decision 13: a night's findings go with the next retro's review. `lem proposals review` and `tell` run only at the retro's step 7, as `lem proposals tell` runs there today (`stages/learn.md`, step 7).

## What it will not verify

- The words on a replaced card in the real Inbox: Lem sends `Replaces:` lines and each prompt with "The review of DATE: ", and the fake Inbox records them; the row "Replaced at TIME by" around the prompt is Plannotator's, read in its code by the plan talk, and not seen on a screen.
- The quality of the explainer page: Lem checks that the page exists and names each chosen finding, not what it says of them.
- The judge's harm and its read of a fixed finding: they are an agent's judgment, as the pass is today.
- A scan's review: it is the third part's (`scan-review-in-lem-home`); this part tells no record of `scans/`, as today.
