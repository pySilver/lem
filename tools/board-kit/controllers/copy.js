// A control that copies a text (a branch's name, an artifact's path) and shows a check for a moment.
// A copy the browser refuses shows "Copy failed" and no check, also while an earlier check shows.
import { Controller } from '@hotwired/stimulus'

const SHOWN = 1500

export default class extends Controller {
  static values = { text: String }

  // A button that Turbo's cache puts back on Back keeps the marks it had, with no timer to end them.
  connect () {
    this.clear()
  }

  disconnect () {
    clearTimeout(this.timer)
  }

  async copy (ev) {
    ev.preventDefault()
    const copied = await this.written()
    this.clear()
    if (!copied) {
      this.element.setAttribute('data-js-copy-failed', '')
      return
    }
    this.element.setAttribute('data-js-done', '')
    this.timer = setTimeout(() => this.element.removeAttribute('data-js-done'), SHOWN)
  }

  async written () {
    try {
      await navigator.clipboard.writeText(this.textValue)
      return true
    } catch {
      return this.selected()
    }
  }

  // A page without the clipboard copies through a selection: one without its permission, and one served over plain HTTP,
  // which has no navigator.clipboard (the board through the tailnet's door, on the owner's phone). A throw is a refusal
  // too. The field is read-only so that a phone opens no keyboard, and the range is set too, as a phone's Safari selects
  // nothing on select() alone (the select package of clipboard.js does the same).
  selected () {
    const area = Object.assign(document.createElement('textarea'), { value: this.textValue, readOnly: true, className: 'copy-source' })
    document.body.append(area)
    area.select()
    area.setSelectionRange(0, area.value.length)
    try {
      return document.execCommand('copy')
    } catch {
      return false
    } finally {
      area.remove()
    }
  }

  clear () {
    clearTimeout(this.timer)
    this.element.removeAttribute('data-js-done')
    this.element.removeAttribute('data-js-copy-failed')
  }
}
