// The maintainer's lint of Lem's JavaScript: JavaScript Standard Style through neostandard, whole,
// with no option of ours that changes a style rule. Nobody who installs the plugin runs it.
//
//     npm ci                       eslint and neostandard, at the versions of package-lock.json
//     npx eslint .                 the lint, silent when every file follows the style
//     npx eslint . --fix           what the style can fix by itself
//
// neostandard's base gives every file Node's globals and window, document and navigator. Each group
// below adds the globals of where its files run.
import { defineConfig, globalIgnores } from 'eslint/config'
import { neostandard } from 'neostandard'

// The file a browser runs as it is, as a classic script: the palette every page of Lem loads.
const PALETTE = 'skills/lem/assets/lem.js'

export default defineConfig([
  globalIgnores([
    // The board's built files and Pele's own, which tools/board-kit writes (its README).
    'skills/lem/assets/vendor/',
    '**/node_modules/',
    '.venv/',
    '.claude/',
    '.lem/',
    'mutants/',
    '_site/',
    // The engine's declarations, which an interactive Claude Code lays beside a hooks module it
    // loads from a --plugin-dir folder (its plugin-authoring reference): never ours to lint.
    '.claude-plugin/types/',
  ]),
  // Every JavaScript and TypeScript file, those of no group below too: tools/board-kit/*.mjs, the
  // board's build, and tests/board-cdp.mjs, the driver of headless Chrome, are Node's, and
  // hooks/mod/*.ts is the plugin's hooks module, which Claude Code and Node run as it is.
  ...neostandard({ ts: true }),
  // The board's sources: ES modules for the browser, which esbuild bundles into one classic script.
  {
    files: ['tools/board-kit/**/*.js'],
    extends: [neostandard({ env: ['browser'] })],
  },
  {
    files: [PALETTE],
    extends: [neostandard({ env: ['browser'] })],
    languageOptions: { sourceType: 'script' },
  },
])
