// A box that scrolls inside itself fades at each edge where it cuts its content: the start once it is
// scrolled, the end while more is beyond it. A list scrolls down (the default); a box with
// data-edges-axis-value="x" scrolls sideways, as the chart of a task's time does in a narrow card.
// The classes are data-js-* attributes, which a morph keeps. The box is watched for its own size,
// as a card narrows with the window or with the panel's grip.
import { Controller } from '@hotwired/stimulus'

export default class extends Controller {
  static values = { axis: { type: String, default: 'y' } }

  connect () {
    this.update = () => this.edges()
    this.element.addEventListener('scroll', this.update, { passive: true })
    document.addEventListener('turbo:morph', this.update)
    this.sized = new ResizeObserver(this.update)
    this.sized.observe(this.element)
    this.edges()
  }

  disconnect () {
    this.element.removeEventListener('scroll', this.update)
    document.removeEventListener('turbo:morph', this.update)
    this.sized.disconnect()
  }

  edges () {
    const box = this.element
    const [at, seen, whole] = this.axisValue === 'x'
      ? [box.scrollLeft, box.clientWidth, box.scrollWidth]
      : [box.scrollTop, box.clientHeight, box.scrollHeight]
    box.toggleAttribute('data-js-cut-start', at > 1)
    box.toggleAttribute('data-js-cut-end', at + seen < whole - 1)
  }
}
