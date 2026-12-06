// A picture of a task (an `a.pic` link: the Images card, a before and after pair, a picture of the Files
// tab, a picture of a document) opens large over the board in PhotoSwipe at a click, and the board stays
// as it was under it. The link's address is the picture at its full size, which a click with a modifier
// key or the middle button still opens as the browser does. The gallery is the pictures of the document
// that holds the clicked one, else those of its card, or of the Files tab's view, outside the card's
// documents, in the order of the page; a picture alone opens with no arrows. PhotoSwipe needs the size of
// each picture, which the server does not send (a document's pictures are drawn in the browser), so the
// click reads it in the browser: from the picture on the page once it has loaded, else from a load of its
// address.
//
// From the click to the close, no key reaches the board's own: Escape closes the picture and not the
// task, the arrows move in the gallery, and J, K and the keys of the views wait. The board's controllers
// read the keys on the window; a key stops on the document before it gets there, where PhotoSwipe, which
// listens on the document too, still reads it. A key with Cmd, Ctrl or Alt, which PhotoSwipe leaves to
// the browser, stops on the window already, before the search reads it (Cmd-K, search.js). PhotoSwipe
// reads no key until it starts to open, and closes on none while it opens (a third of a second), so an
// Escape in that time is kept here: it stops the opening, or closes the picture once it is open. An
// opening that Escape stops, or that a move of the panel to another tab stops, gives the board its keys
// back at once, before its reads end.
//
// The open picture lives through the board's refresh: PhotoSwipe's root and its stylesheet stand in one
// element of the body, outside every part the stream pushes, which a morph keeps (data-turbo-permanent),
// and the gallery holds its own list of the pictures, so a redraw of the links under it closes nothing.
import { Controller } from '@hotwired/stimulus'
import PhotoSwipe from 'photoswipe'
import STYLE from 'photoswipe/style.css'
import { icon } from '../charts.js'

// a markdown document (parts.html, `document`), and what holds the pictures outside one
const DOCUMENT = '.md'
const AROUND = '.card, .av-body'
const HOLDER = 'pictures-large'

// the opening that reads the sizes of a gallery now, and the PhotoSwipe that shows a picture
let opening = null
let shown = null

window.addEventListener('keydown', ev => {
  if ((opening || shown) && (ev.metaKey || ev.ctrlKey || ev.altKey)) ev.stopImmediatePropagation()
}, true)

// added before PhotoSwipe's own listener on the document, which stopPropagation leaves to run
document.addEventListener('keydown', ev => {
  if (!opening && !shown) return
  ev.stopPropagation()
  if (ev.key !== 'Escape') return
  if (opening) stop()
  else if (!shown.opener.isOpen) {
    const pswp = shown
    pswp.on('openingAnimationEnd', () => pswp.close())
  }
})

// The opening that reads a gallery's sizes stops and gives the keys back to the board at once, before its
// reads end: none of them opens a picture after it.
function stop () {
  if (opening) opening.stopped = true
  opening = null
}

// No picture stays over a page Turbo leaves: the opening stops, and the PhotoSwipe closes at once. Its own
// destroy() only closes a picture that is open, and leaves one that still fades in (a third of a second)
// as it is, so that one is marked as closing first, which destroys it at once.
function drop () {
  stop()
  if (!shown) return
  if (!shown.opener.isOpen) shown.isDestroying = true
  shown.destroy()
}

// The pictures the picture `link` opens with, in the order of the page: those of its document, else
// those of its card outside the card's documents.
export function galleryOf (link) {
  const doc = link.closest(DOCUMENT)
  if (doc) return [...doc.querySelectorAll('a.pic[href]')]
  const around = link.closest(AROUND) ?? link.parentElement
  return [...around.querySelectorAll('a.pic[href]')].filter(each => !each.closest(DOCUMENT))
}

// A picture of the gallery with its size in pixels. A picture that does not load takes the window's
// size, and PhotoSwipe says in its place that it did not load.
async function sized (link) {
  const src = link.href
  const img = link.querySelector('img')
  const alt = img?.alt ?? ''
  let read = img?.complete && img.naturalWidth && img.currentSrc === src ? img : null
  if (!read) {
    read = new Image()
    read.src = src
    try {
      await read.decode()
    } catch {
      return { src, alt, width: window.innerWidth, height: window.innerHeight }
    }
  }
  return { src, alt, width: read.naturalWidth, height: read.naturalHeight }
}

function holder () {
  let found = document.getElementById(HOLDER)
  if (found) return found
  found = document.createElement('div')
  found.id = HOLDER
  found.setAttribute('data-turbo-permanent', '')
  const style = document.createElement('style')
  style.textContent = STYLE
  found.append(style)
  document.body.append(found)
  return found
}

function show (items, index) {
  const pswp = new PhotoSwipe({
    dataSource: items,
    index,
    appendToEl: holder(),
    // a fade needs no picture on the page, which a redraw may have replaced by the time it closes
    showHideAnimationType: 'fade',
    bgOpacity: 0.94,
    // the gallery is in the order of the page, from its first picture to its last
    loop: false,
    arrowPrevSVG: icon('chevron-left'),
    arrowNextSVG: icon('chevron-right'),
    closeSVG: icon('xmark'),
    zoomSVG: `<span class="pz-in">${icon('plus')}</span><span class="pz-out">${icon('minus')}</span>`,
    arrowPrevTitle: 'The picture before · Left arrow',
    arrowNextTitle: 'The next picture · Right arrow',
    closeTitle: 'Close · Escape',
    zoomTitle: 'Zoom · Z',
    errorMsg: 'The picture did not load.',
  })
  pswp.on('destroy', () => { if (shown === pswp) shown = null })
  shown = pswp
  pswp.init()
}

export default class extends Controller {
  connect () {
    this.onClick = ev => this.open(ev)
    this.element.addEventListener('click', this.onClick)
    // a page Turbo keeps for the back button keeps no open picture
    document.addEventListener('turbo:before-cache', drop)
    // a picture whose gallery is still read does not open over the tab the panel moves to
    document.addEventListener('turbo:before-frame-render', stop)
  }

  disconnect () {
    this.element.removeEventListener('click', this.onClick)
    document.removeEventListener('turbo:before-cache', drop)
    document.removeEventListener('turbo:before-frame-render', stop)
  }

  async open (ev) {
    const link = ev.target instanceof Element ? ev.target.closest('a.pic[href]') : null
    if (!link || ev.defaultPrevented || ev.button !== 0 || ev.metaKey || ev.ctrlKey || ev.shiftKey || ev.altKey) return
    ev.preventDefault()
    if (shown || opening) return
    const links = galleryOf(link)
    const now = { stopped: false }
    opening = now
    try {
      const items = await Promise.all(links.map(sized))
      if (!now.stopped) show(items, links.indexOf(link))
    } finally {
      // an Escape or a move may have stopped this opening already, and a new one may have started
      if (opening === now) opening = null
    }
  }
}
