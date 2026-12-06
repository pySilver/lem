// The backlog's filter and keys. The filter is in the address (`?q=`, `worth=`, `only=`), and this
// controller holds its one rule: the server draws every item, with the chip the address picks
// (lem_board_pages.backlog_filter), and the list shows only the items where every word typed is in the
// item's title, name, place or text, whose worth (data-worth) is the one picked, and with the fact picked
// (data-stale). Typing filters at once, with no request (200 items take a frame), and the
// address follows with no visit, so that a shared link and a refresh show the same list. A chip (a worth,
// a fact, All) is a visit of its address, with the words typed so far. J and K move a cursor over the
// items shown, Enter opens or closes the one under it, S copies the line that starts a task from it,
// and / goes to the field. The item the address names (#item-KEY, its file's stem, after a `-` for a reviewer's item, as the search's row of an item links to it) opens, takes the
// cursor and comes into view, when the page comes and when the address's # changes.
//
// The groups fold. A group the owner opens or folds by its head stays so on the device: the cookie keeps it (`bl`, the
// group's key with true for open), and the server draws the page with it. Else a group opens as the server says it opens
// first (data-opens-first). A filter, words or a pill, opens each group that holds a hit and stores nothing; when the
// filter goes, each group is again as the owner left it. A link to an item, and J and K, open the group of the item
// they reach and store nothing. An update of the page (a push's morph, which keeps the `open` of a <details>, app.js)
// opens and folds no group.
//
// Read again (R clicks it) is marked busy, its icon turning, from the start of its own visit (`turbo:visit` to its
// address) until a page arrives (`turbo:load`) or its request fails; a push's morph, and a task frame's failed
// request, leave the mark.
import { Controller } from '@hotwired/stimulus'
import { read, write } from './prefs.js'

export default class extends Controller {
  static targets = ['query', 'item', 'group', 'none', 'count', 'chip', 'read']
  static values = { base: String }

  connect () {
    this.drawn = null
    this.onMorph = () => this.filter(false)
    this.onHash = () => this.named()
    this.onVisit = ev => { if (this.reads(ev.detail?.url)) this.readTarget.setAttribute('data-js-busy', '') }
    this.onLoad = () => this.readDone()
    this.onFailed = ev => { if (this.reads(ev.detail?.request?.url)) this.readDone() }
    document.addEventListener('turbo:morph', this.onMorph)
    document.addEventListener('turbo:visit', this.onVisit)
    document.addEventListener('turbo:load', this.onLoad)
    document.addEventListener('turbo:fetch-request-error', this.onFailed)
    window.addEventListener('hashchange', this.onHash)
    this.filter(false)
    this.named()
  }

  disconnect () {
    document.removeEventListener('turbo:morph', this.onMorph)
    document.removeEventListener('turbo:visit', this.onVisit)
    document.removeEventListener('turbo:load', this.onLoad)
    document.removeEventListener('turbo:fetch-request-error', this.onFailed)
    window.removeEventListener('hashchange', this.onHash)
  }

  // whether an address is Read again's
  reads (url) {
    return Boolean(url) && this.hasReadTarget && String(url) === this.readTarget.href
  }

  readDone () {
    if (this.hasReadTarget) this.readTarget.removeAttribute('data-js-busy')
  }

  // the owner opens or folds a group by its head: the device keeps it (the click's own default does the fold)
  fold (ev) {
    const group = ev.currentTarget.closest('details')
    if (!group) return
    const told = this.told()
    write({ bl: { ...told, [group.dataset.key]: !group.open } })
  }

  // the groups the owner opened (true) or folded (false) on this device
  told () {
    const told = read().bl
    return told && typeof told === 'object' && !Array.isArray(told) ? told : {}
  }

  // a group as the owner left it on this device, else as it opens first
  kept (group) {
    const mine = this.told()[group.dataset.key]
    return typeof mine === 'boolean' ? mine : group.hasAttribute('data-opens-first')
  }

  // the group of an item, open on the screen only
  reach (item) {
    const group = item.closest('details.bl-group')
    if (group) group.open = true
  }

  // the item the address names, open, under the cursor and in view; words in the field that hide it go, and the
  // address keeps its # (no history entry)
  named () {
    let id = ''
    try { id = decodeURIComponent(location.hash.slice(1)) } catch { return }
    const item = id.startsWith('item-') ? this.itemTargets.find(node => node.id === id) : null
    if (!item) return
    if (item.hasAttribute('data-js-out') && this.hasQueryTarget && this.queryTarget.value) { this.queryTarget.value = ''; this.filter(false) }
    this.reach(item)
    item.open = true
    for (const other of this.itemTargets) other.toggleAttribute('data-js-cur', other === item)
    requestAnimationFrame(() => item.scrollIntoView({ block: 'start' }))
  }

  // the filter as the address has it
  state () {
    const query = new URLSearchParams(location.search)
    const known = (key) => {
      const value = query.get(key)?.trim()
      return this.chipTargets.some(chip => chip.dataset.key === key && chip.dataset.value === value) ? value : ''
    }
    return { q: this.hasQueryTarget ? this.queryTarget.value : query.get('q') ?? '', worth: known('worth'), only: known('only') }
  }

