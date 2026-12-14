# The folds of an explainer keep the page's column

careful: no. The two topics in reach of the page check ("a pull request says green when it should
not", "a decision taken for the owner is missing") are not reached: `lem land explainer --made`
reads the skill's two drafts before Lem folds the Markdown in (`app/landing/explainer_held.py:45-52`,
`app/landing/explainer_end.py:130-136`), and the text stays in a `textarea`, which
`model/landing/page_seen.py:UNSEEN` keeps out of the seen text; no other topic is reached: no push,
merge, setting, hook or record.

## Acceptance criteria

Size: full, because the stored fold of every explainer changes, which old and new releases both read, and the page check reads it too.

1. A new explainer shows "Check your read" and "Markdown for agents" with the same left and right edges as the page's other sections, in every viewer and at every width.
   1. The merge agent writes the explainer of a task, with "Check your read" and "Markdown for agents".
   2. The owner opens it in the Inbox's page view, in the criteria's review, on the board, and as a file in a browser.
   3. At a window of 1400 px, the page's column is 1000 px wide; both folds sit inside it, with the edges of "07 The files".
   4. At the widths 375, 390, 430 and a tablet's, both folds keep the column's margins, as "07 The files" does.
   5. The same holds for an explainer of the criteria, of an interview and of a question.
   - no test: a layout of the explainer page (both folds in the page's own column at each width and in each viewer), no topic; the pictures are the builders' pairs media/explainer-folds-before-1400.png with media/explainer-folds-after-1400.png and media/explainer-folds-before-390.png with media/explainer-folds-after-390.png, and media/explainer-old-page-on-board-1400.png for the board
2. When I open 'Markdown for agents', it shows all of its text in full at the column's width, with no small scrolling box, from its first heading to its last line.
   - no test: the height of the text field (its whole text, no scroll box), what a person sees, no topic; the pictures are media/explainer-folds-before-1400.png with media/explainer-folds-after-1400.png and media/explainer-folds-before-390.png with media/explainer-folds-after-390.png
3. A Copy button of "Markdown for agents" copies its whole text with one click, in the Inbox's page view and on the board: after the click, a paste into a terminal gives the same text that `lem task explainer --read` prints for that page.
   - no test: a button of the page that writes the fold's text to the person's clipboard, no topic: it changes no record, no check and no text that Lem or the merge agent reads (the fold's markers and text keep their bytes, which criterion 5's test holds); media/explainer-folds-after-1400.png and media/explainer-old-page-on-board-1400.png show the button
4. When the browser does not let the page write to the clipboard, the Copy button says it could not copy and selects the whole text, so Cmd+C copies it.
   - no test: the words of the Copy button when the viewer refuses the clipboard, what a person sees, no topic; no picture shows that state, and task 1's report (reports/01-stored-look.md, the row "forced failure" and the agterm frames) records it
5. A release reads the markdown of an explainer that the release before wrote, and the release before reads the markdown of one this release writes: `lem task explainer --read` of Lem 0.4.33 prints the whole markdown of a page this release made.
   - test: `.venv/bin/python -I -B tests --level contract tests/contract/test_explainer_read_by_release.py` in `tests/contract/test_explainer_read_by_release.py`
6. The check that a merge page states its verdict reads only the page's main text, never the "Markdown for agents" text, so a page whose verdict appears only in the markdown is still refused for a missing verdict.
   - no test: the change does not reach the page check that guards "a pull request says green when it should not" and "a decision taken for the owner is missing": `lem land explainer --made` reads the skill's two drafts before Lem folds the Markdown in (`src/lem/app/landing/explainer_end.py:130-136`, `src/lem/app/landing/explainer_held.py:45-52`), and the branch changes no line of `src/lem/model/landing/page_seen.py` or `explainer_held.py`, so criterion 6 holds on the base too and a test of it could not fail there

## How it works

The Copy button of criteria 3 and 4:

```mermaid
flowchart TD
  A["You click Copy in 'Markdown for agents'"] --> B{"Does the viewer let the page copy?"}
  B -->|"yes"| C["The whole markdown is on the clipboard"]
  B -->|"no"| D["The button says it could not copy"]
  D --> E["The whole text is selected: Cmd+C copies it"]
```

Where each part of the page's end goes, today and after:

Today (a page that `explainer_fold.folded` wrote):

1. The skill's page: its column (`.container` on the owner's page) closes.
2. `<!-- lem:read-questions -->` "Check your read" `<!-- /lem:read-questions -->`, merge pages only.
3. `<!-- lem:markdown -->` the fold with `<textarea readonly spellcheck="false">` `<!-- /lem:markdown -->`.
4. `</body>`. Only the board's served copy gets `fold_look.LOOK` after step 3.

After:

1. to 3. the same bytes.
4. `<!-- lem:markdown-look -->` one `<style>` and one `<script>` `<!-- /lem:markdown-look -->`, in the
   stored file.
5. `</body>`. The board adds the same look only to a page that has no such block.

## Tasks

