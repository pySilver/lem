/**
 * Lem's hooks module: the wiring of `reloader.ts` to Claude Code.
 *
 * `hooks/hooks.json` names it under `modules`, so it loads where Claude Code
 * runs hooks modules, beside the plugin's command hooks, which run with or
 * without it. Every call of the engine (`$`) is in this file, which is what
 * `claude plugin validate` follows; the rule lives in `reloader.ts`, behind
 * its `Host`, where `node --test` reaches it with a host made from memory.
 *
 * At its session's start the module:
 *  - sets `LEM_PLUGIN_ROOT` to its own folder, for the session's `lem`
 *    commands; after a reload the export that the `session-start` hook wrote
 *    into `CLAUDE_ENV_FILE` at the session's start wins in the session's shell,
 *    and a reload fires no SessionStart hook, so those commands still see the
 *    folder the session started on (Claude Code 2.1.346, 2026-12-13): they
 *    read the folder a reload loaded from the session's record, whose `root`
 *    this module writes when it tries, when it checks in, and at its load;
 *  - in a session a person is at, checks in when a reload of this session
 *    loaded it, then looks every `TICK_MS` whether a newer Lem is installed.
 *
 * The version it loaded is read once, from the manifest under its folder by
 * the path Claude Code gave (`$.plugin.root`, never its real path), and kept.
 * The target is read at each look: for an install of `lem@lem`, the entry of
 * Claude Code's list that the session's project loads; for a `--plugin-dir`
 * session, the manifest under the same folder, which a Homebrew upgrade moves
 * when the folder is the `opt` link that `lem session open` names.
 *
 * Any failure ends the module's own work and leaves the session as it was:
 * each hook passes its event on, whatever happens here.
 */

import type { EngineInterface as Engine, On } from 'claude-code'
import {
  ARGS,
  COMMAND,
  TICK_MS,
  installAt,
  installsOf,
  selectedFor,
  versionOf,
  Reloader,
  type Host,
  type Install,
  type Loaded
} from './reloader'

/** When this module loaded: a module that loaded after a session's try is that try's result. */
const LOADED_AT = Date.now()
/** A session id that may name a file. */
const SESSION = /^[A-Za-z0-9-]+$/

let reloader: Reloader | null = null
let begun = false

/** The text of the file at `path`, or null when it does not read. */
async function textAt ($: Engine, path: string): Promise<string | null> {
  try {
    return await $.fs.read(path)
  } catch {
    return null
  }
}

/** Lem's home folder, by the rule of `kernel.paths.home`; null for a relative XDG_CONFIG_HOME. */
async function homeOf ($: Engine): Promise<string | null> {
  const named = await $.env.get('XDG_CONFIG_HOME')
  if (named) return named.startsWith('/') ? `${named}/lem` : null
  const home = await $.env.get('HOME')
  return home ? `${home}/.config/lem` : null
}

/** Claude Code's own folder: `CLAUDE_CONFIG_DIR`, else `~/.claude`. */
async function claudeHomeOf ($: Engine): Promise<string | null> {
  const named = await $.env.get('CLAUDE_CONFIG_DIR')
  if (named) return named
  const home = await $.env.get('HOME')
  return home ? `${home}/.claude` : null
}

/** Lem's installs in Claude Code's list. */
async function installsNow ($: Engine): Promise<Install[]> {
  const claude = await claudeHomeOf($)
  return claude === null ? [] : installsOf(await textAt($, `${claude}/plugins/installed_plugins.json`))
}

/** The record of the session `session` in Lem's home; null where it has no place. */
async function tryPath ($: Engine, session: string): Promise<string | null> {
  if (!SESSION.test(session)) return null
  const home = await homeOf($)
  return home === null ? null : `${home}/reloads/${session}.json`
}

