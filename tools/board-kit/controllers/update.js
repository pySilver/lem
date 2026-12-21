// The update of Lem from the board (update.html; the server's side is board/acts/update.py). A click on
// the Update button of the sidebar's notice (data-update-open, which stands outside the overlay and is
// caught by a click on the document) opens the overlay and fills its body from GET /api/update: the
// notes of each newer release, the commands of the update and the confirm "Update to NUMBER". That read
// waits longer than the server may take for it (data-update-wait-value, the server's read of the
// installs, which runs Codex's lists), so the server's own words come, never the browser's. Nothing
// installs before the confirm: an overlay closed with no confirm started nothing. Each read takes a
// number, which a read of the body, the confirm and a full load move on, and only a reply of the newest
// number writes the body: a late answer or error of an earlier open changes nothing. While a confirm's
// POST waits, an open reads nothing and keeps the confirm's body: no second confirm can start, and the
// POST's answer or failure shows on the body in view. A failure stays in view until the overlay closes,
// and the first open after it, also after a failure that came while the overlay was closed, reads the
// offer as it is now with the failure's words over it once; an open whose read loses or ends in an
// error leaves them to the next one. The body holds one copy of those words: a failed retry takes the
// place of the earlier one.
//
// The confirm POSTs the release and the plan's digest the body showed, and the server answers with the
// attempt of the update it started, or of the update that runs (one runs at a time). The overlay then
// reads GET /api/update/state every POLL_MS and shows the update's record only when its attempt is
// that one, and "The update starts." until the record first names it: the id can come before the
// record. Once the overlay saw its attempt, a record that names another one, or none (an update started
// in a terminal took its place), ends the reads: the overlay follows no attempt, says that it cannot
// show how its update ended and that the board's notice shows where each install stands now (the
// notice has no Update button when no update is due). Each step shows its command and its state; a failed
// step shows the words its command printed, the steps after it are "not run", and the overlay stays
// there, whatever release a board answers with. A refusal shows in its words; on `update-changed` the
// body is read again, with its own confirm. After the step of Lem's app, or after a run with no such
// step that ended done while the board still answers as an older release (the app was at the new
// release already, and the old board waits for its merges), the board restarts on the new release
// once its merges end, and the overlay says so while the old board answers with merges. The page
// reloads only once every step ended done, a board answers as the new release and its notice rests
// on the installs after the update (`noticed`). Once the run ended, the state's `advice` (what
// `lem update` says of a Codex conversation that was open during it, app/update/codex_resume.py) shows
// under the steps, after a failed step's words and the line of the stop. At an end with advice, done or
// stopped, the overlay keeps the advice in view, opens again when it was closed, and reloads the page
// when it closes; only a done end whose advice the developer saw and closed reloads the page at once.
// When no board answers for WAIT_MS, or the old board still answers WAIT_MS after the overlay first
// saw it due to restart with no merge of its own, the overlay says that the board did not restart and
// gives the command that starts it.
//
// The overlay is permanent (data-turbo-permanent), so a push or a refresh of the page, which an
// update's record moves, keeps what it shows. So does a visit to another page of the board, which
// disconnects and connects the same controller: its read numbers, the hold of a waiting confirm, the
// words of a failed one and the attempt it follows stay as they were, and the reads of that attempt go
// on. A full load does not keep it: Turbo makes one when the board restarts on a changed build, since
// each asset address names the build (data-turbo-track="reload"). So the attempt the overlay follows
// waits in the tab's session storage (KEPT) until it needs no more reads, and a full load takes it up
// again, the overlay open when it was open; a kept attempt that the record no longer names is dropped.
// Its open state is data-js-open. While it is open, Escape closes it and no key reaches the board
// behind it. An update it follows goes on being read while the overlay is closed, and a click on
// Update again shows its steps; once it stopped with no advice, at a failed step or a refusal, a click
// on Update again reads the body anew, with its confirm.
import { Controller } from '@hotwired/stimulus'

const POLL_MS = 2000
const ASK_MS = 5000
// the read of GET /api/update waits the server's own longest (its wait value, in seconds) and this
// much more, so that a slow server's answer, with its own words, comes before the read stops
const MARGIN_MS = 15000
const WAIT_MS = 120000
const STATES = { waits: 'waits', runs: 'runs', done: 'done', failed: 'failed', 'not run': 'not run' }
const ENSURE = 'lem serve ensure'
// the key of the followed attempt in the tab's session storage: the page of the next release reads it at
// the full load after the board restarted, so its form is kept from one release to the next
const KEPT = 'lem:update'
// the class of the words of a confirm that did not start, of which the body shows one at most
const UNSTARTED = 'up-unstarted'

