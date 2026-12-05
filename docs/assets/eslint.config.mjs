// The lint of the site's script: JavaScript Standard Style through neostandard, as the root's
// eslint.config.mjs holds Lem's other JavaScript. ESLint takes the nearest config file of each file,
// so this one holds docs/assets/, and zensical.toml leaves it off the site. lem-scheme.js,
// lem-transcripts.js and lem-chart-theme.js are classic scripts for the browser; vendor/ holds
// Mermaid's own bundle as its package ships it (NOTICE), which no lint of ours reads.
import { defineConfig, globalIgnores } from 'eslint/config'
import { neostandard } from 'neostandard'

export default defineConfig([
  globalIgnores(['vendor/']),
  ...neostandard({ env: ['browser'] }),
  {
    files: ['lem-scheme.js', 'lem-transcripts.js', 'lem-chart-theme.js'],
    languageOptions: { sourceType: 'script' },
  },
])
