// The board's two loading signs, which the stream controller (controllers/stream.js) puts up and takes
// away: "Loading ..." on the card whose task's panel the owner clicked, from the click until the task's
// frame is in (or its fetch failed), and "Loading ..." over the board of a tab shown again, until the
// page it missed renders.
//
// The server never draws a sign, so a push's morph of the card, or a refresh's morph of the page, would
// take an element of the browser's own away. A sign is a permanent element (data-turbo-permanent, with
// an id the server never renders), which a morph leaves where it is; the card's mark that hides its time
// while the sign shows is a data-js-* attribute, which a morph keeps too (app.js).
const SIGN = 'Loading ...'
const CARD = 'data-js-loading'
const PAGE = 'board-loading'

function sign (tag, id, look) {
  const made = document.createElement(tag)
  made.id = id
  made.className = `${look} lem-loading`
  made.setAttribute('data-turbo-permanent', '')
  made.setAttribute('role', 'status')
  made.textContent = SIGN
  return made
}

// "Loading ..." on the card of a task, in place of its time, until `done`
export function cardLoading (card) {
  done()
  const top = card.querySelector('.tc-top')
  if (!top) return
  card.setAttribute(CARD, '')
  top.insertBefore(sign('span', `loading-${card.dataset.task}`, 'tc-loading'), top.querySelector('.tc-time'))
}

// "Loading ..." over the board, until `pageDone`
export function pageLoading () {
  if (!document.getElementById(PAGE)) document.body.append(sign('div', PAGE, PAGE))
}

// the card's sign taken away
export function done () {
  for (const card of document.querySelectorAll(`[${CARD}]`)) card.removeAttribute(CARD)
  for (const made of document.querySelectorAll('.tc-loading.lem-loading')) made.remove()
}

// the board's sign taken away
export function pageDone () {
  document.getElementById(PAGE)?.remove()
}
