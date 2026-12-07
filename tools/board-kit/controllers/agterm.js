// The board's one act: a click that goes to a task's session (a row's verb, a task's header).
// agterm gives a page served over http no bridge, so the page asks the
// server at the address the click names (data-agterm-to-param): the task's own `/session`, where the
// server selects the task's session in agterm, or opens one first when none carries it, and through
// the tailnet door only opens the one a task lacks; or on a page a joined board relays, that machine's
// session. The server answers with what it did or why not, and with a notice when it did only a
// part. A click takes no second click while its act runs, so a session is never opened or attached
// twice.
//
// What came of the click is a line after what was clicked, an element of the browser's own that the
// server never draws. It lives from the answer until the next click on the same control writes its
// own line, until the row or the panel it stands in leaves the page, or until the owner leaves the
// page; a redraw of its part is none of these:
// - a morph (the stream's refresh of the page, or a push of a row or of the task's frame) keeps it
//   where it is while its place (the panel or the row, `data-task`) still shows its task, and keeps
//   the element that holds the control when the server no longer draws the control (through the
//   tailnet door, the task has the session it lacked), with the line alone in it;
// - a tab of the same task's panel (a frame visit, which empties the frame) puts it after the same
//   control in the frame's new content, and a panel of another task, with no such control, drops it;
// - a page that Turbo keeps for Back (a visit to another view, or a tab's frame visit) keeps no line:
//   the line was said for the page as it was then, and Back does not say it again.
// Each line has an id of its own, which no other element of the page has, so that a morph never takes
// it for an element the server draws.
import { Controller } from '@hotwired/stimulus'
import { session } from '@hotwired/turbo'

const LINE = '[data-js-note]'
const ACT = '[data-action~="agterm#go"]'
let lines = 0

// the task of the place a line or a control stands in: the panel's, or the row's
function taskOf (element) {
  return element.closest('[data-task]')?.dataset.task ?? ''
}

// a morph removes what the server no longer draws: a line, or the element that held the control
// and its line, stays while its place shows the same task
document.addEventListener('turbo:before-morph-element', ev => {
  if (ev.detail?.newElement) return
  const gone = ev.target
  const held = gone.matches(LINE) ? [gone] : [...gone.children].filter(child => child.matches(LINE))
  const kept = held.filter(line => line.dataset.jsNote === taskOf(gone))
  if (!kept.length) return
  ev.preventDefault()
  if (!kept.includes(gone)) gone.replaceChildren(...kept)
})

// a tab of the panel renders the task's frame anew: each line goes after the same control there
document.addEventListener('turbo:before-frame-render', ev => {
  const coming = ev.detail.newFrame
  for (const line of ev.target.querySelectorAll(LINE)) {
    const at = line.previousElementSibling
    if (!at?.matches(ACT)) continue
    const to = at.getAttribute('data-agterm-to-param')
    const twin = [...coming.querySelectorAll(ACT)].find(each => each.getAttribute('data-agterm-to-param') === to)
    if (twin && taskOf(twin) === line.dataset.jsNote) twin.after(line)
  }
})

// the page Turbo keeps for Back holds no line, also when it was taken before a frame's visit rendered
const cache = session.view.snapshotCache
const cached = cache.put
cache.put = function (location, snapshot) {
  for (const line of snapshot.element.querySelectorAll(LINE)) line.remove()
  return cached.call(this, location, snapshot)
}

export default class extends Controller {
  async post (to) {
    const reply = await fetch(to, { method: 'POST', cache: 'no-store' })
    let answer = null
    try { answer = await reply.json() } catch { /* the server said no JSON */ }
    if (!reply.ok) throw new Error(answer?.error?.why ?? answer?.said ?? `the server answered ${reply.status}`)
    return answer
  }

  async go (ev) {
    if (!ev.params.to) return
    ev.preventDefault()
    const at = ev.currentTarget
    if (at.hasAttribute('data-js-pending')) return
    at.setAttribute('data-js-pending', '')
    at.setAttribute('aria-disabled', 'true')
    if ('disabled' in at) at.disabled = true
    try {
      const answer = await this.post(ev.params.to)
      const said = answer?.notice ?? answer?.said
      if (said) this.note(at, said)
    } catch (err) {
      this.note(at, `It did not go: ${err?.message ?? err}`, true)
    } finally {
      at.removeAttribute('data-js-pending')
      at.removeAttribute('aria-disabled')
      if ('disabled' in at) at.disabled = false
    }
  }

  // what came of the click, in a line of its own after what was clicked, which names its place's task
  note (at, text, bad = false) {
    const next = at.nextElementSibling
    let place = next
    if (!next?.matches(LINE)) {
      lines += 1
      place = document.createElement('span')
      place.id = `act-line-${lines}`
      at.after(place)
    }
    place.setAttribute('data-js-note', taskOf(at))
    place.className = 'bl-note'
    place.textContent = text
    place.classList.toggle('bad', bad)
  }
}
