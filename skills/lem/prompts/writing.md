# Writing a document of a task for a person

Read this before you write a document the owner reads: the outcome of `task.md`, the criteria for
his yes, a plan, a report, the story of an important decision, an investigation. Never for a state
line, a log line, a commit message, a reply to Lem, or anything of the fast track: there one plain
sentence is the whole form.

The owner is a senior developer with little time, who reads English as a second language: "I'm a
`rubber duck user story guy`. I love simple step-by-step stories and explanation of the end result
`this vs that`. I also love flowcharts to visually absorb some logic which is otherwise maybe
misundestood in plain english" (2026-11-20). The board draws each form below.

## The numbered story

One concrete run, with real names and values, one step to a line, ending in what the person sees.

```
1. Invoice 1042 is 100 EUR.
2. A refund of 30 EUR comes in.
3. The invoice shows 70 EUR.
```

A change is told as two runs of the same input, **Today** and **After**; a choice as one run for
each option, or one run and a "this or that" of how it ends. A choice question of a page tells
one run of two steps or more, up to where its options part, inside its block and in short lines:
the question holds 120 words with its options (`ask-owner`, "A choice on a page"). A story is
required for a task's outcome on the standard track, a criterion with more than one condition, a
bug's cause, and an important decision: one that went past the personas, makes the request not
green, or cannot be reversed. A rule that one sentence says needs none: "The button says Save".

**One failure.** A change that can fail where a person sees it adds one failure run to its outcome
story: what goes wrong, what he sees, what he does next. Never every error: the one that harms him
most, or else the one he meets most often, and the others named in a few words. One criterion holds
that run, with its example. A rename whose old name stops working has one (what the old name says,
and the name to use); a text or an internal refactor has none.

## The flowchart

A fenced `mermaid` block under the sentence it shows, never in its place.

````
```mermaid
flowchart TD
  A["A refund comes in"] --> B{"Larger than the total?"}
  B -->|"no"| C["The total goes down by the refund"]
  B -->|"yes"| D["The total shows 0, the rest is a credit note"]
```
````

- Only for a rule with branches (`flowchart TD` or `LR`), who tells whom between several actors
  (`sequenceDiagram`), or a state that moves (`stateDiagram-v2`). A list in disguise, or a
  straight line of three steps, is no chart: the numbered story says it better.
- Every node's and edge's text in double quotes, the owner's rule for every chart, and a state's
  name too (`state "Waits for the owner" as W`). A sequence diagram's names and messages take no
  quotes: there the quotes show on the page (mermaid 11.12, 2026-11-20). No `#` and no `;` in any
  text ("pull request 4", not "#4").
- A node is named by what the person sees ("The total shows 0"), never by a function's name.
- About a dozen nodes at most (a guess, not a measurement), and one chart for one idea.

## In the acceptance criteria

`lem criteria` reads the criteria, so their two forms have a fixed place:

- A criterion with more than one condition carries its numbered case as lines under its sentence,
  three spaces in, before its test lines. The case is part of the criterion's text, approved
  with it word for word.
- A criterion with branches gets its chart directly under it, at any indent: the script reads it
  as that criterion's chart, no part of its text, and the chart can change without a record.
  Criteria that together describe one flow get one chart under `## How it works`, after the
  criteria section, below the sentence it shows. Write no sentence inside the section around a
  chart: a loose line joins a criterion's text.

## A table

A table compares things across the same attributes: options against what each costs, before
against after. A cell holds a few words; what needs a sentence goes in the text under the table.

## A picture

A picture is evidence you made in this task: a screenshot of a page you changed, a render of a
command's output, a chart of a measurement. Save it in the task directory's `media/`, named
by what it shows (`media/invoice-after-refund.png`), and link it from the document with its path
relative to that document and a caption that says what to look at:

```
![The invoice of order 1042 after a refund of 30 EUR](media/invoice-after-refund.png)
*The total reads 70 EUR; the refund is a line of its own.*
```

Never a decorative picture, and never one you did not make. A file in the repository (a plan) links
no picture: the task directory never reaches git.