/** The version a reload would load now: the install the project loads, or the manifest under the folder as given. */
async function targetOf ($: Engine, root: string, loadedFrom: Install | null): Promise<string | null> {
  if (loadedFrom === null) return versionOf(await textAt($, `${root}/.claude-plugin/plugin.json`))
  const projects = [await $.session.root(), ...(loadedFrom.project !== null ? [loadedFrom.project] : [])]
  return selectedFor(await installsNow($), projects)?.version ?? null
}

/** Every closure over `$` that the rule uses. */
function hostOf ($: Engine, root: string, loadedFrom: Install | null): Host {
  return {
    now: () => $.clock.now(),
    session: () => $.session.id(),
    target: () => targetOf($, root, loadedFrom),
    promptText: async () => (await $.prompt.read()).text,
    // From the clock only, never from a hook a turn waits on; never `--force`.
    run: async () => (await $.command.run({ command: COMMAND, args: ARGS })).text ?? '',
    readTry: async (session) => {
      const path = await tryPath($, session)
      return path === null ? null : textAt($, path)
    },
    writeTry: async (session, text) => {
      const path = await tryPath($, session)
      if (path === null) throw new Error(`no place for the record of session ${session}`)
      await $.fs.write(path, text)
    },
    homeMarked: async () => {
      const home = await homeOf($)
      return home !== null && (await textAt($, `${home}/lem-state.json`)) !== null
    },
    notice: async (text) => {
      const stored = await $.session.append({ message: { type: 'system', content: [{ type: 'text', text }] } })
      if (stored && typeof stored === 'object' && 'deny' in stored && typeof stored.deny === 'string') throw new Error(stored.deny)
    },
    after: (ms, fn) => {
      $.clock.after(ms, fn)
    },
    debug: (text) => {
      $.ui.log(`lem reload: ${text}`, { to: 'debug' })
    }
  }
}

/** The module's start in a session: the plugin's folder for `lem`, and in a session a person is at, the check-in and the looks. */
async function begin ($: Engine, interactive: boolean): Promise<void> {
  const root = $.plugin.root
  await $.env.set('LEM_PLUGIN_ROOT', root)
  if (!interactive) return
  const loaded: Loaded = { version: versionOf(await textAt($, `${root}/.claude-plugin/plugin.json`)), at: LOADED_AT, root }
  const loadedFrom = installAt(await installsNow($), root)
  const host = hostOf($, root, loadedFrom)
  const made = new Reloader(host, loaded)
  reloader = made
  host.debug(`loaded ${loaded.version ?? 'no version'} from ${root}${loadedFrom === null ? '' : ' (an install of lem@lem)'}`)
  await made.checkIn().catch((error: unknown) => host.debug(`the check-in failed: ${error instanceof Error ? error.message : String(error)}`))
  $.clock.every(TICK_MS, () => {
    made.tick().catch(() => undefined)
  })
}

export function register (on: On): void {
  on('session.start', async ($, e, next) => {
    const result = await next(e)
    if (!begun) {
      begun = true
      begin($, e.isInteractive === true).catch(() => undefined)
    }
    return result
  })
  on('session.end', async ($, e, next) => {
    // A `/clear` ends the conversation, not the module: the looks go on under the next id.
    if (e.reason !== 'clear') reloader?.dispose()
    return next(e)
  })
  on('turn.start', async ($, e, next) => {
    if (e.agentId === undefined) reloader?.turnStarted()
    return next(e)
  })
  on('turn.complete', async ($, e, next) => {
    if (e.agentId === undefined) reloader?.turnEnded()
    return next(e)
  })
  on('prompt.submit', async ($, e, next) => {
    const watching = reloader
    const startsBefore = watching?.promptSubmitting() ?? 0
    let result
    try {
      result = await next(e)
    } catch (error) {
      watching?.promptLeft('dropped', startsBefore)
      throw error
    }
    const entered = result !== null && typeof result === 'object' && 'text' in result && typeof result.text === 'string'
    watching?.promptLeft(!entered ? 'dropped' : typeof e.turnId === 'string' ? 'into-turn' : 'new-turn', startsBefore)
    return result
  })
}
