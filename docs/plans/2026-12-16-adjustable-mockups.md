# Adjustable mockups

careful: yes — Task 1 reaches “A decision that is the owner's is taken without him” if an agent treats a preview as approval or builds from defaults over his reply.

## Acceptance criteria

Size: full, because the owner tries a design and uses the result in a revision or an approval.

1. I can adjust each visual detail the agent chose for me and see the result immediately.
   1. On your phone, open the mockup for mobile task search.
   2. Choose Grouped to see results under status headings.
   3. Set the top and bottom padding to 18 px and see the space change around each result.
2. **Copy choices** copies the current values in plain words and tells you where to paste them.
   1. Change the padding from 18 px to 14 px.
   2. Select **Copy choices**.
   3. Paste the note into the reply on the mockup card in the Plannotator Inbox.
   4. The note says to group results by status and use 14 px of top and bottom padding per result.
3. If the browser blocks the copy, you can select the same note and copy it by hand.
   1. The browser refuses access to the clipboard.
   2. The mockup tells you how to copy the note with Grouped and 14 px.
4. The card tells me that only my reply counts and that **It is right** without a note approves the original version.
   1. Try 18 px and select **Copy choices**. The card still waits for your answer.
   2. Send **It is right** without a note. You approve the version as it opened. The preview alone changes no decision.
5. With **Change it**, the next mockup starts with the choices you send and takes your other notes too.
   1. Send Grouped and 14 px with **Change it** and ask for a larger search field.
   2. The next mockup opens with status headings, 14 px of padding above and below each result and a larger search field.
6. With **It is right**, the choices you send take priority over the initial values in the criteria and the design for the build.
   1. The mockup opens with the status beside each title.
   2. Send Grouped and 14 px with **It is right**.
   3. The criteria and the design specify status headings and 14 px above and below each result.
   4. You still review the criteria before the build.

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
   In `skills/lem/stages/mockup.md`, steps 2–4, cover the controls, the note, the card and the next
   version. Keep a quick look static. In `skills/lem/stages/interview.md`, step 4, take the
   choices into the criteria even when the approval itself first named them. Follow the design
   through `skills/lem/stages/plan.md`, `skills/lem/stages/build.md` and
   `skills/lem/prompts/landing.md` and `merge.md`. Check the case of criterion 6 at each
   reader. A repair or a merge review must use Grouped even if the file opens with inline labels.
2. Explain how to keep a choice in `docs/when-lem-needs-you.md`, “A mockup to try”.
   “Try it and write notes on its parts” leaves out the copy, the paste and what happens
   when a person tries a value and approves without a note. Cover the manual copy and both
   replies. Check the guide on the built site at the widths in `AGENTS.md`.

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
- Keep the approved file as he received it. A slider move in the browser is absent from that
  file. Keep his words in the version's notes and put the effective choices beside the approved
  version in `directions.md`, with the existing marker intact. Write the marker last so the
  resume check in step 1 of `mockup.md` sees a complete handoff. The latest explicit value wins
  over an older one. The choices supplement the file wherever it is a design input.
  `skills/lem/stages/feature.md` takes the directions into each part. The builder gets the
  applicable choices in its brief. The landing job can read the directions in the task folder.
  The merge agent gets them with its facts. The criteria page can show the original attachment
  alongside the criteria that specify the owner's changes.
- Use the existing approval and the existing criteria review. This adds no question, wait,
  service, setting or clipboard helper. It needs no change to the record format.

## Checks and limits

Read the phone case through a revision and a direct approval, including a copy the browser
refuses, an approval without a note and a fresh session after the reply. Check the existing
card behavior with `tests/unit/asks/test_mockup_end.py`. That test checks the reply, not the
agent's interpretation. A real interview on a task that requests a clickable mockup tests the
new instructions. This task started from a complete request. Its phone example is a design
reference, never evidence of a build.
