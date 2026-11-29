// Run the board's stream controller through a visit with a permanent live indicator.
import { registerHooks } from 'node:module'
import { pathToFileURL } from 'node:url'

const [, , controller, slug, workspace, rendered, mode] = process.argv
registerHooks({
  resolve (specifier, context, nextResolve) {
    if (specifier === '@hotwired/stimulus') {
      return { url: 'data:text/javascript,export class Controller {}', shortCircuit: true }
    }
    return nextResolve(specifier, context)
  }
})

let source
globalThis.EventSource = class {
  constructor (url) { source = new URL(url, 'http://127.0.0.1') }
  addEventListener () {}
  close () {}
}
globalThis.window = {
  Turbo: { connectStreamSource () {}, disconnectStreamSource () {} },
  addEventListener () {},
  removeEventListener () {}
}
const task = `/studio/shop/tasks/${slug}`
globalThis.location = { pathname: mode === 'restore' ? `${task}/criteria` : '/studio/shop/', search: '' }
// the page's version token, and the open panel's once the task shows
const markers = [{ dataset: { streamRendered: workspace } }]
const listeners = new Map()
globalThis.document = {
  addEventListener (name, listener) { listeners.set(name, listener) },
  removeEventListener (name) { listeners.delete(name) },
  querySelectorAll (selector) {
    if (selector !== '[data-stream-rendered]') throw new Error(`no stand-in for ${selector}`)
    return markers
  }
}

const { default: Stream } = await import(pathToFileURL(controller))
const live = new Stream()
live.urlValue = '/studio/shop/stream'
live.sinceValue = workspace
live.say = () => {}
live.connect()
globalThis.location.pathname = task
markers.push({ dataset: { streamRendered: rendered } })
if (mode === 'restore') listeners.get('turbo:visit')({ detail: { action: 'restore' } })
listeners.get('turbo:load')()
live.disconnect()
console.log(source.search.slice(1))
