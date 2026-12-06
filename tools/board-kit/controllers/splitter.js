// The two grips of the board: a drag gives the panel or the sidebar the owner's width, which the cookie
// keeps for every page of the device; a double click gives it its usual width back. The panel's grip is
// at its left edge, and the stylesheet keeps its width inside what the stage holds (two columns of the
// kanban by default, board.css). The sidebar's grip is at its right edge, and holds a drag to 168-320 px
// itself (200 px by default, board.css; `SIDE_NARROWEST` and `SIDE_WIDEST` of src/lem/board/prefs.py).
import { Controller } from '@hotwired/stimulus'
import { write } from './prefs.js'

const SIDE_NARROWEST = 168
const SIDE_WIDEST = 320

export default class extends Controller {
  start (ev) {
    if (ev.button !== 0) return
    ev.preventDefault()
    const grip = this.element
    const stage = document.getElementById('stage')
    const panel = grip.closest('.panel')
    if (!stage || !panel) return
    const right = stage.getBoundingClientRect().right
    const move = e => stage.style.setProperty('--pw', `${Math.round(right - e.clientX)}px`)
    this.drag(ev, move, () => {
      // the width the stylesheet let it have, so that the cookie holds what shows
      const width = Math.round(panel.getBoundingClientRect().width)
      stage.style.setProperty('--pw', `${width}px`)
      write({ pw: width })
    })
  }

  reset (ev) {
    ev.preventDefault()
    document.getElementById('stage')?.style.removeProperty('--pw')
    write({ pw: null })
  }

  // The sidebar's limits are two fixed numbers, so its grip measures nothing at the end of a drag: it keeps
  // the width of the last move and writes that number. A morph of the whole page between that move and the
  // end, which draws the cookie's old width on the shell, then changes nothing the cookie gets.
  side (ev) {
    if (ev.button !== 0) return
    ev.preventDefault()
    const shell = document.getElementById('shell')
    if (!shell) return
    let width = null
    const move = e => {
      const left = shell.getBoundingClientRect().left
      width = Math.min(SIDE_WIDEST, Math.max(SIDE_NARROWEST, Math.round(e.clientX - left)))
      shell.style.setProperty('--sw', `${width}px`)
    }
    this.drag(ev, move, () => {
      if (width === null) return
      document.getElementById('shell')?.style.setProperty('--sw', `${width}px`)
      write({ sw: width })
    })
  }

  sideReset (ev) {
    ev.preventDefault()
    document.getElementById('shell')?.style.removeProperty('--sw')
    write({ sw: null })
  }

  // follow the pointer from `ev` until it is up: `move` at each move, `end` once
  drag (ev, move, end) {
    const grip = this.element
    try { grip.setPointerCapture(ev.pointerId) } catch { /* the moves still reach the grip under the pointer */ }
    grip.classList.add('drag')
    const listened = []
    const up = () => {
      grip.classList.remove('drag')
      for (const [name, fn] of listened) grip.removeEventListener(name, fn)
      end()
    }
    listened.push(['pointermove', move], ['pointerup', up], ['pointercancel', up])
    for (const [name, fn] of listened) grip.addEventListener(name, fn)
  }
}
