# Adjustable mockups

careful: yes — Task 1 reaches “A decision that is the owner's is taken without him” if an agent treats a preview as approval or builds from defaults over his reply.

Status: Built in 9082aac8c and 602a49e33 with the plan repairs in 19a01e536.

## Acceptance criteria

Size: full, because the owner tries a design and uses the result in a revision or an approval.

1. I can adjust each visual detail the agent chose for me and see the result immediately.
   1. On your phone, open the mockup for mobile task search.
   2. Choose Grouped to see results under status headings.
   3. Set the top and bottom padding to 18 px and see the space change around each result.
   - no test: A real task must show each visual control and its immediate effect on the phone. The preview alone makes no decision and reaches no project topic. No picture: This complete request had no interview to show Grouped or the change to 18 px on a phone.
2. **Copy choices** copies the current values in plain words and tells you where to paste them.
   1. Change the padding from 18 px to 14 px.
   2. Select **Copy choices**.
   3. Paste the note into the reply on the mockup card in the Plannotator Inbox.
   4. The note says to group results by status and use 14 px of top and bottom padding per result.
   - no test: A real task must show the current values, units and paste destination. A stale value in the reply could replace the owner's choice. No picture: This task had no mockup round in which to copy 14 px and paste the note into a reply.
3. If the browser blocks the copy, you can select the same note and copy it by hand.
   1. The browser refuses access to the clipboard.
   2. The mockup tells you how to copy the note with Grouped and 14 px.
   - no test: A real task must show that the owner can select the same note when the browser blocks the copy. A different note could misstate his decision. No picture: This task had no interview mockup on which to block the copy and select the note.
4. The card tells me that only my reply counts and that **It is right** without a note approves the original version.
   1. Try 18 px and select **Copy choices**. The card still waits for your answer.
   2. Send **It is right** without a note. You approve the version as it opened. The preview alone changes no decision.
   - no test: A real task must show that only the card reply counts. To treat a preview or a copy as approval would take the owner's decision. No picture: This task began with a complete request, so Lem sent no mockup card for approval.
5. With **Change it**, the next mockup starts with the choices you send and takes your other notes too.
   1. Send Grouped and 14 px with **Change it** and ask for a larger search field.
   2. The next mockup opens with status headings, 14 px of padding above and below each result and a larger search field.
   - no test: A real task must show that the next version uses the owner's choices and other notes after a restart too. Lost notes would change the task record and override his decision. No picture: This task had no mockup round, so there was no next version after **Change it**.
6. With **It is right**, the choices you send take priority over the initial values in the criteria and the design for the build.
   1. The mockup opens with the status beside each title.
   2. Send Grouped and 14 px with **It is right**.
   3. The criteria and the design specify status headings and 14 px above and below each result.
   4. You still review the criteria before the build.
   - no test: A real task must show that the owner's reply governs the criteria and design through merge review. Defaults could override his decision, falsify the task record and bypass his rule for approval of revised criteria.

## How it works

The note in the reply carries the values.

```mermaid
flowchart TD
    A["Try a choice"] --> B{"Copy choices"}
    B -->|"Copy succeeds"| C["Paste the note"]
    B -->|"Browser blocks the copy"| D["Select and copy the note by hand"]
    D --> C
    C --> E{"Send the reply"}
    E -->|"Change it"| F["Next mockup with your choices"]
    E -->|"It is right"| G["Criteria and design with your choices"]
    E -->|"Cancel the task"| H["Task ends"]
    A -->|"It is right without a note"| I["Approve the version as it opened"]
```

## Tasks

1. Give the owner the choices in a clickable mockup and carry his reply through the build (criteria 1–6).
   Tests after, since the change is instructions for agents. The tester checks the reasons for
   no automated test against the finished text and the rule in `AGENTS.md`.
   In `skills/lem/stages/mockup.md`, steps 1–4, cover the controls, the note, the card, the next
   version and a restart with his reply on record. Keep a quick look static.
   In `skills/lem/stages/interview.md`, steps 2–4, take the choices into the criteria even
   when the approval itself first named them. At step 6 carry his corrections and withdrawals
   into the directions before the next criteria review.
   Check criterion 6 at each reader in `skills/lem/`: `prompts/writing.md` (“A sketch”),
   `prompts/lead.md`, `stages/feature.md`, `stages/plan.md`, `stages/build.md`,
   `prompts/landing.md` and `prompts/merge.md`. Give each the same rule for the design.
   A repair or a merge review must use Grouped even if the file opens with inline labels.
2. Explain how to keep a choice in `docs/when-lem-needs-you.md`, “A mockup to try”.
   “Try it and write notes on its parts” leaves out the copy, the paste and what happens
   when a person tries a value and approves without a note. Cover the manual copy and both
   replies. In “The explainer page”, say where to put a change when the same mockup opens
   with the criteria. Check the guide on the built site at the widths in `AGENTS.md`.

## Plan talk

The defender and the reviewer both ran Codex, GPT 6.3 Astra high, as each pane showed.
Same family. This machine chose the reviewer in `.lem/settings.local.toml`.
Both paragraphs agreed with the criteria and the code. The list began at 2.
The reviewer closed each repair in 19a01e53 at the cause.

2. What cancels 14 px when he removes the requirement? Task 1 makes a withdrawal a
   direction at the rewrite, before the next review. Grouped stays. The outcome and
   examples lose the requirement too. `src/lem/app/criteria/change.py`, `changed`, writes
   the criteria, while `src/lem/app/tasks/split_files.py`, `copied`, carries the directions.
   The restart takes step 6 again (`skills/lem/stages/criteria-note.md`).
   *settled by the two, not checked by the review*
