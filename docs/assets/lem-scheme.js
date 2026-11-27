/* The color scheme of Lem's site, the docs and the landing page: light, dark, or the device's
   (system). The reader's pick is one key of localStorage, "lem-scheme", with the value "light" or
   "dark"; no key is system. Both sites are on one origin, so a pick on one holds on the other.

   The page loads this script in <head>, with no defer, so the scheme is on <html> before the text
   paints: data-lem-scheme="light|dark", which the landing page's style keys on, and the
   color-scheme. On a page of the docs, whose <body> has Zensical's data-md-color-scheme, it also sets that
   to "default" or "slate", which Zensical's style and lem-site.css key on; the docs' header calls
   window.lemScheme.apply() right after its switch, since <body> does not exist yet in <head>.

   It fills each [data-lem-scheme-switch] with three buttons, light, dark and system, and marks the
   one that is on with aria-pressed. It shows the dark file of each <picture> in dark and the light
   one in light, whatever the device's scheme: a <source media="(prefers-color-scheme: dark)">
   gets the media "all" or "not all". The pages keep that media text, which GitHub reads. It also
   sets the favicon to the night mark in dark. While system is on, a change of the device's scheme
   turns an open page, and a pick in one tab turns the other open tabs of the site. */
(() => {
  const KEY = 'lem-scheme'
  const PICKS = ['light', 'dark']
  const here = document.currentScript ? document.currentScript.src : window.location.href
  const device = window.matchMedia('(prefers-color-scheme: dark)')
  const FAVICON = { light: 'lem-mark.svg', dark: 'lem-mark-night.svg' }
  // Lucide's sun, moon and monitor (NOTICE), as Zensical's icon set ships them.
  const ICONS = {
    light: '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"/>',
    dark: '<path d="M20.985 12.486a9 9 0 1 1-9.473-9.472c.405-.022.617.46.402.803a6 6 0 0 0 8.268 8.268c.344-.215.825-.004.803.401"/>',
    system: '<rect width="20" height="14" x="2" y="3" rx="2"/><path d="M8 21h8M12 17v4"/>'
  }

  function picked () {
    try {
      const value = window.localStorage.getItem(KEY)
      return PICKS.includes(value) ? value : 'system'
    } catch {
      return 'system'
    }
  }

  function pick (name) {
    try {
      if (PICKS.includes(name)) window.localStorage.setItem(KEY, name)
      else window.localStorage.removeItem(KEY)
    } catch {
      // A browser that keeps nothing still turns this page.
    }
    apply()
  }

  function scheme () {
    const name = picked()
    if (name !== 'system') return name
    return device.matches ? 'dark' : 'light'
  }

  function fill (box) {
    box.classList.add('lem-scheme-switch')
    box.setAttribute('role', 'group')
    box.setAttribute('aria-label', 'Color scheme')
    for (const name of [...PICKS, 'system']) {
      const button = document.createElement('button')
      button.type = 'button'
      button.className = 'lem-scheme-button'
      button.dataset.lemSchemePick = name
      button.title = name
      button.setAttribute('aria-label', name)
      button.innerHTML = `<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">${ICONS[name]}</svg>`
      button.addEventListener('click', () => pick(name))
      box.append(button)
    }
    box.dataset.lemSchemeSwitch = 'filled'
  }

  function apply () {
    const now = scheme()
    const on = picked()
    const root = document.documentElement
    root.dataset.lemScheme = now
    root.style.colorScheme = now
    const body = document.body
    if (body && body.hasAttribute('data-md-color-scheme')) {
      body.setAttribute('data-md-color-scheme', now === 'dark' ? 'slate' : 'default')
    }
    for (const box of document.querySelectorAll('[data-lem-scheme-switch]')) {
      if (box.dataset.lemSchemeSwitch !== 'filled') fill(box)
      for (const button of box.querySelectorAll('[data-lem-scheme-pick]')) {
        button.setAttribute('aria-pressed', String(button.dataset.lemSchemePick === on))
      }
    }
    for (const source of document.querySelectorAll('picture > source[media]')) {
      if (!source.dataset.lemScheme) {
        const media = source.getAttribute('media')
        if (/prefers-color-scheme:\s*dark/.test(media)) source.dataset.lemScheme = 'dark'
        else if (/prefers-color-scheme:\s*light/.test(media)) source.dataset.lemScheme = 'light'
        else continue
      }
      source.media = source.dataset.lemScheme === now ? 'all' : 'not all'
    }
    const favicon = new URL(FAVICON[now], here).href
    for (const link of document.querySelectorAll('link[rel~="icon"]')) {
      if (link.href !== favicon) link.href = favicon
    }
  }

  window.lemScheme = { apply }
  apply()
  device.addEventListener('change', apply)
  window.addEventListener('storage', (event) => {
    if (event.key === KEY || event.key === null) apply()
  })
  document.addEventListener('DOMContentLoaded', apply)
})()
