// The New task overlay (board/templates/new-task.html). "+" in both bars (data-new-open), and N, which
// hotkeys.js turns into a click on the "+" in view, open it over the view on the screen with the cursor in its
// box. Escape, Cancel or a click on the dimmed board beside the box close it and give the focus back; what the
// owner typed and the images he added stay, so the next N shows them again. A click closes it only when its press
// was beside the box too: a press in the box released beside it (a drag that selects the words) is a click on the
// overlay itself, and leaves it open.
//
// An image comes in three ways: pasted into the overlay, dropped on it, or picked with "Add image" (on a phone,
// its photo picker). Each is checked by its type, as the start act checks it again by its first bytes
// (board/acts/images.py): PNG, JPEG, GIF or WebP, ten at most. Another format is refused at once with the act's
// own line, and is not added. The images are held in the file input's own `files` (a DataTransfer), so the
// form posts them with no script of its own, and each shows as a preview with an "×" that removes it.
//
// The box, the file input and the previews are one data-turbo-permanent part (nt-draft-WORKSPACE), so the
// board's refresh and a visit keep them. Both answers of a start are a 303 that Turbo follows, and the address
// after it tells them apart (turbo:submit-end's fetchResponse.location, which Turbo sets before the page it
// lands on renders): a refused start comes back with new=open, the server draws the overlay open with the
// act's note in it, and the draft stays; any other answer empties the draft. A close takes new=open and the
// note out of the address, so a later refresh draws the overlay closed and with no note.
//
// While the overlay is open its keys are read on window in the capture phase, as search.js reads its own:
// Escape closes it, Cmd-Enter (Ctrl-Enter off the Mac) starts the task, and no other key reaches the board's
// keys behind it (hotkeys.js, drawer.js), so Escape never closes the task's panel under it.
import { Controller } from '@hotwired/stimulus'
import { session } from '@hotwired/turbo'

const TAKES = new Set(['image/png', 'image/jpeg', 'image/gif', 'image/webp'])
const MOST = 10
// The subtypes of a type that name no format, and the words of a format's name (images.py GENERIC and NAME).
const GENERIC = new Set(['octet-stream', 'plain'])
const NAME = /^[a-z0-9]{1,12}$/

// The name of a file's format for the refusal, from its type, else its extension, else "This file", as the act
// names it when the first bytes say nothing (images.py `format_named`).
export function formatOf (file) {
  const subtype = String(file.type || '').split(';')[0].split('/').pop().split('+')[0].trim().toLowerCase().replace(/^x-/, '')
  const name = String(file.name || '')
  const dot = name.lastIndexOf('.')
  const suffix = dot > 0 ? name.slice(dot + 1).toLowerCase() : ''
  const found = [subtype, suffix].find(one => one && !GENERIC.has(one) && NAME.test(one))
  return found ? found.toUpperCase() : 'This file'
}

const plainClick = ev => !(ev.metaKey || ev.ctrlKey || ev.shiftKey || ev.altKey || ev.button > 0)

export default class extends Controller {
  static targets = ['form', 'files', 'shots', 'error']

  initialize () {
    // where the focus was when the overlay opened, for a close
    this.back = null
    // the images held, in the order they came, and the object addresses of their previews; both are read
    // again when the permanent part comes in (filesTargetConnected), which Turbo may move into a new page
    // after this controller connected
    this.held = []
    this.urls = []
    // whether the last press was on the dimmed board beside the box
    this.pressedBeside = false
  }

  connect () {
    this.onKey = ev => this.key(ev)
    this.onOpen = ev => {
      const link = ev.target instanceof Element ? ev.target.closest('[data-new-open]') : null
      if (link && plainClick(ev)) { ev.preventDefault(); this.open() }
    }
    // the focus stays in the overlay, unless another dialog (the search) lies over it
    this.onFocus = ev => {
      const into = ev.target instanceof Element ? ev.target : null
      if (!this.isOpen || !into || this.element.contains(into) || into.closest('[aria-modal="true"]')) return
      this.focusWords()
    }
    this.onEnd = ev => this.ended(ev)
    // a page Turbo keeps for the back button keeps no open overlay
    this.onCache = () => this.element.removeAttribute('data-js-open')
    window.addEventListener('keydown', this.onKey, true)
    document.addEventListener('click', this.onOpen)
    document.addEventListener('focusin', this.onFocus)
    document.addEventListener('turbo:submit-end', this.onEnd)
    document.addEventListener('turbo:before-cache', this.onCache)
  }

  // the permanent part, here from the start or moved in from the page before: its images, and the cursor
  // in its box when the server drew the overlay open (a start that came back refused)
  filesTargetConnected (input) {
    this.held = [...input.files]
    this.show()
    if (this.isOpen) this.focusWords()
  }

  disconnect () {
    window.removeEventListener('keydown', this.onKey, true)
    document.removeEventListener('click', this.onOpen)
    document.removeEventListener('focusin', this.onFocus)
    document.removeEventListener('turbo:submit-end', this.onEnd)
    document.removeEventListener('turbo:before-cache', this.onCache)
    this.forgetUrls()
  }

