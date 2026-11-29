// Run the board's stream controller through one case of a render held while a form posts or the task's
// frame fetches a panel, or of a tab hidden and shown again, and print what it did as JSON: the query of
// each open of its stream, whether each render was held, the streams it closed and the signs it shows.
import { registerHooks } from 'node:module'
import { pathToFileURL } from 'node:url'

const [, , controller, scenario] = process.argv
registerHooks({
  resolve (specifier, context, nextResolve) {
    if (specifier === '@hotwired/stimulus') {
      return { url: 'data:text/javascript,export class Controller {}', shortCircuit: true }
    }
    return nextResolve(specifier, context)
  }
})

const WORKSPACE = '/studio/shop/'
const TASK = '/studio/shop/tasks/gift-note'
const opens = []
const sources = []
let closed = 0
globalThis.EventSource = class {
  constructor (url) {
    opens.push(new URL(url, 'http://127.0.0.1').search.slice(1))
    this.listeners = {}
    sources.push(this)
  }

  addEventListener (name, listener) { this.listeners[name] = listener }
  close () { closed++ }
}
globalThis.EventSource.OPEN = 1
globalThis.Element = class {}
const rendered = []
globalThis.window = {
  Turbo: {
    connectStreamSource () {},
    disconnectStreamSource () {},
    renderStreamMessage (text) { rendered.push(text) }
  },
  addEventListener () {},
  removeEventListener () {}
}
globalThis.location = { pathname: scenario === 'post-frame' ? TASK : WORKSPACE, search: '' }
const markers = [{ dataset: { streamRendered: 'v1' } }]
const listeners = new Map()
const byId = new Map()
let visibility = 'visible'
globalThis.document = {
  get visibilityState () { return visibility },
  addEventListener (name, listener) { listeners.set(name, [...(listeners.get(name) ?? []), listener]) },
  removeEventListener (name, listener) { listeners.set(name, (listeners.get(name) ?? []).filter(each => each !== listener)) },
  dispatchEvent (ev) {
    for (const listener of listeners.get(ev.type) ?? []) listener(ev)
    return !ev.defaultPrevented
  },
  querySelectorAll (selector) { return selector === '[data-stream-rendered]' ? markers : [] },
  getElementById (id) { return byId.get(id) ?? null },
  createElement (tag) {
    return { tag, setAttribute () {}, remove () { byId.delete(this.id) } }
  },
  body: { append (made) { byId.set(made.id, made) } }
}

function fire (name, detail = {}, target = undefined) {
  const ev = new CustomEvent(name, { cancelable: true, detail })
  Object.defineProperty(ev, 'target', { value: target })
  document.dispatchEvent(ev)
  return ev.defaultPrevented
}

const FRAME = { id: 'task', localName: 'turbo-frame' }
const held = []
let away = null
const push = action => held.push(fire('turbo:before-stream-render', { newStream: { action } }))
const fetchPanel = () => fire('turbo:before-fetch-request', { url: new URL(TASK, 'http://127.0.0.1') }, FRAME)

const { default: Stream } = await import(pathToFileURL(controller))
const live = new Stream()
live.urlValue = '/studio/shop/stream'
live.sinceValue = 'v1'
live.element = { classList: { toggle () {} }, textContent: '', title: '' }
live.connect()

if (scenario === 'post-frame') {
  // a form of the panel posts, a push comes during it, and the answer is the frame at the same address
  const formSubmission = {}
  fire('turbo:submit-start', { formSubmission })
  push('replace')
  fire('turbo:submit-end', { formSubmission, fetchResponse: { isHTML: true } })
  fire('turbo:frame-load', {}, FRAME)
} else if (scenario === 'fetch-push' || scenario === 'fetch-quiet') {
  // a click on a card: the frame fetches the task's panel, a push comes or not, and the frame loads
  fetchPanel()
  if (scenario === 'fetch-push') push('replace')
  globalThis.location.pathname = TASK
  fire('turbo:frame-load', {}, FRAME)
} else if (scenario === 'fetch-error') {
  // the frame's fetch fails with a network error after a refresh came, and fires no load
  fetchPanel()
  push('refresh')
  fire('turbo:fetch-request-error', {}, FRAME)
} else if (scenario === 'cancel') {
  // a refresh visit runs at the click (refresh.js cancels it), and the frame loads with no push
  document.addEventListener('lem:cancel-refresh', ev => ev.preventDefault())
  fetchPanel()
  globalThis.location.pathname = TASK
  fire('turbo:frame-load', {}, FRAME)
} else if (scenario === 'hidden') {
  // the tab goes behind another and comes back, and its new stream's first ping comes
  visibility = 'hidden'
  fire('visibilitychange')
  // what a hidden tab holds: its one stream closed, and no new one, also at its clock's tick
  live.tick()
  away = { closed, opens: opens.length }
  visibility = 'visible'
  fire('visibilitychange')
}
const shown = [...byId.keys()]
if (scenario === 'hidden') sources.at(-1).listeners.ping({ lastEventId: '' })
const after = [...byId.keys()]
live.disconnect()
console.log(JSON.stringify({ opens, held, closed, rendered, shown, after, away }))