3. Which value came last in one reply? Task 1 drops that assumption. The answer box
   comes first in `src/lem/model/asks/mockup_end.py`, `answer`, even when he wrote it last.
   The interview clarifies a contradiction he left open. On a restart, the separate
   answer is on the question (`src/lem/model/asks/answering.py`, `answered_one`).
   `src/lem/app/asks/show.py`, `listed`, gives the answer text only for a mockup version.
   *settled by the two, not checked by the review*
4. Can the shared text send a builder back to inline labels? Task 1 gives
   `skills/lem/prompts/writing.md`, “A sketch”, the design rule of criterion 6 too.
   The lead and the builder read it (`skills/lem/stages/plan.md`, step 1, and
   `skills/lem/stages/build.md`, step 2). Grouped stands through the split and the merge
   (`src/lem/app/landing/merge_facts.py`, `texts_of`).
   *settled by the two, not checked by the review*
5. Where does he paste after the card closes? Task 1 gives both copy paths the two
   destinations. Task 2 explains the second in the guide. The same file opens again
   (`src/lem/app/asks/page_made.py`, `version_of`). A change goes with his No on the
   criteria (`skills/lem/stages/interview.md`, step 6).
   *settled by the two, not checked by the review*

No question stayed open or came after the list. No layer, shared decision or unpriced
addition. The ladder took no decision.

## Decisions

- The editable page is the HTML the interview makes for this task. Give it controls only
  for visual choices the agent made for the owner. The page carries its own scripts
  (`skills/lem/stages/mockup.md`, step 2). The controls and the copy button belong to the
  preview, outside the product flow. A task without that choice gets no extra step.
- Use the note the owner sends on the card. `src/lem/model/asks/mockup_end.py` already takes
  it with either answer in `answer`. Its `form_fault` checks the three labels. Tell the owner
  on the card how to keep his choices and what an empty approval means. A reply still works
  in his own words. Copy the current choices in plain language only on his click. Show how
  to select and copy them when the clipboard is unavailable or refuses the write.
- Read one reply as a whole. A later reply on the next version can change an earlier choice.
  Within one reply, “use 14 px instead of 18 px” settles it. Two different values for the same
  space with no words to tell which he wants leave it open. `mockup_end.answer` puts the
  answer box before the attachment notes however he wrote them. He can try 18 px, note it,
  then copy 14 px on the same card. To take the last line would give him 18 px either way.
  Keep both notes and take every clear choice. For the one still open, use the interview's
  question for a missing value (`interview.md`, step 2, and the ruling “He learns nothing
  to use Lem”): on “It is right”, in the questions that follow, before the criteria. On
  “Change it”, clarify that note before making the next version. His answer settles the
  value alone. On a restart, take a clarification already due or answered before acting
  on the same note again. Keep the answer with his notes and directions. His pick on the
  card stands.
- Keep the approved file as he received it. A slider move in the browser is absent from that
  file. Keep his words in the version's notes and put the settled choices beside the approved
  version in `directions.md`, with the existing marker intact. Leave a conflict for the
  interview in the notes, which step 2 reads after the round. Write the marker last so the
  resume check in step 1 of `mockup.md` sees a complete handoff.
- A withdrawal is a direction too. After his No is on record, write his correction once in
  `directions.md` with the choice it replaces or withdraws, as part of the rewrite in
  `interview.md`, step 6. “Remove the padding requirement” leaves Grouped in force and
  the padding free, even if the file itself shows 14 px. Carry the change into the outcome
  and the examples too: `build.md`, step 2, takes those as the contract. Silence in a later
  note withdraws nothing. `src/lem/app/criteria/change.py`, `changed`, writes the record and
  the criteria. `src/lem/app/tasks/split_files.py`, `copied`, gives the directions to every
  part. Without his withdrawal there, a part can still build to the old number.
- The design is the approved version with his directions as they stand at his yes to the
  criteria. A choice he changed supersedes the file. One he withdrew binds nobody.
  The preview controls and copy button belong to the mockup alone. The shared instruction
  in `prompts/writing.md` reaches both the lead and the builder (`plan.md`, step 1, and
  `build.md`, step 2). Give the builder the applicable choices and withdrawals in its brief.
  A landing job reads them in the task folder. The merge agent gets the path in
  `files.directions` (`src/lem/app/landing/merge_facts.py`, `texts_of`).
- Give the paste instruction for both uses of the same file, on a successful copy and on
  a manual one. While the mockup card waits, paste into its reply in the Inbox. At the
  criteria review, put a change in a note on the criteria and choose No. The card has
  closed (`mockup.md`, step 4). The review opens the original file
  (`src/lem/app/asks/page_made.py`, `version_of`), so say in the review which choices
  differ from what it shows. A change there follows `interview.md`, step 6, with a new
  yes to the changed criteria.
- Use the existing approval and criteria review. A clear reply adds no question or wait.
  Keep the quote that proves his No in `note`. Beside it, `context` keeps the message
  he typed or his words on the answer and in the same Inbox reply. The session takes
  only his correction into the criteria. Ask for clarification when his words conflict
  or an older record leaves the correction uncertain.

## Checks and limits

Read the phone case through a revision and a direct approval, including a copy the browser
refuses, an approval without a note and a fresh session after the reply. Check the existing
card behavior with `tests/unit/asks/test_mockup_end.py`. That test checks the reply, not the
agent's interpretation. A real interview on a task that requests a clickable mockup tests the
new instructions. This task started from a complete request. Its phone example is a design
reference, never evidence of a build.
