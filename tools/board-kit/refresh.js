// What Turbo does with the stream's refresh (a morph of the page into its new version), set right for
// the board in four places.
import { registerAdapter, renderStreamMessage, session } from '@hotwired/turbo'

// A refresh the stream or its poll asked for: the next visit of the page's own address with action
// `replace` is that refresh. A visit the owner started (the backlog's filter, `?only=stale`, also a
// `replace`) is never marked, and fails as Turbo has it.
const REFRESH = Symbol('lem refresh')
let asked = false

// A visit of the task's frame with data-turbo-action="advance" moves the address, and Turbo keeps the
// address before it as the page it rendered last (hotwired/turbo#1214, open in 8.0.23). The stream's next
// refresh was then no page refresh to Turbo: it replaced the whole body in place of a morph, and an open
// card's frame loaded again without the owner's choice and words (trial R6, 2026-11-26). The page shows
// what its address renders, so a refresh first names that address as the page rendered last.
// Both happen when Turbo renders the refresh, never at its event: the stream controller may hold the
// refresh and drop it (controllers/stream.js), and a dropped refresh would leave the owner's next visit
// of the same address marked as a refresh.
document.addEventListener('turbo:before-stream-render', ev => {
  if (ev.detail.newStream?.action !== 'refresh') return
  const render = ev.detail.render
  ev.detail.render = stream => {
    asked = true
    if (session.view.lastRenderedLocation.href !== location.href) session.view.lastRenderedLocation = new URL(location.href)
    return render(stream)
  }
})

// A click that loads a task's panel (the task's frame starts its fetch, controllers/stream.js) cancels the
// refresh visit that runs, since that visit read the page's address before the click, and its render
// would put the old address's panel back in the frame or the old address in the browser (the
// measurement of 2026-11-29: 5 of 9 clicks lost). The stream asks with `lem:cancel-refresh`, and learns
// that a visit was cancelled from the event's default being prevented, so that the page owes a change.
document.addEventListener('lem:cancel-refresh', ev => {
  const visit = session.navigator.currentVisit
  if (!visit?.[REFRESH] || visit.state !== 'started') return
  session.navigator.stop()
  ev.preventDefault()
})

// A refresh that finds no server (no answer, or a server error: the server stops or starts again behind
// the tailnet door, which then answers 502 with no body) made Turbo load the address as a new page, and
// the owner saw the door's blank page in place of the board (trial R6, 2026-11-26). Such a refresh ends as
// failed and the page stays as it is; the stream hears it (`lem:refresh-failed`), says "reconnecting" and
// reads the page again once the server answers. A refresh the server answers for good (a 404 for a
// workspace taken off the list) shows the board's own page of it, as every other visit does.
const NO_ANSWER = new Set([0, -1])
const NOT_HTML = -2

function lost (status) {
  return NO_ANSWER.has(status) || status >= 500
}

// Turbo drops a refresh that comes due while a visit still loads (`Session.refresh` visits only with no
// `navigator.currentVisit`, 8.0.23), and the stream asks for it once. So a change that came while the page
// read an older version of itself never reached the page until the next change: a page that read itself
// just before the server stopped stayed "live" and never tried the stopped server (the lost-server case of
// tests/browser/test_close_refresh.py, which failed under load, 2026-11-29). Such a refresh is kept, and
// the page reads itself again when that visit ends, failed or not, with a refresh of its own. Turbo
// debounces the refresh and binds it when its period is set, so the period is set again to bind this one.
let owed = false
const turboRefresh = session.debouncedRefresh
session.debouncedRefresh = function (...args) {
  if (this.navigator.currentVisit) owed = true
  return turboRefresh.apply(this, args)
}
const { pageRefreshDebouncePeriod } = session
session.pageRefreshDebouncePeriod = pageRefreshDebouncePeriod
// A push of the parts that changed, rendered while a visit loads, is owed the same refresh: the visit then
// renders the page as the server drew it before the push, and morphs the pushed parts back to their old
// text (the part case of the same test). Only a push Turbo renders owes it, not one the stream controller
// drops (controllers/stream.js), as with the mark of a refresh above.
document.addEventListener('turbo:before-stream-render', ev => {
  if (ev.detail.newStream?.action !== 'replace') return
  const render = ev.detail.render
  ev.detail.render = stream => {
    if (session.navigator.currentVisit) owed = true
    return render(stream)
  }
})
document.addEventListener('turbo:load', () => {
  if (!owed) return
  owed = false
  renderStreamMessage('<turbo-stream action="refresh"></turbo-stream>')
})

const browser = session.adapter
registerAdapter(Object.assign(Object.create(browser), {
  visitStarted (visit) {
    if (asked && visit.action === 'replace' && visit.location.href === location.href) visit[REFRESH] = true
    asked = false
    return browser.visitStarted.call(this, visit)
  },
  visitRequestFailedWithStatusCode (visit, statusCode) {
    const failed = status => {
      if (!lost(status)) return browser.visitRequestFailedWithStatusCode.call(this, visit, statusCode)
      visit.fail()
      document.dispatchEvent(new CustomEvent('lem:refresh-failed', { detail: { status } }))
    }
    if (!visit[REFRESH]) return browser.visitRequestFailedWithStatusCode.call(this, visit, statusCode)
    if (statusCode !== NOT_HTML) return failed(statusCode)
    // Turbo says only "not HTML" of an answer with no HTML in it (the door's 502): its status says which
    visit.request.response.then(response => failed(response.status), () => failed(0))
  }
}))
