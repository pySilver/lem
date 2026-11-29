// The one script of the served board (lem serve): Turbo, which visits the board's pages and morphs
// in the parts of a page, or the whole page, that the server sends when the workspace changed, the board's Stimulus
// controllers, each with one job, the markdown reader of entry.js, and what refresh.js sets right in a
// page refresh. esbuild bundles it into one classic script, vendor/board-app.js.
import './entry.js'
import * as Turbo from '@hotwired/turbo'
import './refresh.js'
import { Application } from '@hotwired/stimulus'
import { CONTROLLERS } from './controllers/index.js'

// An attribute named data-js-* is the browser's own state (an open drawer, an item the filter hides,
// the backlog's cursor), which the server never renders: a morph keeps it. So does the `open` of a
// <details>, which the owner opened or closed.
document.addEventListener('turbo:before-morph-attribute', ev => {
  const { attributeName } = ev.detail
  if (attributeName.startsWith('data-js-') || (attributeName === 'open' && ev.target.localName === 'details') ||
    (ev.target.localName === 'turbo-frame' && FRAME_OWN.has(attributeName))) ev.preventDefault()
})
document.addEventListener('turbo:before-morph-element', ev => {
  // An element the browser drew from the server's text (a markdown artifact, data-keep: its file's
  // path, time and size) stays as it is while its key is the same: the server's version holds the text,
  // and the page's holds what it rendered. So does the step of a session's card (its page id), whose
  // frame holds the owner's choice and words while the card waits. A card that no longer waits comes
  // with no key, so on every board, the one that took the answer too, the frame gives way to the
  // server's line of what was taken.
  const next = ev.detail?.newElement
  // The writable box keeps the owner's words until the matching form leaves the page.
  if (ev.target.matches('input[type="text"][id], textarea[id]') && ev.target.id === next?.id &&
      ev.target.value !== ev.target.defaultValue) ev.preventDefault()
  const keep = ev.target.dataset?.keep
  const coming = next?.dataset?.keep
  if (keep && coming === keep) ev.preventDefault()
})
// A push of the stream morphs parts of the page, a Turbo Stream `replace` with `method="morph"` for each.
// Turbo renders each part on its own, so a badge of the sidebar and its twin in the phone's bar would
// change one after the other; the parts of one push go in together instead, at the first one's render:
// the stream's message puts all its parts in at once, and each says `turbo:before-stream-render` before
// any renders. And Turbo says `turbo:morph` only after a morph of the whole page, after which the board's
// controllers redo their work (the search filters its rows again, the clock prints the new times, the
// cursor and the columns mark again), so a push ends with it too.
let push = null
document.addEventListener('turbo:before-stream-render', ev => {
  const part = ev.detail.newStream
  if (part?.action !== 'replace' || part.getAttribute('method') !== 'morph') return
  if (!push) {
    const parts = []
    push = parts
    queueMicrotask(() => { if (push === parts) push = null })
  }
  const parts = push
  parts.push([part, ev.detail.render])
  ev.detail.render = async () => {
    if (parts.done) return
    parts.done = true
    // each render's morph runs at its call, so all parts change before anything else of the page runs
    await Promise.all(parts.map(([each, render]) => render(each)))
    document.dispatchEvent(new CustomEvent('turbo:morph', { detail: { pushed: true } }))
  }
})

// The attributes Turbo puts on the task's frame after it navigated (src, complete, busy) are its own:
// the server renders the frame without them, and a morph that took them away would make it load again.
const FRAME_OWN = new Set(['src', 'complete', 'busy', 'aria-busy'])

// A menu of the page (a <details data-menu>, the switcher of the workspaces) closes at a click
// anywhere else, as a menu does; Escape closes it too (the hotkeys controller).
document.addEventListener('click', ev => {
  for (const menu of document.querySelectorAll('details[data-menu][open]')) if (!menu.contains(ev.target)) menu.open = false
})

window.Turbo = Turbo
const app = Application.start()
for (const [name, controller] of Object.entries(CONTROLLERS)) app.register(name, controller)
