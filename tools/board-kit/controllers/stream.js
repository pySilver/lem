// The live page: one EventSource on the workspace's stream, whose messages are Turbo stream actions: a
// `replace` with `method="morph"` of each part of the page that changed (a card, a column's body, the open
// panel's frame, a version token), or `refresh` (Turbo fetches the page again and morphs it in). The element
// is permanent, so it lives across the visits of one workspace and its words in the status bar are its own.
//
// What the page shows is set by its address and its cookie, so the open names the page's whole address
// (`?at=`, its path and query), and the server draws that page at the open and again at each change, and
// sends the parts that changed. The page opens its stream again at each change of its address (a visit, a
// task's frame, a tab of the same task) and at each write of its preferences (`lem:prefs`, prefs.js), so the
// server draws what the page shows. An open after a render names the versions the page shows (`?rendered=`,
// once for each token: the page's, and the open panel's, which is newer after a click drew the panel and a
// push for the cards did not come yet); the tokens are hidden elements of their own, outside the permanent
// live indicator. The server refreshes the page when one of them is not the version now, and when a file or
// a line of its memory that the open's draw read moved after that version (stream.py). An open after the
// page may have missed a change (back into view, out of the back-forward cache, Turbo's snapshot shown by a
// back or forward gesture, or after its stream went down) names it as `?since=`, and the server sends a
// refresh at once whatever the log, since a change the page missed may add no line to it (the owner's mark,
// the settings, a task's files). With a task open, the stream watches that task's files too (`&task=`).
//
// A refresh or a push that comes while a form of the page is posted waits for the post's end: Turbo's
// visit of the refresh would stop the post, and a push's morph of the part that holds the form would leave
// the post with no form to answer, so the page would never follow its answer (the start of a task from a
// backlog item stayed on the backlog while its session opened, 2026-11-23). An act's own lines come into
// the log before it answers, so its change comes during the post. At the post's end, an answer with a
// page drops what was held, since that page was drawn after the lines and Turbo shows it. A post that
// ended with no page to show (the network failed, nothing answered) gets the refresh then.
//
// The page's address decides which render may change the panel, and a render drawn for another address
// never lands. While the task's frame fetches a panel (a click on a card or on a tab of the panel), a
// refresh or a push that comes is dropped, never rendered: both tasks' panels share the frame's id, so a
// push drawn for the old address would put the old task back. The click also cancels a refresh visit that
// runs, or that starts during the fetch (Turbo waits 150 ms before it visits), since that visit reads the
// address before the click: in the measurement of 2026-11-29 a refresh 100 ms before a click showed the
// old task or the old address in 5 of 9 tries. The fetch ends when the frame loads, when it fails (a
// network error, or an answer that is not HTML, such as a joined computer's 502 in plain text or a server
// error: Turbo loads no frame from either and fires no load) or when it finds no frame in the answer. The
// card shows "Loading ..." from the fetch's start to its end (loading.js), and after a failed fetch it
// stays as it was.
//
// A render dropped (during a post or a frame's fetch) or a refresh visit cancelled leaves the page owing a
// change: the stream opens again as soon as the answer, the frame or the failure is in, at the same address
// too, and its open says `since=`, so the server sends what the page missed, drawn for its address now.
//
// A tab that is hidden holds no stream, so many tabs never take the browser's six connections to one
// host on HTTP/1.1, and a click in the tab the owner sees is never blocked (measurement of 2026-11-29: with
// six board tabs open, the seventh page never loaded). Shown again, it shows "Loading ..." over the board
// and opens its stream as one that may have missed a change, until the refresh renders.
//
// iOS drops an EventSource in the background, or keeps a dead one that still says it is open, and a
// network can stop forwarding and keep the connection open. So a page that comes back into view, or out
// of the back-forward cache, opens a new stream; and a page that heard nothing for SILENCE_MS (no message
// and no `ping` event, which the server sends every 10 s of quiet) takes its stream as down, as does one
// whose new stream did not open within that time. A stream that fails is closed here, never left to the
// browser's own reconnect, so every new one is this page's open, and the page says "reconnecting" until it
// opens. While the stream is down the page, every POLL_MS, opens a new stream when none is opening and
// refreshes itself, but only after the server answered a light request within ASK_MS. A refresh whose read
// still fails (the server stopped between the two) leaves the page as it is (refresh.js) and takes the
// stream as down.
import { Controller } from '@hotwired/stimulus'
import { ago, span } from './time.js'
import { cardLoading, done, pageDone, pageLoading } from '../loading.js'