// a step's state: the record leaves out a state at its default, `waits` (app/update/record.py)
function stateOf (step) {
  return step.state ?? 'waits'
}

// an element of `tag` with the class `cls` and the text `text`
function made (tag, cls, text) {
  const element = document.createElement(tag)
  if (cls) element.className = cls
  if (text !== undefined) element.textContent = text
  return element
}

export default class extends Controller {
  static targets = ['body', 'close']
  static values = { wait: Number }

  // Set once for the controller, never in `connect`: a Turbo visit keeps the permanent overlay and
  // disconnects and connects the same controller, which then goes on with its reads, its hold and the
  // attempt it follows. The attempt the overlay follows, the release it updates to, when it first saw
  // the old board due to restart on that release, when a board last answered, the timer of its next
  // read, whether the page reloads when the overlay closes, whether the open overlay showed the advice,
  // whether the attempt came from the tab's storage and no state named it yet, whether a state named
  // the attempt, the number of the newest read, whether a confirm's POST waits and holds the body, and
  // the words of the last confirm that failed, which the next open shows over the offer as it is then
  attempt = null
  target = null
  restartsFrom = null
  answeredAt = null
  timer = null
  reloads = false
  advised = false
  restored = false
  seen = false
  read = 0
  held = false
  failed = null

  connect () {
    this.onOpen = ev => {
      const button = ev.target instanceof Element ? ev.target.closest('[data-update-open]') : null
      if (button) { ev.preventDefault(); this.open() }
    }
    this.onKey = ev => {
      if (!this.isOpen) return
      if (ev.key === 'Escape') { ev.preventDefault(); this.close() }
      ev.stopImmediatePropagation()
    }
    document.addEventListener('click', this.onOpen)
    window.addEventListener('keydown', this.onKey, true)
    // after a visit, the reads of the attempt it follows go on, under a new number so that a read still
    // on its way from before the visit starts no second chain of reads; on a full load, the tab's storage
    if (!this.attempt) return this.resume()
    this.read += 1
    this.poll()
  }

  // a full load of the page during an attempt the overlay followed takes it up again
  resume () {
    const kept = JSON.parse(sessionStorage.getItem(KEPT) ?? 'null')
    if (!kept?.attempt) return
    this.read += 1
    this.attempt = kept.attempt
    this.target = kept.target
    this.advised = Boolean(kept.advised)
    this.restored = true
    this.seen = false
    this.answeredAt = Date.now()
    this.bodyTarget.replaceChildren(made('h2', 'up-title', `Updating to Lem ${this.target}`), made('p', 'up-said', 'Reading the state of the update.'))
    if (kept.open) this.open()
    this.poll()
  }

  // the followed attempt, kept in the tab's storage for a full load of the page, or none
  keep () {
    if (!this.attempt) return this.forget()
    sessionStorage.setItem(KEPT, JSON.stringify({ attempt: this.attempt, target: this.target, open: this.isOpen, advised: this.advised }))
  }

  forget () {
    sessionStorage.removeItem(KEPT)
  }

  disconnect () {
    document.removeEventListener('click', this.onOpen)
    window.removeEventListener('keydown', this.onKey, true)
    clearTimeout(this.timer)
  }

  get isOpen () {
    return this.element.hasAttribute('data-js-open')
  }

  open () {
    this.element.setAttribute('data-js-open', '')
    this.closeTarget.focus({ preventScroll: true })
    // a followed attempt, and the body of a confirm whose POST waits, stay in view; the words of a
    // confirm that failed show once, over the offer as it is now, and `load` drops them only when its
    // read writes the body with them
    if (!this.attempt && !this.held) this.load(this.failed ?? undefined, Boolean(this.failed))
    this.keep()
  }

  close () {
    this.element.removeAttribute('data-js-open')
    if (!this.reloads) return this.keep()
    this.forget()
    window.location.reload()
  }

  // a click beside the box closes it
  click (ev) {
    if (ev.target === this.element) this.close()
  }

