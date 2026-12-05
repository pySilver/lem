// Lem's palette: the colors of agterm's theme on a page agterm opens, else Lem's own, light or dark.
// Every page of Lem loads this file beside lem.css, in its head, after the stylesheet link, so the
// board and the onboarding page cannot choose apart.
//
// agterm gives every page it opens its theme as CSS variables on the root, `--agterm-background`,
// `--agterm-foreground` and `--agterm-color-0` to `-15`, by a stylesheet it puts in at document start,
// before the page's own styles (HtmlOverlayTheme.stylesheet in agterm's source, read on 2026-12-05).
// A page it shows by its address (the board, which lem serve sends) gets only the variables; a file
// page gets `color-scheme: dark` or `light` beside them, by agterm's own rule. Where the background is
// there, this marks the page `data-theme="agterm"`, and lem.css takes every color from the theme under
// that mark. The background's lightness still says light or dark, by Lem's rule and not agterm's (the
// WCAG luminance at the middle of its range, 0.18, a gray of lightness 50), for the logo and for what
// lem.css keeps per palette. A theme changed while a page is open shows at its next load (agterm loads
// a file page again by itself), and this watches nothing.
//
// A page with agterm's color-scheme and no variables takes Lem's palette of that scheme, read on the
// root before this sets the mark that lem.css keys its two palettes on, since a color-scheme that
// lem.css set first would hide agterm's. Anything else (a page opened in a browser, a phone) takes
// Lem's palette by the system's setting, and again when it changes.
(() => {
  const root = document.documentElement
  const mark = dark => { root.dataset.palette = dark ? 'dark' : 'light' }
  // agterm's background, dark or light by Lem's rule, or null on a page with no theme of agterm
  const agterm = () => {
    const found = getComputedStyle(root).getPropertyValue('--agterm-background').trim().match(/^#([0-9a-f]{6})/i)
    if (!found) return null
    const [r, g, b] = [0, 2, 4].map(at => parseInt(found[1].slice(at, at + 2), 16) / 255)
      .map(c => (c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b < 0.18
  }
  const themed = dark => {
    root.dataset.theme = 'agterm'
    mark(dark)
  }
  let theme = agterm()
  if (theme !== null) return themed(theme)
  const chosen = getComputedStyle(root).colorScheme.trim()
  if (chosen === 'dark' || chosen === 'light') return mark(chosen === 'dark')
  const system = matchMedia('(prefers-color-scheme: dark)')
  mark(system.matches)
  const follow = ev => { if (theme === null) mark(ev.matches) }
  system.addEventListener('change', follow)
  // agterm may add its variables after this ran: the first read after the page loaded settles it
  for (const moment of ['DOMContentLoaded', 'load']) {
    addEventListener(moment, () => { if (theme === null && (theme = agterm()) !== null) themed(theme) }, { once: true })
  }
})()
