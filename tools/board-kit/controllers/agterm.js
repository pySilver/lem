// The board's one act: a click that goes to a task's session (a row's verb, a task's header, the
// card of a session's question). agterm gives a page served over http no bridge, so the page asks the
// server at the address the click names (data-agterm-to-param): the task's own `/session`, where the
// server selects the task's session in agterm, or opens one first when none carries it, and through
// the tailnet door only opens the one a task lacks; or on a page a joined board relays, that machine's
// session. The server answers with what it did or why not, and with a notice when it did only a
// part. A click takes no second click while its act runs, so a session is never opened or attached
// twice.
import { Controller } from '@hotwired/stimulus'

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

  // what came of the click, in a note of its own after what was clicked
  note (at, text, bad = false) {
    const place = at.nextElementSibling?.matches('[data-js-note]') ? at.nextElementSibling : document.createElement('span')
    place.setAttribute('data-js-note', '')
    place.className = 'bl-note'
    at.after(place)
    place.textContent = text
    place.classList.toggle('bad', bad)
  }
}