  // the body of the overlay, as the server renders it now; `note` is a line over it, the words of a
  // confirm that did not start when `unstarted`. Only the newest read writes it: a reply that ends
  // after a later read, a confirm or a full load changes nothing. Those words of a failed confirm go
  // only once a body shows them: a read that loses or ends in an error keeps them for the next open.
  async load (note, unstarted = false) {
    const read = ++this.read
    this.held = false
    this.bodyTarget.replaceChildren(made('p', 'up-said', 'Reading what the update takes.'))
    let body
    try {
      const wait = this.waitValue * 1000 + MARGIN_MS
      const reply = await fetch('/api/update', { cache: 'no-store', signal: AbortSignal.timeout(wait) })
      const text = await reply.text()
      if (!reply.ok) throw new Error(text || `the server answered ${reply.status}`)
      body = text
    } catch (err) {
      if (read === this.read) this.bodyTarget.replaceChildren(made('p', 'up-said up-bad', `The board did not answer: ${err?.message ?? err}`))
      return
    }
    if (read !== this.read) return
    // the server's own markup, every text in it escaped by its template
    this.bodyTarget.innerHTML = body
    if (note) this.bodyTarget.prepend(made('p', unstarted ? `up-said up-bad ${UNSTARTED}` : 'up-said up-bad', note))
    if (unstarted && this.failed === note) this.failed = null
  }