const POLL_MS = 10000
// 25 s of silence, over two of the server's pings: the page says "reconnecting" within 30 s of a stop, at
// most one tick late. An unmeasured estimate (the plan of 2026-11-22), as is the light request's 5 s.
const SILENCE_MS = 25000
const ASK_MS = 5000
const REFRESH = '<turbo-stream action="refresh"></turbo-stream>'
// whether the owner tapped the sign open, to read its details on a line of their own: the page's, not the
// element's, since a refresh of the page may draw the sign anew
let unfolded = false
// the task in an address of the workspace
const TASK = /^\/[^/]+\/[^/]+\/tasks\/([a-z0-9-]+)(?:\/|$)/

// whether the page is out of the owner's sight
function hidden () {
  return document.visibilityState === 'hidden'
}

// whether an event's target is the task's frame, where every panel renders
function panelFrame (ev) {
  return ev.target?.id === 'task' && ev.target.localName === 'turbo-frame'
}

export default class extends Controller {
  static values = { url: String, since: String }

  connect () {
    this.lastId = this.sinceValue
    // whether the page may have missed a change, so that its next open asks for a refresh (`?since=`)
    this.owed = false
    // whether a render was dropped or a refresh cancelled since the last open: the next one says `since=`
    this.dropped = false
    // a hidden page holds no stream, and shows "Loading ..." over the board when it shows again
    this.away = hidden()
    this.lastMessage = 0
    this.down = 0
    this.onShow = () => {
      this.owed = true
      if (hidden()) { this.close(); this.away = true; return }
      if (this.away) pageLoading()
      this.away = false
      this.open()
    }
    this.onPageShow = ev => { if (ev.persisted) { this.owed = true; this.open() } }
    // a visit to another address opens the stream again for that page, a tab of the same task too, and so
    // does any visit after a render was dropped
    this.onVisit = () => { if (this.address() !== this.at || this.dropped) this.open() }
    // a write of the owner's preferences changes what the server draws for this page
    this.onPrefs = () => this.open()
    // a back or forward gesture shows Turbo's snapshot, the page as it was when the owner left it, so its
    // load opens the stream again as a page that may have missed a change (`?since=`), also for the same task
    this.onRestore = ev => {
      this.restored = ev.detail.action === 'restore'
      // a refresh visit that Turbo started during a frame's fetch read the address before the click
      if (this.loading) this.cancelRefresh()
    }
    this.onLoad = () => {
      if (!this.restored) return this.onVisit()
      this.restored = false
      this.owed = true
      this.open()
    }
    // the forms being posted, and whether a refresh waits for their end
    this.posts = new Set()
    this.held = false
    this.onPostStart = ev => this.posts.add(ev.detail.formSubmission)
    this.onPostEnd = ev => this.posted(ev.detail)
    // a refresh that found no server: the stream that sent it is as good as down
    this.onFailed = () => { this.close(); this.went() }
    this.onRender = ev => {
      if (!['refresh', 'replace'].includes(ev.detail.newStream?.action) || !(this.posts.size || this.loading)) return
      ev.preventDefault()
      if (this.posts.size) this.held = true
      if (this.loading) this.loading.held = true
    }
    // the card the owner clicked last, whose task's panel the frame's next fetch brings
    this.onClick = ev => { this.clicked = ev.target instanceof Element ? ev.target.closest('.tc-link')?.closest('.tc[data-task]') : null }
    this.onFetch = ev => { if (panelFrame(ev)) this.fetching(ev.detail.url) }
    this.onFrameLoad = ev => {
      if (panelFrame(ev)) this.fetched()
      this.onVisit()
    }
    // a fetch that failed fires no load: the card stays as it was, and the page owes a change; a fetch that
    // found no frame in its answer shows the answer as a page, whose load opens the stream again
    this.onFetchFailed = ev => { if (panelFrame(ev)) this.failed() }
    // an answer that is not HTML loads nothing into the frame, whatever its status
    this.onFetchAnswer = ev => { if (panelFrame(ev) && !ev.detail.fetchResponse?.isHTML) this.failed() }
    this.onFrameMissing = ev => { if (panelFrame(ev)) this.fetched() }
    // the board's sign goes when the page it missed renders, or when the page cannot get it
    this.onRendered = ev => { if (!ev.detail?.pushed) pageDone(); this.say() }
    this.onCache = () => { done(); pageDone() }
    document.addEventListener('turbo:submit-start', this.onPostStart)
    document.addEventListener('turbo:submit-end', this.onPostEnd)
    document.addEventListener('turbo:before-stream-render', this.onRender)
    document.addEventListener('lem:refresh-failed', this.onFailed)
    document.addEventListener('visibilitychange', this.onShow)
    window.addEventListener('pageshow', this.onPageShow)
    document.addEventListener('turbo:visit', this.onRestore)
    document.addEventListener('turbo:load', this.onLoad)
    document.addEventListener('turbo:frame-load', this.onFrameLoad)
    document.addEventListener('lem:prefs', this.onPrefs)
    document.addEventListener('click', this.onClick, true)
    document.addEventListener('turbo:before-fetch-request', this.onFetch)
    document.addEventListener('turbo:fetch-request-error', this.onFetchFailed)
    document.addEventListener('turbo:before-fetch-response', this.onFetchAnswer)
    document.addEventListener('turbo:frame-missing', this.onFrameMissing)
    document.addEventListener('turbo:render', this.onRendered)
    document.addEventListener('turbo:morph', this.onRendered)
    document.addEventListener('turbo:before-cache', this.onCache)
    this.timer = setInterval(() => this.tick(), 1000)
    this.open()
  }

