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
// live indicator. The server refreshes the page when one of them is not the version now. An open after the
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
// page drops what was held, since that page was drawn after the lines and Turbo shows it; a dropped push
// left the page's version token as it was, so the stream's open at the answer's address names an old
// token and the server refreshes what the answer did not draw. A post that ended with no page to show
// (the network failed, nothing answered) gets the refresh then.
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
import { ago } from './time.js'

const POLL_MS = 10000
// 25 s of silence, over two of the server's pings: the page says "reconnecting" within 30 s of a stop, at
// most one tick late. An unmeasured estimate (the plan of 2026-11-22), as is the light request's 5 s.
const SILENCE_MS = 25000
const ASK_MS = 5000
const REFRESH = '<turbo-stream action="refresh"></turbo-stream>'

export default class extends Controller {
  static values = { url: String, since: String }

  connect () {
    this.lastId = this.sinceValue
    // whether the page may have missed a change, so that its next open asks for a refresh (`?since=`)
    this.owed = false
    this.lastMessage = 0
    this.down = 0
    this.onShow = () => { if (document.visibilityState === 'visible') { this.owed = true; this.open() } }
    this.onPageShow = ev => { if (ev.persisted) { this.owed = true; this.open() } }
    // a visit to another address opens the stream again for that page, a tab of the same task too
    this.onVisit = () => { if (this.address() !== this.at) this.open() }
    // a write of the owner's preferences changes what the server draws for this page
    this.onPrefs = () => this.open()
    // a back or forward gesture shows Turbo's snapshot, the page as it was when the owner left it, so its
    // load opens the stream again as a page that may have missed a change (`?since=`), also for the same task
    this.onRestore = ev => { this.restored = ev.detail.action === 'restore' }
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
      if (!['refresh', 'replace'].includes(ev.detail.newStream?.action) || !this.posts.size) return
      ev.preventDefault()
      this.held = true
    }
    document.addEventListener('turbo:submit-start', this.onPostStart)
    document.addEventListener('turbo:submit-end', this.onPostEnd)
    document.addEventListener('turbo:before-stream-render', this.onRender)
    document.addEventListener('lem:refresh-failed', this.onFailed)
    document.addEventListener('visibilitychange', this.onShow)
    window.addEventListener('pageshow', this.onPageShow)
    document.addEventListener('turbo:visit', this.onRestore)
    document.addEventListener('turbo:load', this.onLoad)
    document.addEventListener('turbo:frame-load', this.onVisit)
    document.addEventListener('lem:prefs', this.onPrefs)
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
    document.removeEventListener('turbo:frame-load', this.onVisit)
    document.removeEventListener('lem:prefs', this.onPrefs)
    clearInterval(this.timer)
    this.close()
  }

  // the task open in the page's address, whose files the stream watches too (an artifact written with no event)
  task () {
    return /^\/[^/]+\/[^/]+\/tasks\/([a-z0-9-]+)(?:\/|$)/.exec(location.pathname)?.[1] ?? ''
  }

  // the page's address, which the server draws for this stream
  address () {
    return `${location.pathname}${location.search}`
  }

  open () {
    this.close()
    this.watching = this.task()
    this.at = this.address()
    const query = new URLSearchParams()
    if (this.owed) query.set('since', this.lastId)
    else for (const marker of document.querySelectorAll('[data-stream-rendered]')) query.append('rendered', marker.dataset.streamRendered)
    query.set('at', this.at)
    if (this.watching) query.set('task', this.watching)
    this.again = this.owed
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
    source.addEventListener('ping', ev => { if (heard(ev)) { this.owed = false; this.say() } })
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

  // a post ended: what it held is dropped when Turbo shows the answer's page, else the refresh is rendered now
  posted ({ formSubmission, fetchResponse }) {
    this.posts.delete(formSubmission)
    if (this.posts.size || !this.held) return
    this.held = false
    if (!fetchResponse?.isHTML) window.Turbo.renderStreamMessage(REFRESH)
  }

  // the stream is down from now, unless it already was, and the page may miss a change until a new one opens
  went () {
    if (!this.down) this.down = Date.now()
    this.owed = true
    this.say()
  }

  async tick () {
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

  say () {
    const now = Date.now()
    let text, title
    if (!this.down && this.source?.readyState === EventSource.OPEN) {
      text = this.lastMessage ? `live · last change ${ago(now - this.lastMessage)}` : 'live'
      title = 'lem serve tells this page each change of the workspace, and the page changes with it'
    } else if (!this.down) {
      text = this.again ? 'reconnecting' : 'connecting…'
      title = this.again ? 'The page opens a new stream to lem serve, which sends it what it missed' : 'The page opens its stream to lem serve'
    } else {
      text = 'reconnecting'
      const since = new Date(this.down).toLocaleTimeString()
      title = this.answered && this.answered > this.down
        ? `The stream is down since ${since}, and lem serve answers: the page reads itself again and opens a new stream every ${POLL_MS / 1000}s`
        : `lem serve does not answer since ${since}: the page tries again every ${POLL_MS / 1000}s`
    }
    this.element.classList.toggle('down', Boolean(this.down))
    if (this.element.textContent !== text) this.element.textContent = text
    this.element.title = title
  }
}