1. **The stored explainer carries the look of its folds.** Criteria 1, 2, 3, 4. Tests after: the
   look is a style and a script, and where its cases belong (a unit case of the bytes `folded`
   writes, a browser case of the drawn page) shows once the module is there.
   - A new module beside `src/lem/model/task/explainer_fold.py` (a name of the builder's, as
     `explainer_look.py`) holds the block's two markers and the look: the style and the script of
     `src/lem/board/fold_look.py:LOOK`, which move here, with these changes:
     - the text area has the height of its whole text: `field-sizing: content` where the engine
       has it, and the script sets its height from its `scrollHeight` when the fold opens and when
       the width changes; no scroll bar, no resize handle, no border of a form field, the
       column's width (criterion 2);
     - the script puts a Copy button in the fold, after its summary. A click tries
       `navigator.clipboard.writeText` with the text area's value, then `execCommand('copy')` on
       the selected text; the button then says "Copied". When both fail, it says that it could
       not copy and that Cmd+C copies the selected text, and the whole text stays selected
       (criteria 3, 4);
     - everything the script adds is made at run time, so the stored HTML holds no text a person
       sees beyond what it holds today.
   - `explainer_fold.folded` writes that block right after `END`, and replaces the block of a page
     that has one, so a second fold (`read_questions.revised`) leaves one block. `inside`, `START`,
     `END`, `OPEN`, `CLOSE` and `markdown_of` keep their bytes (criterion 5).
   - Every kind of explainer takes the look through `folded`: the merge page
     (`read_questions.revised`) and `lem task explainer` (`app/tasks/explainer_draft.py:folded`)
     for the criteria, the interview, a question and a plan (criterion 1.5).
   - The builder draws a new page in Chromium at 1400, 375, 390, 430 and 768 px (a phone and a
     tablet, criterion 1.4), as a file, inside a frame with the board's sandbox
     (`board/taskfiles.py:SANDBOX`) and inside a `srcdoc` frame with the Inbox's sandbox
     (`allow-scripts allow-modals`, Plannotator's `HtmlViewer.tsx`), and records in its report
     what the Copy button does in each frame. It shows the page in an agterm overlay too, the
     engine of the Inbox's page view on this Mac, when `agtermctl` can, and says so when it
     cannot.
   - Screenshots of the owner's page made again by the new code, before and after, go to the task
     directory's `media/`.
2. **The board serves the same look, once.** Criterion 1 (the board). Tests after: the case
   follows the shape task 1 gives the module.
   - `src/lem/board/fold_look.py:served` adds the look of task 1's module after the fold's end
     marker only to a page with a fold and a text field and no look block of its own; a page with
     the block goes as stored, so its look is not added twice. `LOOK` leaves `fold_look.py`, and
     its docstring says the new rule. A page stored before this release thus gets the Copy button
     on the board too.
   - Files: `src/lem/board/fold_look.py`, its caller `src/lem/board/taskfiles.py` only if its
     docstring names the old rule.

The tester takes criteria 5 and 6 after both tasks: criterion 5 against the tag of `BEFORE`
through `tests/unit/store/before_tree.py`, as `tests/contract/test_review_read_by_release.py`
does; criterion 6 by rule 2 of the tester's file, first by a break of `page_seen.UNSEEN` in a
throwaway copy.

No documentation task: `skills/lem/prompts/merge.md:73-76` reads between the markdown markers,
whose bytes stay, and no page of `docs/` describes the fold's look.

## Decisions

1. **The look and the Copy button live in a block of their own after the markdown's end marker.**
   It assumes that every reader of the fold reads only between `<!-- lem:markdown -->` and
   `<!-- /lem:markdown -->`: `explainer_fold.markdown_of`, `read_questions.revised`, and the merge
   agent by `skills/lem/prompts/merge.md:73-76`, which reads that text as the Markdown version.
   A style or a button between the markers would land in its read.
2. **The column comes from the page at run time, by the script the board has used since
   2026-12-13.** Lem knows no page's container: the skill writes it (`.container` on the owner's
   page, another name on another). So the 1000 px of criterion 1.3 is that page's own column,
   and the check is "the edges of the page's own sections" (the grilling's obstacle at
   `board/fold_look.py:14-15`, checked).
3. **The text stays in the read-only text area, grown to its text.** A second, visible copy (a
   `<pre>`) would count as seen text for the page check (criterion 6) and would put the story
   twice in the merge agent's read. `<textarea readonly spellcheck="false">` is the tag Lem 0.4.33
   finds (`explainer_fold.py:85-93`).
4. **The Inbox's clipboard is tested before a criterion changes.** The Inbox's frame has no
   `allow-same-origin` and no clipboard permission (Plannotator's `HtmlViewer.tsx`, a code this
   task cannot change). When task 1's builder finds that both ways to copy fail there, criterion
   4 is what the owner gets in the Inbox, and the change of criterion 3 goes through
   `lem decisions criterion`, with its proof.
5. **Old pages keep their stored bytes.** Lem's decision 4 of the shape: a stored page is the
   record of its merge read; the board's served copy gives it the new look.

## Not verified

- The Inbox's page view on a phone (Safari on iOS): the builder has no phone. The agterm overlay
  is WebKit, the same engine, on the Mac.
- A board of Lem 0.4.33 that serves a page of this release adds its old look a second time. Both
  scripts place the folds in the same column; the old style's height of `min(70vh, 40rem)` can
  win over the new one. Only a Mac that runs the old board and a newer `lem` sees it.