  disconnect () {
    document.removeEventListener('turbo:submit-start', this.onPostStart)
    document.removeEventListener('turbo:submit-end', this.onPostEnd)
    document.removeEventListener('turbo:before-stream-render', this.onRender)
    document.removeEventListener('lem:refresh-failed', this.onFailed)
    document.removeEventListener('visibilitychange', this.onShow)
    window.removeEventListener('pageshow', this.onPageShow)
    document.removeEventListener('turbo:visit', this.onRestore)
    document.removeEventListener('turbo:load', this.onLoad)
    document.removeEventListener('turbo:frame-load', this.onFrameLoad)
    document.removeEventListener('lem:prefs', this.onPrefs)
    document.removeEventListener('click', this.onClick, true)
    document.removeEventListener('turbo:before-fetch-request', this.onFetch)
    document.removeEventListener('turbo:fetch-request-error', this.onFetchFailed)
    document.removeEventListener('turbo:before-fetch-response', this.onFetchAnswer)
    document.removeEventListener('turbo:frame-missing', this.onFrameMissing)
    document.removeEventListener('turbo:render', this.onRendered)
    document.removeEventListener('turbo:morph', this.onRendered)
    document.removeEventListener('turbo:before-cache', this.onCache)
    clearInterval(this.timer)
    this.close()
  }

  // the task open in the page's address, whose files the stream watches too (an artifact written with no event)
  task () {
    return TASK.exec(location.pathname)?.[1] ?? ''
  }

  // the page's address, which the server draws for this stream
  address () {
    return `${location.pathname}${location.search}`
  }

