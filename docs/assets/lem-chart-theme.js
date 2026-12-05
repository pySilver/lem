/* One rule more for the site's charts. Zensical's loader gives Mermaid its own CSS, which colors
   each part of a chart with the variables of lem-site.css, but has no rule for Mermaid 12's box
   behind an edge's words (.labelBkg). Mermaid fills that box with its default theme's light gray at
   half its strength, and in dark the words of each edge then stand in a pale rectangle on the
   chart's ground. This script loads after the site's Mermaid and before Zensical's bundle, and
   adds a rule that empties that box to the CSS that Zensical gives: the words keep the ground of
   their own span, --md-mermaid-label-bg-color, in light and in dark. */
(() => {
  const EMPTY_LABEL_BOX = '.labelBkg{background-color:transparent}'
  const mermaid = window.mermaid
  const initialize = mermaid.initialize.bind(mermaid)

  mermaid.initialize = (config) => initialize({
    ...config,
    themeCSS: `${config.themeCSS || ''}${EMPTY_LABEL_BOX}`
  })
})()
