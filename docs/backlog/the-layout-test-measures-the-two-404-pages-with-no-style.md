---
worth: no
where: tests/browser/test_site_layout.py
added: 2026-11-28
---
# The layout test measures the two 404 pages with no style

`tests/browser/test_site_layout.py` serves the built site at `/` on loopback and opens each page,
the two 404 pages among them. Zensical writes `_site/docs/404.html` with absolute paths under the
published site's address, `href="/lem/docs/assets/lem-site.css"` and
`src="/lem/docs/assets/lem-scheme.js"` (read from a build on 2026-11-28), while `index.html` uses
`./assets/lem-scheme.js`; `_site/404.html` does the same. At `/` those paths give 404, so the
layout test measures both 404 pages with no style and no script, in light and in dark, and passes.
A reader of the published site, at `/lem/`, gets the style.

Decided against: no reader of the published site meets it; only the test's view of two pages is short.
