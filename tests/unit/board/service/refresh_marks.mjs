// Run the board's refresh.js beside its stream controller, with a stand-in for Turbo, through one case of
// a stream refresh, and print as JSON whether the visit that comes next was taken as that refresh: a visit
// refresh.js marks is one a click cancels (`lem:cancel-refresh`), so the case reads the mark from that event.
import { registerHooks } from 'node:module'
import { pathToFileURL } from 'node:url'

const [, , kit, scenario] = process.argv
// Turbo's session and the adapter refresh.js registers, which the case drives as Turbo would
const turbo = globalThis.lemTurbo = {
  session: {
    view: { lastRenderedLocation: new URL('http://127.0.0.1/studio/shop/') },
    navigator: { currentVisit: null, stop () { this.currentVisit = null } },
    adapter: { visitStarted () {}, visitRequestFailedWithStatusCode () {} }
  },
  adapter: null
}
const STAND_IN = 'export const session = globalThis.lemTurbo.session\n' +
  'export function registerAdapter (adapter) { globalThis.lemTurbo.adapter = adapter }\n' +
  'export function renderStreamMessage (text) { globalThis.window.Turbo.renderStreamMessage(text) }'
registerHooks({
  resolve (specifier, context, nextResolve) {
    if (specifier === '@hotwired/stimulus') {
      return { url: 'data:text/javascript,export class Controller {}', shortCircuit: true }
    }
    if (specifier === '@hotwired/turbo') {
      return { url: `data:text/javascript,${encodeURIComponent(STAND_IN)}`, shortCircuit: true }
    }
    return nextResolve(specifier, context)
  }
})

const WORKSPACE = '/studio/shop/'
const TASK = '/studio/shop/tasks/gift-note'
globalThis.location = { pathname: WORKSPACE, search: '', href: `http://127.0.0.1${WORKSPACE}` }
globalThis.EventSource = class {
  addEventListener () {}
  close () {}
}
globalThis.EventSource.OPEN = 1
globalThis.Element = class {}
globalThis.window = {
  Turbo: { connectStreamSource () {}, disconnectStreamSource () {}, renderStreamMessage () {} },
  addEventListener () {},
  removeEventListener () {}
}
const listeners = new Map()
globalThis.document = {
  visibilityState: 'visible',
  addEventListener (name, listener) { listeners.set(name, [...(listeners.get(name) ?? []), listener]) },
  removeEventListener (name, listener) { listeners.set(name, (listeners.get(name) ?? []).filter(each => each !== listener)) },
  dispatchEvent (ev) {
    for (const listener of listeners.get(ev.type) ?? []) listener(ev)
    return !ev.defaultPrevented
  },
  querySelectorAll () { return [] },
  getElementById () { return null },
  createElement (tag) { return { tag, setAttribute () {}, remove () {} } },
  body: { append () {} }
}

function fire (name, detail = {}, target = undefined) {
  const ev = new CustomEvent(name, { cancelable: true, detail })
  Object.defineProperty(ev, 'target', { value: target })
  document.dispatchEvent(ev)
  return ev
}

const FRAME = { id: 'task', localName: 'turbo-frame' }
const rendered = []
// a stream's refresh as Turbo dispatches it: Turbo calls the event's render only when no listener
// prevented its default (StreamElement.render)
function refresh () {
  const newStream = { action: 'refresh' }
  const ev = fire('turbo:before-stream-render', { newStream, render: stream => rendered.push(stream.action) })
  if (!ev.defaultPrevented) ev.detail.render(newStream)
  return ev.defaultPrevented
}

// a visit of the page's own address with action `replace` starts, and a click asks to cancel a refresh
// visit: whether refresh.js took it as the refresh
function replaceVisit () {
  const visit = { action: 'replace', location: { href: globalThis.location.href }, state: 'started' }
  turbo.adapter.visitStarted(visit)
  turbo.session.navigator.currentVisit = visit
  return fire('lem:cancel-refresh').defaultPrevented
}

await import(pathToFileURL(`${kit}/refresh.js`))
const { default: Stream } = await import(pathToFileURL(`${kit}/controllers/stream.js`))
const live = new Stream()
live.urlValue = '/studio/shop/stream'
live.sinceValue = 'v1'
live.element = { classList: { toggle () {} }, textContent: '', title: '' }
live.connect()

let held = null
if (scenario === 'dropped') {
  // a click's frame fetch holds a refresh, the fetch fails (no visit), and the next visit is a replace
  // of the same address that the owner started
  fire('turbo:before-fetch-request', { url: new URL(TASK, 'http://127.0.0.1') }, FRAME)
  held = refresh()
  fire('turbo:fetch-request-error', {}, FRAME)
} else if (scenario === 'rendered') {
  // a refresh that nothing holds: Turbo renders it, and its visit is the next one
  held = refresh()
}
const marked = replaceVisit()
live.disconnect()
console.log(JSON.stringify({ held, rendered, marked }))
