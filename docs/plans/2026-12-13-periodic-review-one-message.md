# One review for each place, with at most 5 keep-or-drop questions

careful: yes, because the owner called it careful on 2026-12-13, and the plan reaches three of his topics: his keep or drop read from an Inbox reply writes his decision, so a pick bound to the wrong finding is "A decision that is the owner's is taken without him"; the judge's pass stops writing a Backlog item and his Keep writes it, which changes the words of his ruling on the agreed paths ("A change bends a ruling of the owner"); and the records of the night, the retro and the scan get new readers over two releases (Lem's two-release rule).

## Acceptance criteria

Size: full, because the records of the night, the retro and the scan change form over two releases, a new reader takes his picks from the Inbox, and the scan's message moves, in three parts.

### repository-review-one-message: each repository gets one review with at most 5 questions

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

### review-picks-keep-or-drop: his keep or drop on each question

8. One reply can answer several questions, and Lem saves each pick once, for the finding and the repository its question names: his reply with Keep on question 1 and Drop on question 3 of lem's review saves Keep for finding 1 and Drop for finding 3 of lem, and a second read of that reply saves nothing more.
9. A pick on a question of a review that a newer one replaced counts for its own finding, and for no other.
   1. Monday's review asks finding "the retro sends two messages for one run" as question 2.
   2. Tuesday's review replaces it, and asks that finding as question 4.
   3. His reply to Monday's message picks Keep on question 2.
   4. Lem keeps that finding once, and no other finding.
10. Keep writes one reviewer item for that finding alone, and starts no task: his Keep on "the retro sends two messages for one run" writes one item on lem's Backlog, which he starts from its Backlog card when he chooses.
11. Drop records his no, and Lem never asks about that finding again, even when a later run finds it again: he drops "the night names a file that no longer exists"; Friday's night finds it again, and no question comes for it.
12. No answer writes nothing, and the board's Backlog shows no item for a finding before his Keep: the night passes 3 findings, he answers nothing for two days, and lem's Backlog has no new item.

### scan-review-in-lem-home: the scan's review in Lem's home folder

13. The scan's findings get one review of their own in the Inbox project of Lem's home folder, by the rules of criteria 2 to 6, on every Mac, also on one with no lem repository: Joe has Lem and the repositories shop and blog; the scan finds a cause in both, and his Inbox shows the scan's review under Lem's home folder.
14. A Keep on a scan's finding writes the item in the repository that owns its cause: Joe keeps the scan's finding whose cause is in shop, and the item goes to shop's Backlog.

## How it works

One run of the retro of lem, from the judge to his pick:

```mermaid
flowchart TD
  A["A night, a retro or a scan ends"] --> B["The judge reads the new findings and the open ones on the code"]
  B --> C{"Any finding open after the judge?"}
  C -->|"no"| D["Open questions are withdrawn; a retro still sends its count"]
  C -->|"yes"| E["The 5 most harmful are chosen"]
  E --> F{"The same 5 as the review he has?"}
  F -->|"yes"| G["Nothing is sent"]
  F -->|"no"| H["One new review replaces the old one"]
  H --> I{"His pick"}
  I -->|"Keep"| J["One reviewer item for that finding"]
  I -->|"Drop"| K["His no is kept, and the finding does not pass again"]
  I -->|"No answer"| L["Nothing is written"]
```

A finding moves through these states. Only the judge opens one, only the judge closes one as fixed, and only his pick keeps or drops one:

```mermaid
stateDiagram-v2
  state "Undecided: a run added it" as U
  state "Refuted by the judge" as R
  state "Open: passed, waits for his pick, no item" as O
  state "Fixed: the judge read it again on the code" as F
  state "Kept: one reviewer item on the Backlog" as K
  state "Dropped: his no, read by every later judge" as D
  U --> R
  U --> O
  O --> F
  O --> K
  O --> D
```

## How it holds the load