  async confirm (ev) {
    const at = ev.currentTarget
    const offer = this.bodyTarget.querySelector('[data-update-to]')
    if (!offer || at.disabled) return
    at.disabled = true
    // a read of the body that is still on its way writes nothing over the body the owner confirmed, and
    // an open reads none while the POST waits
    this.read += 1
    this.held = true
    const to = offer.dataset.updateTo
    let answer = null
    try {
      const reply = await fetch('/api/update', {
        method: 'POST',
        cache: 'no-store',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ to, plan: offer.dataset.updatePlan })
      })
      try { answer = await reply.json() } catch { /* the server said no JSON */ }
      if (!reply.ok) throw new Error(answer?.said ?? `the server answered ${reply.status}`)
    } catch (err) {
      // the failure stays on the body in view, in place of an earlier one, and the next open shows it
      // over the offer as it is then
      const said = `The update did not start: ${err?.message ?? err}`
      this.held = false
      this.failed = said
      at.disabled = false
      this.bodyTarget.querySelector(`.${UNSTARTED}`)?.remove()
      at.after(made('p', `up-said up-bad ${UNSTARTED}`, said))
      return
    }
    this.held = false
    this.failed = null
    this.attempt = answer.attempt
    this.target = to
    this.seen = false
    this.restartsFrom = null
    this.answeredAt = Date.now()
    this.keep()
    this.bodyTarget.replaceChildren(made('h2', 'up-title', `Updating to Lem ${to}`), made('p', 'up-said', 'The update starts.'))
    this.poll()
  }

  // one read of the update's state, then the next one, until the update ended in a way that needs none
  async poll () {
    clearTimeout(this.timer)
    const read = this.read
    let state = null
    try {
      const reply = await fetch('/api/update/state', { cache: 'no-store', signal: AbortSignal.timeout(ASK_MS) })
      if (reply.ok) state = await reply.json()
    } catch {
      // no board answers now: the board restarts, or it is down
    }
    // a later read took the body: this one shows nothing and reads no more
    if (read !== this.read) return
    const now = Date.now()
    let again = true
    if (state) {
      this.answeredAt = now
      again = this.show(state, now)
    } else if (now - this.answeredAt >= WAIT_MS) {
      this.stalled()
    }
    if (again) this.timer = setTimeout(() => this.poll(), POLL_MS)
  }

  // shows the state; whether the overlay reads it again
  show (state, now) {
    const run = state.run
    // a start that found the lock held by a run that named no id follows the run that is there
    if (this.attempt === 'unknown' && run && !run.ended) { this.attempt = run.attempt; this.keep() }
    if (!run || run.attempt !== this.attempt) {
      if (this.restored) {
        // the attempt kept for a full load is not the record's any more: the overlay follows none
        this.attempt = null
        this.restored = false
        this.forget()
        this.element.removeAttribute('data-js-open')
        return false
      }
      if (this.seen) {
        // another update took the place of the one the overlay showed, and its record went with it: the
        // overlay follows none, shows nothing of the other one and reads no more
        this.attempt = null
        this.seen = false
        this.reloads = false
        this.forget()
        this.bodyTarget.replaceChildren(made('h2', 'up-title', `Updating to Lem ${this.target}`), made('p', 'up-said', 'Another update took the place of the one this panel showed, so the panel cannot show how that one ended. The board\'s notice shows where each install stands now.'))
        return false
      }
      // the record does not name the attempt yet
      this.bodyTarget.replaceChildren(made('h2', 'up-title', `Updating to Lem ${this.target}`), made('p', 'up-said', 'The update starts.'))
      return true
    }
    this.restored = false
    this.seen = true
    if (run.refusal && run.refusal.code === 'update-changed') {
      this.attempt = null
      this.forget()
      this.load(`The update did not run: ${run.refusal.why}. Here is the update as it stands now.`)
      return false
    }
    const steps = run.steps ?? []
    const advice = run.ended ? (state.advice ?? []) : []
    const failed = steps.some(step => stateOf(step) === 'failed')
    this.draw(run, steps)
    if (run.refusal) {
      this.line(failed ? 'The update stopped at the failed step. Update runs the steps of the installs still behind.' : `The update did not run: ${run.refusal.why}; ${run.refusal.fix}.`, true)
      if (advice.length) {
        this.hold(advice)
        return false
      }
      // the update stopped: a click on Update again reads the body anew, with its confirm
      this.attempt = null
      this.forget()
      return false
    }
    const done = Boolean(run.ended) && steps.every(step => stateOf(step) === 'done')
    const target = run.target ?? this.target
    const moved = state.release === target
    if (done && moved) {
      if (!state.noticed) {
        this.line(`Lem ${target} is in each place the update takes. The board reads them again.`)
        this.advise(advice)
        return true
      }
      // an overlay the developer closed after it showed the advice lets the page reload now
      if (advice.length && (this.isOpen || !this.advised)) {
        this.line(`Lem ${target} is in each place the update takes. The page reloads when this panel closes.`)
        this.hold(advice)
        return false
      }
      this.line(`Lem ${target} is in each place the update takes. The page reloads.`)
      // the overlay follows no attempt now, so that a close before the page unloads keeps none
      this.attempt = null
      this.forget()
      window.location.reload()
      return false
    }
    // the old board restarts on the target after the step of Lem's app, and after a run with no such
    // step, whose app was at the target already
    if (!moved && (state.brewed || done)) {
      if (this.restartsFrom === null) this.restartsFrom = now
      if (state.merges.length) this.line(`The board restarts on Lem ${target} once its merges end: ${state.merges.join(', ')}.`)
      else if (now - this.restartsFrom >= WAIT_MS) this.stalled()
      else this.line(`The board restarts on Lem ${target}.`)
    }
    this.advise(advice)
    return true
  }

  // the steps of the run, each with its command, its install and its state
  draw (run, steps) {
    const list = made('ol', 'up-steps up-run')
    list.id = 'update-run'
    for (const step of steps) {
      const state = stateOf(step)
      const item = made('li', `up-${state.replace(' ', '-')}`)
      item.append(made('span', 'up-state', STATES[state] ?? state), made('code', '', step.command), made('small', '', step.name))
      if (state === 'failed') {
        if (step.why) item.append(made('p', 'up-why', step.why))
        if (step.said?.length) item.append(made('pre', 'up-out', step.said.join('\n')))
      }
      list.append(item)
    }
    const parts = [made('h2', 'up-title', `Updating to Lem ${run.target ?? this.target}`), list]
    if (run.left?.length) {
      parts.push(made('p', 'up-said', 'The update leaves these as they are:'))
      const left = made('ul', 'up-left')
      for (const one of run.left) left.append(made('li', '', one.command ? `${one.name}: ${one.why}. ${one.command}` : `${one.name}: ${one.why}`))
      parts.push(left)
    }
    if (run.hand?.length) {
      parts.push(made('p', 'up-said', 'Run these by hand, in this order:'))
      const hand = made('ol', 'up-steps up-hand')
      for (const one of run.hand) {
        const item = made('li')
        if (one.command) item.append(made('code', '', one.command))
        item.append(made('small', '', one.said))
        hand.append(item)
      }
      parts.push(hand)
    }
    this.bodyTarget.replaceChildren(...parts)
  }

  // a line under the steps
  line (text, bad = false) {
    this.bodyTarget.append(made('p', bad ? 'up-said up-bad' : 'up-said', text))
  }

  // the advice of an ended run, kept in view until the overlay closes, which then reloads the page; an
  // overlay closed during the run opens again to show it
  hold (lines) {
    this.reloads = true
    if (!this.isOpen) this.open()
    this.advise(lines)
  }

  // the lines of the advice on a Codex conversation under the steps, each a paragraph whose `NAME` parts
  // are code
  advise (lines) {
    if (lines.length && this.isOpen && !this.advised) { this.advised = true; this.keep() }
    for (const text of lines) {
      const said = made('p', 'up-said')
      text.split('`').forEach((part, at) => said.append(at % 2 ? made('code', '', part) : part))
      this.bodyTarget.append(said)
    }
  }

  // no board answers, or the old one still does after the step of Lem's app with no merge
  stalled () {
    const target = this.target
    this.bodyTarget.querySelector('.up-stalled')?.remove()
    const note = made('p', 'up-said up-bad up-stalled', `The board did not restart on Lem ${target}. Run this in a terminal: `)
    note.append(made('code', '', ENSURE))
    this.bodyTarget.append(note)
  }
}
