# Four small fixes of the board's look

careful: no, because the change is the board's CSS, three of its templates and the search's controller; none of them writes a record, a setting, a branch or a pull request, or touches a landing, a hook or the plugin's loading, so no sentence of `flow.topics` is in reach, and no product code copies it.

## Acceptance criteria

Size: full, because four separate layout rules of the board change, each on the desktop and the phone.

1. Each blocked note in the sidebar shows one line, and a tap or a click on it opens its full text; a second tap or click folds it again. The task's link in the note still opens the task.
   1. Lem-proposes-the-split is blocked, so its note is in the sidebar.
   2. The note shows "Blocked: Lem-proposes-the-split began on Lem 0.4.26, and…" on one line.
   3. A tap on that line shows the whole note, with the /lem drop and /lem resume lines and its link.
   - no test: a layout of the board's sidebar and a fold in the page, no topic: the change is `sidebar.html` and `board.css`, and writes no record, setting, branch or pull request; the pictures `media/sidebar-desktop-folded-after.png`, `media/sidebar-desktop-open-before.png` and `media/sidebar-desktop-open-after.png`, and `media/drawer-phone-folded-after.png` on the phone, prove it
2. With three blocked notes, all opened, the notes box scrolls inside itself so that Tasks, Waits for you, Backlog and Activity show without a scroll of the sidebar, on a desktop window 917 px high and on a phone 390 by 844 px.
   - no test: a layout of the board's sidebar, no topic: the change is the notes' box in `board.css` and the `edges` controller on it in `sidebar.html`; the pairs `media/sidebar-desktop-open-before.png` with `media/sidebar-desktop-open-after.png` and `media/drawer-phone-open-before.png` with `media/drawer-phone-open-after.png` prove it
3. On a phone, an explainer in the task panel's Artifacts tab shows in a box as tall as the screen that scrolls inside itself, as the whole-window explainer page does: on a phone 390 px wide, explainer-criteria-1.html of a task fills the screen under the tab's head, where today it shows in a box about 150 px high.
   - no test: a layout of the task panel's Artifacts tab on a phone, no topic: the change is one rule of `board.css`; the pairs `media/explainer-375-scrolled-before.png` with `-after.png`, the same at 390 and 430, and `media/explainer-desktop-before.png` with `-after.png` for the desktop that stays, prove it
4. On a desktop, the key of each view stands at the right edge of its row, whether or not the row has a count: the `A` of Activity lines up under the `B` of Backlog, and the `B` stays there when the board has no backlog count.
   - no test: a layout of the board's view rows, no topic: the change is one rule of `board.css`; the pair `media/views-keys-before.png` and `media/views-keys-after.png` proves it
5. On a phone, the search shows a round × button in place of the `Esc` label, and a tap on it closes the search; on a desktop the `Esc` label shows and no × button.
   - no test: the search's look and its close on the board, no topic: the change is `search.html`, `board.css` and the search's controller, which closes the box in the page and writes nothing; the pairs `media/search-phone-before.png` with `media/search-phone-after.png` and `media/search-desktop-before.png` with `media/search-desktop-after.png` prove it

## Tasks

1. **The sidebar: blocked notes fold to one line, their box scrolls, the view keys line up** (criteria 1, 2 and 4). Tests after: each is a layout of the board that reaches no topic, so its proof is the builder's pair of pictures, and the tester writes the `no test` lines once the pictures exist.
   - Files: `src/lem/board/templates/sidebar.html`, `skills/lem/assets/board.css` (the sidebar's part, its phone rules, the fade rules of `.wlist`), and only if the template cannot tell a blocked note by `notice.kind`, `src/lem/board/views/frame/notices.py` with `src/lem/board/inputs/sidebar.py`.
   - A blocked note is a `<details>` whose `<summary>` is the one line: its icon, "Blocked:" and the note's own text, cut with an ellipsis where the sidebar's width ends, and a chevron that turns when it opens, as the artifacts tree's `.chev` does. Open, it shows the whole text and the task's link. The link stays out of the `<summary>`, so a tap on it opens the task and does not fold the note. The board's morph keeps the `open` of a `<details>` (`tools/board-kit/app.js`), so a push does not fold an opened note.
   - The demo notice stays as it is today, whole and outside any fold.
   - `.notices` becomes the second part of the sidebar that shrinks and scrolls inside itself, beside `.wlist`, with the `edges` controller and the same fade at a cut edge. The views, their four rows and the foot stay `flex: none`, so the sidebar still never scrolls as a whole; the comment over `.side` says so with the notes in it.
   - A view's `kbd` takes `margin-left: auto` when no count stands before it, so `A`, and `B` with no backlog count, stand at the right edge with `T` and `W`.
2. **The explainer on a phone fills the screen** (criterion 3). Tests after, for the reason of task 1.
   - Files: `skills/lem/assets/board.css`, the phone rules of the panel (`@media (max-width: 700px)` with `.app .av-body.frame`).
   - On a phone, `.av-body.frame` stops taking its height from the flex column (`flex: 1; min-height: 0`, which leaves the iframe at the browser's 150 px) and is the screen's height less the sticky tab row (`.ptabs`), so the tab row stays in sight over it once the panel scrolls to the frame. The iframe scrolls inside itself, as `.ex-frame` does on the whole-window page. The desktop stays as it is.
3. **The phone's search closes with a round ×** (criterion 5). Tests after, for the reason of task 1.
   - Files: `src/lem/board/templates/search.html`, `tools/board-kit/controllers/search.js`, `skills/lem/assets/board.css` (the search's part), and `skills/lem/assets/vendor/board-app.js` rebuilt with `npm --prefix tools/board-kit ci && npm --prefix tools/board-kit run build -- --keep-icons`.
   - A `<button>` with the `xmark` icon and the label "Close the search" stands in `.search-field` after the `<kbd>Esc</kbd>`. Under 700 px the button shows, round, and the `kbd` hides; at 700 px and over the `kbd` shows and the button hides.
   - The tap does what `Esc` does: `close(true)`, which empties the field and gives the focus back. Enter while the × has the focus closes the search too, and opens no result.

## Decisions

- The folded line is the note's own text, cut where the width ends, so criterion 1's example stays true at any width: at the usual 200 px it ends at about "Blocked: Lem-proposes-th…". The chevron is the sign that it opens, which two personas asked for (`cards.md`, 1a, O1b).
- Only blocked notes fold; the "Demo data" notice stays whole, so the owner always tells example tasks from real ones (O4a).
- The notes' box fades at a cut edge, as "Waits for you" does, so a note under the box's edge has a sign (2a).
- The explainer's box is the screen less the tab row, which stays in sight (O2a, 3a). Its pictures are taken at 375, 390 and 430 px, the widths of `task.md` (O5a).
- The × does what `Esc` does on the desktop, one behavior on both screens (5a), and Enter on the focused × closes (O6a).
- The checks of criteria 1 and 2 use made-up blocked tasks: Lem 0.4.28 clears the old hold of lem-proposes-the-split when it reads it, so the real task may have no note by then (O3a). The criterion's example keeps its words.

## What it will not verify

- No browser of a real phone: the phone pictures come from a desktop Chromium with the phone's size, touch and scale set.
- No new test: no criterion reaches a topic or the two-release rule (rule 2 of "The rules of a test" in `agents/lem-tester.md`). The builders run the browser case files of the screens they touch, `tests/browser/test_room.py`, and for task 2 `tests/browser/test_explainers.py`, to show that nothing they hold breaks.