  open () {
    this.close()
    if (hidden()) { this.owed = true; return }
    this.watching = this.task()
    this.at = this.address()
    const query = new URLSearchParams()
    if (this.owed) query.set('since', this.lastId)
    else for (const marker of document.querySelectorAll('[data-stream-rendered]')) query.append('rendered', marker.dataset.streamRendered)
    query.set('at', this.at)
    if (this.watching) query.set('task', this.watching)
    // a page that only dropped a render says "connecting…", one that lost its stream "reconnecting"
    this.again = this.owed && !this.dropped
    this.dropped = false
    const source = new EventSource(`${this.urlValue}?${query}`)
    const heard = ev => {
      if (this.source !== source) return false
      if (ev.lastEventId) this.lastId = ev.lastEventId
      this.heard = Date.now()
      this.down = 0
      return true
    }
    source.addEventListener('open', ev => { if (heard(ev)) this.say() })
    // the server sends the refresh of a `since` open before anything else, so a ping or a message pays it
    // and the board's sign of a tab shown again goes at the latest then, also when Turbo ran no visit
    source.addEventListener('ping', ev => { if (heard(ev)) { this.owed = false; pageDone(); this.say() } })
    source.addEventListener('message', ev => {
      if (!heard(ev)) return
      this.owed = false
      this.lastMessage = Date.now()
      this.say()
    })
    source.addEventListener('error', () => {
      if (this.source !== source) return
      this.close()
      this.went()
    })
    window.Turbo.connectStreamSource(source)
    this.source = source
    this.heard = Date.now()
    this.say()
  }

  close () {
    if (!this.source) return
    window.Turbo.disconnectStreamSource(this.source)
    this.source.close()
    this.source = null
  }

  // a post ended: what it held is dropped when Turbo shows the answer's page, and the page owes a change;
  // else the refresh is rendered now
  posted ({ formSubmission, fetchResponse }) {
    this.posts.delete(formSubmission)
    if (this.posts.size || !this.held) return
    this.held = false
    if (fetchResponse?.isHTML) this.owe()
    else window.Turbo.renderStreamMessage(REFRESH)
  }

  // the task's frame starts to fetch a panel: a refresh visit that runs is cancelled, and the clicked card,
  // when it is the task's, shows "Loading ..."
  fetching (url) {
    this.loading = { held: this.loading?.held ?? false }
    this.cancelRefresh()
    const card = this.clicked
    this.clicked = null
    if (card && card.dataset.task === TASK.exec(url?.pathname ?? '')?.[1]) cardLoading(card)
    else done()
  }

  // the frame's fetch ended: the card's sign goes, and what came during it stays dropped
  fetched () {
    if (this.loading?.held) this.owe()
    this.loading = null
    done()
  }

  // the frame's fetch failed: it ended, the frame stays as it was, and the page owes a change, which a
  // new open asks for at once when a render was dropped
  failed () {
    if (!this.loading) return
    this.fetched()
    this.owed = true
    if (this.dropped) this.open()
  }

  // a refresh visit of the address before the click, cancelled (refresh.js)
  cancelRefresh () {
    const asked = new CustomEvent('lem:cancel-refresh', { cancelable: true })
    document.dispatchEvent(asked)
    if (asked.defaultPrevented) this.owe()
  }

  // the page missed a change, and its next open says so
  owe () {
    this.owed = true
    this.dropped = true
  }

  // the stream is down from now, unless it already was, and the page may miss a change until a new one opens
  went () {
    if (!this.down) this.down = Date.now()
    this.owed = true
    pageDone()
    this.say()
  }

  async tick () {
    // a hidden page holds no stream, so it neither waits for one nor polls
    if (hidden()) return
    // a stream that said nothing for too long, or a new one that never opened, is dead
    if (this.source && Date.now() - this.heard > SILENCE_MS) { this.close(); this.went() }
    this.say()
    if (!this.down || Date.now() - (this.polled ?? 0) < POLL_MS) return
    this.polled = Date.now()
    if (!this.source) this.open()
    try {
      const reply = await fetch('/api/server', { cache: 'no-store', signal: AbortSignal.timeout(ASK_MS) })
      if (reply.ok) { window.Turbo.renderStreamMessage(REFRESH); this.answered = Date.now() }
    } catch {
      // the server does not answer, or not in time: the page stays as it is, and says so
    }
    this.say()
  }