### A screenshot

A change to what a person sees (a page, a screen, a dialog, the text a command prints for a person)
is shown with a screenshot, taken with `take-screenshot`:

- **A pair.** Take the same view before the change and after it, with the same window size and
  data, named as a pair (`media/invoice-before.png`, `media/invoice-after.png`). A view
  that is new has only its "after". Put the two side by side in a table of one row, or one under
  the other, and say in the caption what differs.
- **The real thing.** The product as it runs, in the state the acceptance criterion names, started
  the way the project's `AGENTS.md` says. Never a mock, a drawing or an edited picture: the
  drawings allowed are a sketch, only in the criteria's explainer page or a choice question of a
  page, and a mockup, only in the task directory and on the criteria page ("A sketch").
- **Only what matters.** Crop to the part that changed, or mark it in the caption. A narrow screen
  and a dark theme get a picture of their own only when the change touches them. Three pictures
  for one change at most.
- **Nothing private.** Demo or test data only: no real person's name, address, order or message,
  and no key, token or password, in the picture or in its file name.
- **A failure too.** For a bug, the picture of what is wrong is the report's first evidence, and the
  picture after the fix is its last.
- **Readable.** Two device pixels for each pixel where the tool can, in PNG; its text readable at a
  phone's width.

When you could not take one (the product does not start here, the view needs a login you do not
have), say so in one line with the reason, and never describe it as if you saw it.

**A look at a built page.** A build of the docs is no look: a page counts as looked at only when a
browser opened it. A look at a page on the built site, at each width the project's rules name, is
a check, not the change's evidence. Its pictures go in `media/` as `PAGE-WIDTH.png`, and the report
names the widths in one line (`Looked at: docs/guide.md at 375, 390, 430, 820 and 1440`), so the
cap of three pictures counts only the pictures the report shows. A width counts only when its
picture is in `media/` at that width. A width whose picture did not come is a line of its own,
`Not looked at: PAGE at WIDTH, REASON`.

## A sketch

A sketch shows the owner, before the build, an outcome he will see: the page or the layout with
made-up data, or a block of made-up output for the text a command prints, marked
"Sketch, not the product". It lives only in the explainer page of a set of criteria, beside the
criterion it shows (`stages/interview.md`, step 6), and in a choice question of a page whose
result he sees, inside its block, one short block of made-up data for each option or for both
(`ask-owner`, "A choice on a page"). A sketch is never evidence of the change: never in `media/`,
a report, the pull request or its explainer page. When no screenshot could be taken, the line of
why (`No picture: REASON`) stands alone, with no sketch in its place.

A mockup is a page of the outcome with made-up data that he tried before the
criteria, marked "Mockup, not the product" (`stages/mockup.md`): `mockup-N.html` at the top of the
task directory. The one he approved, which the line `The approved mockup:` of `directions.md`
names, takes the sketch's place on the criteria page. The design is that version with his
directions at his yes to the criteria. His choices override the mockup. A choice he withdrew
binds nobody. The preview controls and **Copy choices** belong to the mockup alone.
Like a sketch, a mockup is never evidence of the change:
never in `media/`, a report, the pull request or its explainer page, and never a picture in place
of a screenshot.

## Emphasis

- **Bold** for the one phrase of a paragraph that carries the outcome.
- A `> ` line for what the owner must not miss: a step that cannot be reversed, a reason the
  request is not green.
- Code formatting for names only: a file, a command, a symbol.
- Headings to three levels at most, and no emoji.

## Where a document goes

The tab Artifacts opens on its map: `task.md`, `criteria.md` (else the plan), `report.md`, the
before and after pictures of `media/`, the pull request text and `merge-review.md`; a record or a
picture of one of them hangs on its row. Its fold "All files" lists every other file of the task
in the same sections and order in every project: Request, Criteria, Plan, Build, Checks, Review,
Pull request, then Working files. A document keeps the name its stage gives it: the board finds
its section by it. A file you make that no stage names is a working file: give it a name that
says what it holds.