  address (state) {
    const query = new URLSearchParams()
    for (const key of ['q', 'worth', 'only']) if (state[key]?.trim()) query.set(key, state[key].trim())
    const text = query.toString()
    return `${this.baseValue || location.pathname}${text ? `?${text}` : ''}`
  }

  filter (follow = true) {
    const state = this.state()
    const words = state.q.trim().toLowerCase().split(/\s+/).filter(Boolean)
    let shown = 0
    for (const item of this.itemTargets) {
      const hay = words.length ? this.hay(item) : ''
      const hit = words.every(w => hay.includes(w)) && (!state.worth || item.dataset.worth === state.worth) &&
        (state.only !== 'stale' || item.hasAttribute('data-stale'))
      item.toggleAttribute('data-js-out', !hit)
      if (hit) shown++
    }
    const filtered = Boolean(words.length || state.worth || state.only)
    // the groups open or fold only when the filter changed, so that an update of the page leaves them as they are
    const drawn = JSON.stringify([words, state.worth, state.only])
    const changed = drawn !== this.drawn
    this.drawn = drawn
    for (const group of this.groupTargets) {
      const hit = Boolean(group.querySelector('[data-backlog-target="item"]:not([data-js-out])'))
      group.toggleAttribute('data-js-out', !hit)
      if (changed) group.open = filtered ? hit || group.open : this.kept(group)
    }
    if (this.hasNoneTarget) this.noneTarget.toggleAttribute('data-js-out', !(filtered && !shown && this.itemTargets.length))
    if (this.hasCountTarget) this.countTarget.textContent = filtered ? `${shown} of ${this.itemTargets.length} shown · ` : ''
    // the chips carry the words typed, so that a pick keeps them
    for (const chip of this.chipTargets) {
      const { key, value } = chip.dataset
      const want = key === 'all' ? { q: state.q } : { ...state, [key]: state[key] === value ? '' : value }
      chip.href = this.address(want)
    }
    if (follow) {
      const url = this.address(state)
      if (url !== location.pathname + location.search) history.replaceState(history.state, '', url)
    }
    const cur = this.current()
    if (cur?.hasAttribute('data-js-out')) cur.removeAttribute('data-js-cur')
  }

  // what the words typed are looked for in: the item's title, its name, its place and its text
  hay (item) {
    const text = item.querySelector('.bl-text template')?.content.textContent ?? ''
    return [item.querySelector('.bl-title')?.textContent, item.id.replace(/^item-/, ''), item.querySelector('.bl-where')?.textContent, text].join(' ').toLowerCase()
  }

  pick (ev) {
    if (ev.metaKey || ev.ctrlKey || ev.shiftKey || ev.button > 0) return
    ev.preventDefault()
    window.Turbo.visit(ev.currentTarget.href, { action: 'replace' })
  }

  clear (ev) {
    if (ev.key === 'Escape') {
      ev.preventDefault()
      if (this.queryTarget.value) { this.queryTarget.value = ''; this.filter() } else this.queryTarget.blur()
    } else if (ev.key === 'Enter' || ev.key === 'ArrowDown') {
      ev.preventDefault()
      this.queryTarget.blur()
      this.move(1)
    }
  }

  current () {
    return this.itemTargets.find(item => item.hasAttribute('data-js-cur')) ?? null
  }

  move (step) {
    const shown = this.itemTargets.filter(item => !item.hasAttribute('data-js-out'))
    if (!shown.length) return
    const at = shown.indexOf(this.current())
    const next = shown[at < 0 ? (step > 0 ? 0 : shown.length - 1) : Math.min(shown.length - 1, Math.max(0, at + step))]
    for (const item of this.itemTargets) item.toggleAttribute('data-js-cur', item === next)
    this.reach(next)
    next.scrollIntoView({ block: 'nearest' })
  }

  key (ev) {
    if (ev.metaKey || ev.ctrlKey || ev.altKey || ev.defaultPrevented) return
    if (ev.target instanceof Element && ev.target.closest('input, textarea, select')) return
    const cur = this.current()
    const act = fn => { ev.preventDefault(); fn() }
    if (ev.code === 'KeyJ' || ev.key === 'ArrowDown') act(() => this.move(1))
    else if (ev.code === 'KeyK' || ev.key === 'ArrowUp') act(() => this.move(-1))
    else if (ev.code === 'Slash' && this.hasQueryTarget) act(() => { this.queryTarget.focus(); this.queryTarget.select() })
    else if (ev.key === 'Enter' && cur && !ev.target.closest?.('button, a, summary')) act(() => { cur.open = !cur.open })
    else if (ev.code === 'KeyS' && cur) {
      const copy = cur.querySelector('.bl-actions [data-controller~="copy"]')
      if (copy) act(() => { cur.open = true; copy.click() })
    }
  }
}