  get isOpen () {
    return this.element.hasAttribute('data-js-open')
  }

  get words () {
    return this.element.querySelector('textarea')
  }

  open () {
    if (!this.isOpen) {
      const from = document.activeElement
      this.back = from instanceof HTMLElement && from !== document.body && !this.element.contains(from) ? from : null
      this.element.setAttribute('data-js-open', '')
    }
    this.focusWords()
  }

  focusWords () {
    const words = this.words
    if (!words) return
    words.focus({ preventScroll: true })
    words.setSelectionRange(words.value.length, words.value.length)
  }

  // closes the overlay and keeps the draft; the focus goes back to where it was
  close () {
    if (!this.isOpen) return
    this.element.removeAttribute('data-js-open')
    this.unaddress()
    const back = this.back
    this.back = null
    if (back?.isConnected) back.focus({ preventScroll: true })
    else if (this.element.contains(document.activeElement)) document.activeElement.blur()
  }

  // new=open and the note of a refused start leave the address, which still names the same view
  unaddress () {
    const url = new URL(window.location.href)
    if (!url.searchParams.has('new')) return
    url.searchParams.delete('new')
    url.searchParams.delete('note')
    session.history.replace(url, session.history.restorationIdentifier)
  }

  cancel () {
    this.close()
  }

  press (ev) {
    this.pressedBeside = ev.target === this.element
  }

  // a click on the dimmed board beside the box, whose press was there too
  click (ev) {
    if (ev.target === this.element && this.pressedBeside) this.close()
  }

  key (ev) {
    if (!this.isOpen || ev.isComposing) return
    const take = () => { ev.preventDefault(); ev.stopImmediatePropagation() }
    if (ev.key === 'Escape') {
      take()
      this.close()
    } else if (ev.key === 'Enter' && (ev.metaKey || ev.ctrlKey)) {
      take()
      this.formTarget.requestSubmit()
    } else if (!(ev.metaKey || ev.ctrlKey || ev.altKey)) {
      // the key types or moves the focus in the overlay, and no key of the board acts behind it
      ev.stopImmediatePropagation()
    }
  }

  paste (ev) {
    const files = [...(ev.clipboardData?.files ?? [])]
    if (!files.length) return
    ev.preventDefault()
    this.add(files)
  }

  over (ev) {
    if (ev.dataTransfer?.types?.includes('Files')) ev.preventDefault()
  }

  drop (ev) {
    const files = [...(ev.dataTransfer?.files ?? [])]
    if (!files.length) return
    ev.preventDefault()
    this.add(files)
  }

  pick () {
    this.filesTarget.click()
  }

  // the picker put only what was picked in the input: the images held before come first again
  picked () {
    const files = [...this.filesTarget.files]
    this.hold(this.held)
    this.add(files)
  }

  remove ({ params: { at } }) {
    this.say('')
    this.hold(this.held.filter((_, index) => index !== at))
  }

  // adds the images the board takes, and says the act's line for another format or one too many
  add (files) {
    const other = files.find(file => !TAKES.has(file.type))
    const taken = [...this.held, ...files.filter(file => TAKES.has(file.type))]
    if (taken.length > MOST) {
      this.say(`A start takes at most ${MOST} images, and this one has ${taken.length}: remove the ones the task can do without.`)
      return
    }
    this.say(other ? `${formatOf(other)} is no image the board takes: PNG, JPEG, GIF or WebP.` : '')
    this.hold(taken)
  }

  hold (files) {
    const data = new DataTransfer()
    for (const file of files) data.items.add(file)
    this.filesTarget.files = data.files
    this.held = [...data.files]
    this.show()
  }

  say (line) {
    this.errorTarget.textContent = line
    this.errorTarget.hidden = !line
  }

  forgetUrls () {
    for (const url of this.urls) URL.revokeObjectURL(url)
    this.urls = []
  }

  // one preview with its "×" for each image held
  show () {
    this.forgetUrls()
    const shots = this.held.map((file, at) => {
      const url = URL.createObjectURL(file)
      this.urls.push(url)
      const shot = document.createElement('figure')
      shot.className = 'nt-shot'
      const picture = document.createElement('img')
      picture.src = url
      picture.alt = `Image ${at + 1}`
      const remove = document.createElement('button')
      remove.type = 'button'
      remove.textContent = '×'
      remove.title = 'Remove this image'
      remove.setAttribute('aria-label', `Remove image ${at + 1}`)
      remove.dataset.action = 'new-task#remove'
      remove.dataset.newTaskAtParam = String(at)
      shot.append(picture, remove)
      return shot
    })
    if (this.hasShotsTarget) this.shotsTarget.replaceChildren(...shots)
  }

  // after the overlay's own start: the draft stays when the start came back refused (new=open) or did not
  // reach the server, and is emptied when it went through
  ended (ev) {
    if (!this.hasFormTarget || ev.target !== this.formTarget) return
    const location = ev.detail?.fetchResponse?.location
    if (!ev.detail?.success || !location || new URL(location).searchParams.get('new') === 'open') return
    this.words.value = ''
    this.say('')
    this.hold([])
    this.back = null
    this.element.removeAttribute('data-js-open')
  }
}
