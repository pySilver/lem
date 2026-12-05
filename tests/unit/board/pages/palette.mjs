// Run skills/lem/assets/lem.js once, with a stand-in for the page's root, its computed style and the
// system's setting, through one case, and print as JSON the root's marks after the script ran and after
// each later step, and how many watches of the system's setting the script left.
//
//     node palette.mjs LEM_JS CASE
//
// CASE is JSON: `style`, the root's computed style the script reads first (`color-scheme` and the
// `--agterm-*` variables); `system`, `dark` or `light`; and `then`, the later steps, each one of
// `{ "system": "light" }` (the system's setting changes), `{ "style": {...} }` (the computed style is
// now this) and `{ "event": "DOMContentLoaded" }` (the window says it).
import { readFileSync } from 'node:fs'
import { runInNewContext } from 'node:vm'

const [, , script, given] = process.argv
const scenario = JSON.parse(given)
let style = scenario.style ?? {}
const root = { dataset: {} }
const system = {
  matches: scenario.system === 'dark',
  watches: [],
  addEventListener (name, watch) { if (name === 'change') this.watches.push(watch) }
}
const listeners = new Map()
const context = {
  document: { documentElement: root },
  getComputedStyle: () => ({
    colorScheme: style['color-scheme'] ?? 'normal',
    getPropertyValue: name => style[name] ?? ''
  }),
  matchMedia: () => system,
  addEventListener: (name, listener) => listeners.set(name, [...(listeners.get(name) ?? []), listener])
}
runInNewContext(readFileSync(script, 'utf8'), context)
const seen = [{ ...root.dataset }]
for (const step of scenario.then ?? []) {
  if (step.system) {
    system.matches = step.system === 'dark'
    for (const watch of system.watches) watch({ matches: system.matches })
  }
  if (step.style) style = step.style
  if (step.event) for (const listener of listeners.get(step.event) ?? []) listener()
  seen.push({ ...root.dataset })
}
console.log(JSON.stringify({ seen, watches: system.watches.length }))