12 runs in 10 days made 146 proposals in lem, and 59 passed the reviewer. Under this plan those 59 are open findings, and each review asks the 5 most harmful of them; the rest wait in the records with no message. The choice of 5 is a sort of the open findings of one place (tens, not thousands) by the harm the judge gave each, then the older pass first, so the same open findings give the same 5 and no message. A place has one review thread, so a week of skipped days leaves one review with 5 questions, never a pile of messages. The read of his picks reads only the reviews of a place that are not closed: the current one, and an old one only from its replacement to the read just after that replacement (decision 9), so one read is one or two messages for each place on each look of the board server.

## Tasks

The plan is one plan of the whole, as his "plan only" asks: each task below is one part of the feature, which his Build splits into three parts on `feature/periodic-review-one-message` (`stages/feature.md`, "The split"), each its own pull request into that branch, built in this order. Each part's lead takes this plan's decisions as the part's own and writes the part's tasks from the files named here.

1. **repository-review-one-message** (criteria 1 to 7): the judge gives each pass a harm and writes no item for it; `lem proposals tell` sends one review for each repository with at most 5 questions, in one thread, with the run's agent's explainer; a run that changes nothing sends nothing; the retro's count still goes. Tests after: the shape of the new records decides where their tests go.
   - Records and rules: `src/lem/addons/proposals/record.py` (docstrings only: no class changes, decision 1), new modules beside it for the findings store, the sent reviews and the choice (`review_findings.py`, `review_sent.py`, `review_choice.py`, `review_message.py`), `verdicts.py`, `judging.py`, `planning.py`, `item_files.py` (the kept item's name, decision 2), `listing.py` and `listed.py` (each pass's state in the list, decision 5).
   - The send: `told_plan.py`, `told_text.py`, `told_message.py`, `told_record.py`, `telling.py`, and the commands `src/lem/cli/proposals/` (`review`, and `tell --explainer`).
   - The texts: `skills/lem/prompts/proposals.md` (harm, the read again of the open findings, no item at a pass), `skills/lem/stages/learn.md` (retro steps 6 to 8: the review, the explainer with the visual explainer skill, the tell), `skills/lem/stages/night.md` ("A night that proposes"), `skills/lem/stages/status.md` ("A reviewer's item"), `skills/lem/commands.md` line 23, the docs pages that say a pass becomes an item or that each run sends its own message (the part's lead finds them with a search for "told" and "Backlog item"), and `docs/rulings/rulings.md` (decision 15).
2. **review-picks-keep-or-drop** (criteria 8 to 12): Lem reads his picks by message and key, saves each once, writes one reviewer item on Keep and his no on Drop, and the board shows no item before his Keep. Tests first: the binding of a pick to its finding can be written against the fake Inbox (`tests/fakes/plannotator.py`) before its code, and a red test names the rule.
   - The read and the writes: new modules in `src/lem/addons/proposals/` (`review_picks.py`, `review_keep.py`), reusing `src/lem/app/asks/inbox_read.py` (`sent`, `said_of`) for the Inbox's record of each `MESSAGE/KEY`, `item_text.py` for the kept item's text, and `days.py` with the records' lock for the drop's write.
   - The look: `src/lem/addons/inbox/workspace.py` (`tick`, one step beside the owner's notes) and a step of `lem proposals tell` before and after its send (decision 9).
   - The texts: `skills/lem/stages/status.md` and the docs pages that say how he starts or drops a reviewer's item.
3. **scan-review-in-lem-home** (criteria 13 and 14): the scan's open findings of every repository get one review in the Inbox project of Lem's home folder, by the rules of part 1, and his Keep there writes the item in the repository that owns the cause. Tests after: the home review reuses part 1's choice and part 2's read, whose shape decides the cases.
   - `src/lem/addons/scan/told.py`, `telling.py`, `sending.py` and `reading.py` (an open finding counts as filed, decision 11), `src/lem/cli/scan/` (`tell --explainer`), `src/lem/cli/scan/bound.py` (the home project's Inbox), `src/lem/addons/inbox/schedule.py` (one look for Lem's home folder in each pass, beside the repositories' looks).
   - The texts: `skills/lem/stages/scan.md` (steps 5 and 6) and `docs/scan.md`.

Each part ends with its own documentation task, which its writer takes: the texts named under each part are the documents its change makes false.

## Decisions

Each decision gives the answer it takes and what that answer rests on. The pair settled none of them yet; the plan talk reads them as claims.

1. **The day's records keep their form; the judge's pass writes `passed` with the path its item will get, and no item file.** `form.py` holds that a drop names only a passed proposal (`exclusive_problem`) and that one proposal is never refuted and passed at once, and every class of `record.py` refuses an unknown key. So a pass with no entry in the record could carry no drop of his, and a new key breaks the release before. With the path written and no file there, the release before reads the pass as one whose item is gone (`there: false` of `listed.PassedOne`): its judge does not judge it again, its scan does not count it as filed, and its board shows no item. Refused: no `passed` entry until his Keep, which leaves the proposal undecided, so a judge of the release before would judge it again and write the item he never said yes to.
2. **The kept item's name is the proposal's own, `proposal-KIND-DAY-N.md` in the state folder's `backlog/`** (`scan` items in their repository's folder), so the pass can name it before it exists. No other item may take it: `item_files.free_name` makes a name from a title, and a title such as "Proposal retro 2026-12-14 3" would give that name, so `free_name` skips each name that starts with `proposal-`. One item holds one finding (criterion 10), titled with the proposal's move; the areas stay as the item's area and no longer join passes into one item, so the verdict's `titles` are no longer needed and are read past.
3. **His Drop writes `dropped` in the day's record**, with `said` his note on the pick, or "the owner dropped it in the review of DATE" with no note, and the item path of decision 1. Every judge, of this release and of the release before, reads `dropped` as his no, and rule 1 of `prompts/proposals.md` refutes the same change found again ("the owner dropped it on DAY, as NAME"). That is criterion 11's guard: the judge's read, as today for a drop on the board, and no new guard of Lem's.
4. **The review's own state is in new files that are not strict and that no reader of the release before opens:** `review/findings.json` in the state folder of the repository (each finding the new judge passed: its name, its harm, its line of why, its state `open`, `fixed`, `kept` or `dropped`, the day of each change, and the judge's reason for `fixed`), and `review/sent.json` beside it (each review sent: its day and number, its message, thread and link, each question's key with its finding, the findings it asked, its explainer, and whether it is closed; and each pick taken, by message and key). The scan's review keeps only its `sent.json`, in `scan/review/` of Lem's home folder, whose findings are those of kind `scan` in each repository's `findings.json`: one place holds each finding. A finding is known by its repository's checkout and its proposal's name together, everywhere a review names one: a proposal's name counts from 1 in each repository's day record (`scan/filing.filed_in` calls `adding.added` once for each checkout), so shop's and blog's "scan of 2026-12-14 #1" are two findings, as `scan/causes.keyed` already keys a cause by both. The home review's `sent.json` binds each question's key to the checkout and the name; its choice orders by harm, then the older pass, then the repository's name, then the proposal's name; `lem scan tell --explainer` checks that the page names each chosen finding by its repository's name and its proposal's name; and a Keep writes in the checkout its question names, never in one found by the name alone. A repository's own review holds one checkout, so its keys bind the name alone (question 3 of the talk). A read of the release before globs `night/`, `retros/`, `scans/` and `told/` of the state folder (`days.every`, `told_sends.sends_of`) and `scan/????-??-??.json` of Lem's home folder (`scan/history.py`); none reads `review/`.
5. **The run's markdown record for agents is the told file, `told/KIND-DAY-N.md`, with its name and its headings as today.** So the release before reads its numbers as told (`told_files.numbers_in`, pinned by `tests/unit/addons/flow/test_told_line.py`) and its `lem proposals tell` sends no message of its own for a run this release reviewed. Its head says it is for agents, and each proposal carries its verdict, its harm and its state. Every told file gets a receipt that names the message that carried it: the review, or the retro's count message (decision 13). A told file with no message yet keeps no receipt, and the next message of its place carries it, never a message of its own. The scan's record for agents is its `scan/told/RUN.md` in Lem's home folder, as today.
6. **The judge gives each pass a harm from 1 to 5 and one line of why, and the harm stays.** The scale is fixed in `prompts/proposals.md`: 5 when a decision of the owner or a record goes wrong, 1 when only a reader of the text meets it (the part's lead writes the five steps). When the judge runs, it reads each open finding again on the code and closes the fixed ones with a reason (`"fixed"` beside `"verdicts"` in the verdict file); it changes no harm. The choice of 5: the open findings of the place by harm, highest first, then the older pass first, then the name. The 5 is the owner's number from his interview; the scale and the order are the session's guess. Refused: a rank the judge writes again at each run, which can move with no new fact and send a new review each day.
7. **The judge starts only when a proposal waits for a verdict, as today.** A day with no new proposal starts no agent and sends no review; an open finding that the code fixed on such a day is closed by the next judge that runs.
8. **The send is two commands, so that the explainer is made only for a review that goes.** `lem proposals review` prints what is due for the place: `review` with the chosen findings and their texts, `withdraw`, `count` or `nothing`. When it is `review`, the retro's agent makes the explainer with `load-skill` of the visual explainer skill, then runs `lem proposals tell --explainer PATH`, which refuses a due review with no explainer, or with one that does not name each chosen finding by its name (criterion 6's check). The message attaches the explainer and the told files of the findings it asks, and links each told file in its text (criterion 1). A review is written whole into `sent.json` before its send, as `pending`: its number, its key `lem-review-HASH-N` (the checkout's hash as `told_message.key_of` makes it, and the review's number in its place), its body, its questions' keys with their findings, its explainer and its told files; then the send; then its message, thread and link, and `sent`. A `pending` review is sent again as it is before anything else of the place, so a send the Inbox took whose reply was lost comes back under the same key with the same body, and the Inbox gives back the first message (`idempotency_key` of `plannotator inbox --help`); no new choice, count or withdrawal goes while one is `pending`, and its keys are known from the moment before the send. That is the order of today's told files (`told_plan.py`: the file is written before its send, the receipt after; question 4 of the talk).
9. **A pick is bound by its message and its key, never by its question's number.** `sent.json` keeps each review's key for each finding, and the read takes the Inbox's record of `MESSAGE/KEY` (`inbox_read.sent`) only when its state is `sent`. A pick is saved once, by its message and key, under the records' lock, and its write (the item, the drop) is made only when it is not there, so a second read saves nothing (criterion 8). A pick takes effect only on a finding that is `open` when it is saved, so the first pick saved for a finding is its one decision: a later pick on the same finding, by another review's key (his Drop on Monday's copy sent between Tuesday's read and Tuesday's send, then his Keep on Tuesday's copy), or a pick on a finding the judge closed as `fixed`, writes nothing; `sent.json` keeps it as not taken with why ("the finding was dropped by the pick of MESSAGE/KEY"), and the result of the tell or of the board's look names it. The finding's state in `findings.json` is that one decision, and the state diagram above holds: no move out of `kept`, `dropped` or `fixed` (question 2 of the talk). The tell reads every open review's picks before it sends a new one, and reads the replaced one once more after the send: the Inbox lets no answer go after a question is replaced (`plannotator inbox --help`, `supersedes`; the fake Inbox's `owner_answers`), so the read after is the last one, and the old review is then closed. That is how criterion 9 holds: his reply to Monday's message, sent before Tuesday's review replaced it, keeps Monday's own finding by Monday's key. The grilling's obstacle that the Inbox takes no answer after a withdrawal (`tests/fakes/plannotator.py`) changes no criterion: criterion 9's step 3 is a reply he sent before the replacement and Lem read after it.
10. **One thread for each place, and a replaced question reads "Replaced" with a link to the new review.** The thread is `proposals-review` in the repository's project, and `proposals-scan-review` in the project of Lem's home folder. A new review opens with "This review replaces the review of DATE." Each of its questions whose finding the old review asked carries `Replaces: OLD/KEY`, and its first question also names each other open question of the old review, so each old card reads "Replaced" and links into the new review (the Inbox's "Only in the Inbox", `Replaces:`, which takes several ids). The card's word is Plannotator's, "Replaced" with its link, and the plan reads criterion 4's quoted words as that card: Lem does not write the card's text (see "What it will not verify"). A withdrawal with no new question (criterion 5) names the old message in `supersedes`, and its cards read "No longer applies".
11. **The scan's findings stay in each repository, and only their review lives in Lem's home folder.** His ruling of 2026-12-07 sends the scan's proposal to the repository that owns the cause; the proposal, its pass and its kept item stay there (`scan/filing.py`), so the ruling holds, and his Keep from the home review writes the item in that repository (criterion 14). The scan reads an open finding of kind `scan` as filed (`scan/reading.py`, `causes_of`), so it does not file the same cause again each day (both grillers' obstacle). A finding owned by Lem with no single Lem checkout on the Mac files no proposal today (`scan/counting.py`, `destination`): it gets no question, since a Keep has no repository to write in, and its issue link stays in the scan's record; criterion 14 names a finding that files.
12. **The board server reads the picks of each place.** One step of the look of each repository (`addons/inbox/workspace.tick`, beside the owner's notes), and one look of Lem's home folder in each pass of `addons/inbox/schedule.cycle`, which today looks only at the repositories of its list.
13. **Each retro still sends its count of builder decisions, as a message with no question in the review's thread** (his pick "A message still"). It carries the told files of the run. When the 5 change, the count goes inside the review's message, so one run sends one message. When no finding is open, it is the count's message that withdraws the review's open questions (criterion 5). A night sends nothing of its own: its findings go with the next retro's tell, as today.
14. **His note on a pick goes with it:** a note on Keep is a line of the kept item, and a note on Drop is the drop's `said`, which the next judge reads.
15. **The words of his ruling change.** The bullet "A project that uses Lem gets Lem's improvements only through the agreed paths" of `docs/rulings/rulings.md` becomes: "A proposal of the night, the retro or the scan across repositories, the reviewer's read, his Keep on its question in the review of its place, the backlog item his Keep writes and that he starts as a task, and its pull request. (2026-11-23, 2026-12-07, 2026-12-13)". One new bullet under the same heading holds the rest of his answer of 2026-12-13: "**After a night, a retro or a scan, the owner has at most one review to answer for each place, with at most 5 keep-or-drop questions.** One for each repository and one for the scan in Lem's home folder; a judge decides before him, a review that would not change sends nothing, a retro still sends its count, and nothing is on the Backlog before his Keep. (2026-12-13)". The owner reads both here, before his Build.
16. **What stays as it is:** the 5 reviewer items in lem's `.lem/state/backlog/` and his drops on record (out of scope), the refuted proposal's `worth: no` item of this release (the backlog item of under-bar-defects-get-no-file stops it in the next one), the owner's notes on the told threads sent before this change (`notes_open.py` reads them while their items wait), and the board's Start and Drop of a reviewer item.

## What it will not verify

- The words on a replaced card in the real Inbox: Lem sends `Replaces:` lines, and the fake Inbox records the replacement; the card's text is Plannotator's.
- The quality of the explainer page: Lem checks that the page exists and names each chosen finding, not what it says of them.
- The judge's harm and its read of a fixed finding: they are an agent's judgment, as the pass is today.
- The release before reading a home review: no reader of the release before opens `scan/review/`, so there is nothing to read.