  // a tap on the sign, or Enter or Space on it, shows its details on a line of their own, or hides them
  toggle (ev) {
    ev.preventDefault()
    unfolded = !unfolded
    this.say()
  }

  // The facts the server drew into the status bar (status.html), on a part of their own beside the sign,
  // read again at each tick, so that facts a push or a refresh replaced count at once. The sign stands
  // outside every part: a push of a part that held it would put a copy in its place (Turbo's stream
  // renderer keeps a permanent element so), and the copy's controller would open a stream behind. The
  // look's age is the server's own difference (its read less its look) and the time since this page got
  // those facts, so a clock of the browser that differs from the server's (a joined computer, a board of
  // example tasks) counts no wrong age. The server says which open pull requests a missed look starves
  // (`forge_open.starved`) and how long the longest waited at its read; the wait shown grows by the same
  // time since.
  facts (now) {
    const data = document.getElementById('status-facts')?.dataset ?? {}
    if (data.read !== this.read || this.readAt === undefined) { this.read = data.read; this.readAt = now }
    const since = now - this.readAt
    const age = data.looked ? Number(data.read) - Number(data.looked) + since : null
    return {
      since,
      age,
      look: data.look,
      missed: 'missed' in data ? Number(data.missed) + since : null,
      warning: data.warning,
      bad: data.bad,
      lines: data.badLines
    }
  }

  // "read the state 5s ago · looked at GitHub 1m 24s ago · last change just now"
  details (now, facts) {
    const parts = [`read the state ${ago(facts.since)}`, facts.age === null ? facts.look : `looked at GitHub ${ago(facts.age)}`]
    if (this.lastMessage) parts.push(`last change ${ago(now - this.lastMessage)}`)
    return parts.filter(Boolean).join(' · ')
  }

  // The one sign of the status bar, the worst state first: the stream's own words while it is down, in
  // red; what is wrong in the server's words, in red; a missed look at an open pull request, in amber,
  // with the pull requests it starves on hover; else a green "live". Its details show on hover, and on a
  // line of their own while the owner tapped the sign open.
  say () {
    const now = Date.now()
    const facts = this.facts(now)
    const details = this.details(now, facts)
    let text, title
    let look = ''
    if (!this.down && this.source?.readyState === EventSource.OPEN) {
      if (facts.bad) {
        [text, title, look] = [facts.bad, `${facts.lines}\n${details}`, 'bad']
      } else if (facts.missed !== null) {
        [text, title, look] = [`GitHub not checked for ${span(facts.missed)}`, `${facts.warning}\n${details}`, 'you']
      } else {
        [text, title, look] = ['live', details, 'ok']
      }
    } else if (!this.down) {
      text = this.again ? 'reconnecting' : 'connecting…'
      title = this.again ? 'The page opens a new stream to lem serve, which sends it what it missed' : 'The page opens its stream to lem serve'
    } else {
      text = 'reconnecting'
      look = 'bad'
      const since = new Date(this.down).toLocaleTimeString()
      title = this.answered && this.answered > this.down
        ? `The stream is down since ${since}, and lem serve answers: the page reads itself again and opens a new stream every ${POLL_MS / 1000}s`
        : `lem serve does not answer since ${since}: the page tries again every ${POLL_MS / 1000}s`
    }
    this.element.classList.toggle('down', Boolean(this.down))
    for (const each of ['ok', 'you', 'bad']) this.element.classList.toggle(each, look === each)
    if (this.element.textContent !== text) this.element.textContent = text
    this.element.title = title
    this.element.ariaExpanded = String(unfolded)
    const line = document.getElementById(`${this.element.id}-details`)
    if (!line) return
    if (line.textContent !== details) line.textContent = details
    line.hidden = !unfolded
  }
}
