# board-kit

Builds the browser's files of Lem's board into `skills/lem/assets/vendor/`:

- `board-app.js`, the one script of the board that `lem serve` renders (`app.js`): Turbo, which visits
  the board's pages and morphs in each part of a page that the server's stream sends when the
  workspace changed (or the whole page, when the stream sends a refresh); Stimulus and the board's controllers (`controllers/`); and the markdown reader
  of `entry.js` (`marked`), which shows an artifact's text with its links checked and its raw HTML as
  text; and PhotoSwipe with its stylesheet, which shows a task's pictures over the board. `refresh.js` sets four things right in Turbo's page refresh: a refresh after a frame moved the
  address morphs the page and does not replace it, a refresh that finds no server leaves the page
  as it is, a click that loads a task's panel cancels a refresh visit that runs, and a refresh or a
  push of parts that comes while a visit loads is paid with a refresh when that visit ends. `loading.js`
  draws the two "Loading ..." signs that the stream controller puts up: on a clicked card until its
  panel is in, and over the board of a tab shown again until the page it missed renders.
- `board-icons.json`, the Font Awesome icons the board shows, each as an SVG symbol's `viewBox` and
  body, which the server puts into each page it renders as one `<svg>` of symbols.
- `pele.js`, Pele's MIT-licensed browser distribution, with its license beside it. The first
  fenced `mermaid` block loads it from the same asset folder as the board kit. The chart
  controller fits the drawing and opens it large. The SVG takes its colors from the page.

The script is one classic script (iife), and nothing in it loads from the network. The board's look is
`skills/lem/assets/lem.css` and `board.css`, which the server sends as they are.

```bash
npm --prefix tools/board-kit ci          # Turbo, Stimulus, marked, PhotoSwipe, Pele and esbuild, from the public registry
npm --prefix tools/board-kit run build   # writes the assets; FA_SVGS names the icons' folder
```

The icons come from the Font Awesome Pro download (`FA_SVGS`, by default
`~/Downloads/fontawesome-pro-6.7.2-web/svgs`), only the ones `icons.mjs` lists. The built files
are committed: people who install the plugin never run this. Pass `-- --keep-icons` to the
build command when the icons stay the same and the Pro download is unavailable.

## A controller

A controller has one job. It is a file in `controllers/`, a Stimulus controller as its default
export, and one line in `controllers/index.js` that names it as the pages' `data-controller` says it.
What the browser alone knows (an open drawer, the backlog's cursor, a row the filter hides) it keeps in
an attribute named `data-js-*`, which a morph leaves as it is (`app.js`). An element it adds to a part
that the server redraws has an id the server never renders, and a way of its own through a morph
(`loading.js`, `controllers/agterm.js`). What the server should
render too goes into the cookie of `controllers/prefs.js`. Then `npm --prefix tools/board-kit run build`. The sources
are in JavaScript Standard Style: `npx eslint . --fix` at the root of the checkout, after `npm ci` there.

## The panel of a task

A task opens in `<turbo-frame id="task">` (`board/templates/fragment.html`). Its controllers: `panel` (it marks the
task's card while it is open, and expands the panel), `splitter` (the grip, whose width goes into the
cookie), `tip` (the hover of the time card), `artifacts` (the groups folded and the list's scroll,
kept for the task while the page lives), `markdown` (a document rendered from the `<template>` the
server fills, with its tables in a box that scrolls sideways, its pictures from the task's media
folder, GitHub's alerts as callouts and its charts drawn, kept through a refresh while its text is the
same: `data-keep` in `app.js`), `chart` (a chart fit to its box, whole and never larger than drawn, or
sideways in its box when its words would be too small; a click opens it over the whole window, where
it pans and zooms) and `copy`. One more, `pictures`, stands on the page's body and reaches the panel:
a click on a task's picture opens it large over the board in PhotoSwipe, with the pictures beside it
as its gallery, and no key reaches the board's own until it closes.

## The update of Lem

`update` stands on the overlay `#update` of each page (`board/templates/update.html`), which
`data-turbo-permanent` keeps through a morph. A click on the sidebar's Update (`data-update-open`)
opens it and fills its body from `GET /api/update`: the notes of each newer release, the commands
of the update and the confirm. The confirm posts the release and the plan's digest to
`/api/update`, and the server starts `lem update` and answers with its attempt. The overlay then
reads `GET /api/update/state` every 2 seconds and shows the record of that attempt alone. Escape
or a click beside the box closes it, and while it is open no key reaches the board.

## What only agterm does

The board takes two acts: a click that goes to a task's session, and the update of Lem on the owner's
confirm (`controllers/update.js`). For the first, agterm gives a page served over http no
bridge, so the `agterm` controller asks the server: a page the server drew for this Mac posts to
`/HOST/WORKSPACE/tasks/SLUG/session`, and the server selects the task's session, or opens one first when
none carries it. Through the tailnet door the same address only opens the session a task lacks, at the Mac.
On a page a joined board relays, the click posts to `/PEER/WORKSPACE/agterm/SESSION`, and this Mac attaches
that machine's session.

The answer shows as a line after what was clicked, an element of the browser's own that the server never
draws. A morph of the page or of a part keeps it while its panel or its row shows the same task, a tab of
the same task's panel puts it after the same button in the frame's new content, or in the element that
held the button when the server no longer draws it, and the page that Turbo keeps for Back holds none
(`controllers/agterm.js`).
