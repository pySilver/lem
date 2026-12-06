# Images open in an overlay

careful: no, because no task changes what a topic of `flow.topics` guards: the change is the board's view of a task's pictures (templates, `board.css`, the board kit's script), it writes no record, pushes nothing and reads no setting; the nearest topic, "A change bends a ruling of the owner", is kept: PhotoSwipe is the well-known library the ruling of 2026-11-23 asks for, and its controls draw the board's own Font Awesome icons (ruling of 2026-11-21).

The owner's ask, his interview and the outcome are in the task's `task.md`; the criteria below are
his approval 1, word for word.

## Acceptance criteria

Size: full, because four places of the board change, a library joins the board's bundle, and a browser test changes.

1. A click on a picture of a task on the board opens it large in PhotoSwipe over the same page, and no new tab or window opens. This holds in the four places that show a picture: the Images card, the Before and After pairs of "What we are building", a picture in the Files tab, and a picture inside a markdown document of the Files tab. Example: a click on `media/form-after.png` in the Before and After pair opens it over the task's Overview, and the browser still has one tab.
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_pictures.py::test_a_picture_opens_over_the_board_in_each_of_the_four_places_and_no_tab_opens` in `tests/browser/test_pictures.py`
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_panel_parts.py::test_a_pair_of_wide_pictures_sits_side_by_side_in_its_card_and_fits_a_phone` in `tests/browser/test_panel_parts.py`
2. In the open picture, a swipe or an arrow key goes to the other pictures of the same card or document, in their order on the page; a picture alone opens with no way to another. Example:
   1. The pair shows `media/form-before.png` and `media/form-after.png`.
   2. He clicks `media/form-after.png`, and it opens.
   3. The left arrow key shows `media/form-before.png`.
   4. A picture alone in the Files tab opens with no arrow controls.
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_pictures.py::test_the_arrows_go_through_the_pictures_of_the_card_in_their_order_and_one_alone_has_none` in `tests/browser/test_pictures.py`
3. The open picture closes with Escape, a swipe down on a phone, or its close control, and the board is as it was: the same tab, the same task, the same place on the page. Example: he scrolls the Overview to the Images card, opens a picture, presses Escape, and sees the Images card where it was.
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_pictures.py::test_escape_and_the_close_control_close_the_picture_and_leave_the_board_where_it_was` in `tests/browser/test_pictures.py`
4. An open picture stays open when the board refreshes itself. Example: a picture of the task is open while the task's state changes and the board redraws the panel; the picture is still open after it.
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_pictures.py::test_an_open_picture_stays_open_while_the_board_redraws_the_panel_and_refreshes` in `tests/browser/test_pictures.py`
5. On a phone, the open picture zooms with a pinch and a double tap. Example: at 390 px wide, a double tap on `media/form-after.png` zooms it in, and a second double tap zooms it out.
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_pictures.py::test_on_a_phone_a_double_tap_zooms_the_picture_in_and_out_and_a_swipe_down_closes_it` in `tests/browser/test_pictures.py`
6. Before a click, a picture on the board is as wide as its column at most and no taller than the visible screen, with its proportions kept, on a desktop and at a phone's width. Example: a phone screenshot of 1170×2532 in a column 600 px wide, in a window 900 px high, shows at most 900 px tall and about 416 px wide, whole, with no scroll inside it; today it shows about 1300 px tall.
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_picture_fits.py` in `tests/browser/test_picture_fits.py`

## How it works

A click on any picture link of the board (`a.pic`) goes to one controller, which finds the
picture's gallery and opens PhotoSwipe on it.

```mermaid
flowchart TD
  A["He clicks a picture on the board"] --> B{"Is the picture inside a document?"}
  B -->|"yes"| C["The gallery is the pictures of that document"]
  B -->|"no"| D["The gallery is the pictures of its card, outside the card's documents"]
  C --> E{"More than one picture?"}
  D --> E
  E -->|"yes"| F["PhotoSwipe opens it, with arrows to the others"]
  E -->|"no"| G["PhotoSwipe opens it alone, with no arrows"]
  F --> H["Escape, a swipe down or the close control"]
  G --> H
  H --> I["The board shows the same tab, task and place"]
```

## Tasks

1. **A picture opens in PhotoSwipe over the board** (criteria 1 to 5). PhotoSwipe joins
   `tools/board-kit/package.json` at a pinned version and is bundled into `board-app.js` with its
   own stylesheet, so no page loads it from the network. One new controller, registered in
   `tools/board-kit/controllers/index.js`, takes a click on each `a.pic` of the page and opens
   PhotoSwipe on the gallery the chart above shows, in the order of the page, at the clicked
   picture. The links lose `target="_blank"`: the Images card (`templates/task/overview.html`), the
   `picture` macro (`templates/task/shared.html`), and the markdown reader's `image` renderer
   (`tools/board-kit/entry.js`); the Files tab's picture (`templates/task/artifacts.html`) gets the
   `pic` class, so that the controller and task 2's rules reach it. The `href` stays the
   picture's full-size address. The obstacles the grilling found, each checked in the code:
   - *The size*: PhotoSwipe needs each picture's width and height, and `Picture`
     (`src/lem/board/inputs/task/cards.py:42-48`) has neither. The controller reads them in the
     browser at the click: `naturalWidth` and `naturalHeight` of each picture of the gallery,
     after `decode()` of the ones that have not loaded yet (they load lazily).
   - *The board's own keys*: Escape closes the task (`data-hotkey="Escape"`,
     `templates/task/head.html:6`), and `controllers/hotkeys.js` and the panel's J and K act on
     the whole window. While a picture is open, no key reaches them: Escape closes the picture
     only, and the arrows move in the gallery only. The chart's large view does the same for its
     dialog (`controllers/chart.js`, its keydown listener).
   - *A refresh*: the board redraws parts by a Turbo stream and refreshes the page by a morph.
     PhotoSwipe's root stays outside every part the stream pushes
     (`tests/unit/board/pages/test_permanent_outside_parts.py` says why one inside is replaced),
     with an id and `data-turbo-permanent`, as the chart's dialog has, and the open gallery holds
     its own list of pictures, so a redraw of the links under it does not close it.
   - *The icons*: PhotoSwipe's arrows, close and zoom controls draw icons of the board's
     Font Awesome set that `tools/board-kit/icons.mjs` lists already (`chevron-left`,
     `chevron-right`, `xmark`, and one for the zoom), through the board's `icon()` helper, so the
     build needs no new icon and no Pro download (`--keep-icons`).
   - *The colors*: PhotoSwipe's own variables take the board's tokens in `board.css`.
   - *The network*: `build.mjs` says in its header that it fails on an address a page would load,
     and today it only prints one (`build.mjs:62-68`). It fails then, once the builder has seen
     that the bundle of `main` holds no such address; when it holds one, the builder files a
     backlog item instead and the build stays as it is.
   The browser test that pins the new tab (`tests/browser/test_panel_parts.py:162`) changes: a
   click opens the picture in PhotoSwipe, and the page keeps one tab. Rebuild `board-app.js` with
   the `[built]` command of `.lem/settings.toml`.
   Files: `tools/board-kit/package.json`, `package-lock.json`, `build.mjs`, `entry.js`,
   `controllers/index.js`, a new controller in `tools/board-kit/controllers/`,
   `skills/lem/assets/vendor/board-app.js`, `skills/lem/assets/board.css`,
   `src/lem/board/templates/task/overview.html`, `shared.html`, `artifacts.html`,
   `tests/browser/test_panel_parts.py` and a browser test for each of criteria 1 to 5.
2. **A picture fits its place before a click** (criterion 6). In `skills/lem/assets/board.css`,
   each `a.pic` picture is at most the width of its column and at most the height of the visible
   screen, with its proportions kept: a tall phone screenshot gets narrower, and the rules
   `.pair a.pic img { width: 100% }` give way to the height limit. A picture smaller than its
   column keeps its own size. This holds in the four places and in a document's figure, on a
   desktop and at 390 px. Files: `skills/lem/assets/board.css`, a browser test in
   `tests/browser/`.
3. **The board kit's documents say what the bundle holds.** The change makes three texts false:
   the banner of `tools/board-kit/build.mjs` (the libraries of the bundle: add PhotoSwipe and its
   license), the `description` of `tools/board-kit/package.json`, and `tools/board-kit/README.md`
   (the bundle's libraries, and the controllers it lists near line 49, which gain the new one).
   No page of `docs/` says how a picture opens (`grep` of "new tab", "picture" and "full size" in
   `docs/*.md`, `README.md` and `landing/`); the builder checks `docs/board.md` once more.

## Decisions

- **The size of a picture is read in the browser, not by the server.** One path serves all four
  places: the markdown reader draws its pictures in the browser and has no size from the server,
  and a gallery holds a few pictures (the load: "a few for each task"). The other way, Pillow on
  the server (the app's library for a picture's size, `AGENTS.md`), would add two fields to
  `Picture` and a size map to each document's media; the app reads no size in this change.
- **Every picture the board's markdown reader draws opens in PhotoSwipe**, also outside the four
  places of criterion 1: the outcome of "What we are building", the Criteria tab
  (`src/lem/board/views/criteria/sheet.py:20`), the merge review and a breaker's finding. One
  reader draws them all (`templates/parts.html`, macro `document`), the outcome in `task.md` says
  "each picture of a task on the board", and a picture that still opened a new tab in one card
  would be the same defect.
- **A document is a gallery of its own.** In "What we are building", a picture of the outcome's
  text and the Before and After pairs under it are two galleries: criterion 2 says "the same card
  or document", and the document is the nearer of the two.
- **A picture smaller than its column is not made larger** (criterion 6, "at most"): a small
  picture made wider would blur.
- **The build fails on an address** only when today's bundle holds none: the header of
  `build.mjs` already says that it fails, so the change makes the code agree with its comment.

## What this plan does not verify

- A real phone: the browser tests run Chromium at a phone's width with touch, which shows the
  double tap and the swipe down; a pinch on glass is PhotoSwipe's own, and no test here can make
  one.
- The Mac's agterm overlay: the board in agterm's window is the same page as in Chromium.
