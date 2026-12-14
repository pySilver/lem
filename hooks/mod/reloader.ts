/**
 * Lem's plugin reloads a live Claude Code session once for each newer release
 * (the plan live-sessions-take-a-new-release-without-a-stop, task 4).
 *
 * The rule, on a host that `reload.ts` builds from the engine's `$` and a test
 * builds from memory:
 *  - the version this session loaded is read once, when the module loads, and
 *    kept: a manifest read later names what a reload would load (the target);
 *  - a target newer than the loaded version is tried once in this session, at
 *    its first quiet moment: no main-loop turn runs, no prompt is on its way
 *    in, and the prompt box is empty. Background agents and background shells
 *    do not hold it: `/reload-plugins` leaves them running;
 *  - the try is a record of Lem's home, `reloads/SESSION.json`, written and
 *    read back before the command runs, so a home that does not keep it means
 *    no reload, never a loop. The versions this module tried are also kept in
 *    memory, so a record lost later never lets it run twice for one version;
 *  - the command is `/reload-plugins lem`, never `--force`: Lem's plugin
 *    declares no MCP or LSP server, so a prompt-cache warning comes only from
 *    another plugin's change, and forcing it would apply that change and read
 *    the whole conversation again uncached;
 *  - the module the reload loads checks in at its first instance: `checked_in`
 *    when it is the target or newer, else `did_not_take`, with the line;
 *  - each module writes its own folder into the record as `root` when it
 *    tries, when it checks in, and at its load in every other case, also
 *    after a `/reload-plugins` the person typed: the session's `lem` reads
 *    there the plugin the session runs now (`src/lem/hooks/reloads.py`,
 *    `plugin_now`), since `LEM_PLUGIN_ROOT` in its shell stays the folder of
 *    its start. The write at its load, which no try of this run asked for,
 *    goes only into a home that holds Lem's marker, over a record or as a new
 *    one of the status `loaded` (no try);
 *  - a module still there `CHECK_IN_MS` after its run was not replaced: it
 *    writes `did_not_take` with the line, at once when the command's output
 *    asked for `--force`.
 *
 * The line is one notice the person sees and the model does not read, written
 * into the record too: Lem's app gives the same text from the record when a
 * reload loads a copy of the plugin with no module to check in
 * (`src/lem/hooks/reloads.py`). A reload that took says nothing: Claude Code's
 * own row for the command is the sign.
 *
 * Erasable TypeScript only, so Node runs this file as it is (`node --test`).
 * Every call of the engine is in `reload.ts`; nothing here throws to it.
 */

/** The command run, without its slash. */
export const COMMAND = 'reload-plugins'
/** Its argument: `/reload-plugins` reads only `--force`, so the echo reads `/reload-plugins lem` and says whose run it is. */
export const ARGS = 'lem'
/** How often the module looks whether the session is quiet. A guess: a reload a few seconds after the turn ends is soon enough. */
export const TICK_MS = 5_000
/** How long the module a reload loads has to check in before the old one says the reload did not take (Plannotator's own wait). */
export const CHECK_IN_MS = 30_000
/** The longest a run may wait for the session to go idle and still be the reason a module loaded. */
export const QUEUE_MAX_MS = 30 * 60_000
/** Ticks a prompt that entered as a new turn waits for its `turn.start` before it is let go (a slash command starts none). */
export const PROMPT_GAP_TICKS = 6
/** After a record that the home did not keep, how long before the next try. */
export const RETRY_MS = 60_000
/** Versions a session's record remembers as tried, newest last. */
export const TRIED_KEEP = 10
/** The form of a record. */
export const FORM = 1

/** `loaded`: no try; a module wrote its folder at its load into a session with no record. */
export type Status = 'pending' | 'checked_in' | 'did_not_take' | 'withdrawn' | 'loaded'

/** A session's try of a reload, as `reloads/SESSION.json` holds it. */
export interface Try {
  v: number
  session: string
  /** The version the session ran when it tried. */
  from: string
  /** The version the reload was to load. */
  target: string
  /** When the try was written, ms since the epoch. */
  at: number
  status: Status
  /** The one line of a reload that did not take, for the module and for Lem's app. */
  line: string
  /** Every version this session tried, newest last. */
  tried: string[]
  /** The version the module that checked in loaded. */
  loaded?: string
  /** The plugin folder of the module that wrote the record last: the one that tried, the one that checked in, or the one that loaded last. */
  root?: string
}

/** What the module loaded: its version and when it loaded. */
export interface Loaded {
  /** The manifest's version when the module loaded; null when it did not read. */
  version: string | null
  /** When the module loaded, ms since the epoch. */
  at: number
  /** The plugin folder it loaded from, by the path Claude Code gave; the record's `root`. */
  root?: string
}

/** What the rule needs from Claude Code and the machine. */
export interface Host {
  now(): Promise<number>
  /** The session's id, which names its record. */
  session(): Promise<string>
  /** The version a reload would load now; null when it does not read. */
  target(): Promise<string | null>
  /** The prompt box's text now. */
  promptText(): Promise<string>
  /** Runs `/reload-plugins lem`; the command's output. Rejects when the engine refused the run. */
  run(): Promise<string>
  /** The text of the session's record; null when there is none. */
  readTry(session: string): Promise<string | null>
  /** Writes the session's record. */
  writeTry(session: string, text: string): Promise<void>
  /** Whether Lem's home holds its marker (`lem-state.json`): a home with a record and no marker reads as one of Lem 0.3 (`kernel/folders.form`). */
  homeMarked(): Promise<boolean>
  /** A notice the person sees and the model does not read. */
  notice(text: string): Promise<void>
  /** Calls `fn` once after `ms`. */
  after(ms: number, fn: () => void): void
  debug(text: string): void
}

/** The version in a manifest's text; null when it does not read. */
export function versionOf (manifest: string | null): string | null {
  if (manifest === null) return null
  try {
    const found: unknown = JSON.parse(manifest)
    if (found === null || typeof found !== 'object') return null
    const version: unknown = (found as { version?: unknown }).version
    return typeof version === 'string' && version.trim() !== '' ? version.trim() : null
  } catch {
    return null
  }
}

/** A version's numbers (`0.4.34` is 0, 4, 34); null for any other text. */
export function numbers (version: string | null): number[] | null {
  if (version === null || !/^\d+(\.\d+)*$/.test(version)) return null
  return version.split('.').map(Number)
}

/** Whether `candidate` is a newer version than `than`; false when either is no version of numbers. */
export function newer (candidate: string | null, than: string | null): boolean {
  const theirs = numbers(candidate)
  const mine = numbers(than)
  if (theirs === null || mine === null) return false
  for (let at = 0; at < Math.max(theirs.length, mine.length); at += 1) {
    const one = theirs[at] ?? 0
    const other = mine[at] ?? 0
    if (one !== other) return one > other
  }
  return false
}

/** One install of Lem's plugin in Claude Code's list (`plugins/installed_plugins.json`). */
export interface Install {
  scope: string | null
  project: string | null
  folder: string | null
  version: string | null
}

/** The key of Lem's plugin in Claude Code's list. */
export const PLUGIN = 'lem@lem'
const USER_SCOPES = ['user', 'managed']
const PROJECT_SCOPES = ['project', 'local']

/** A folder's path with no slash at its end. */
export function plain (path: string): string {
  const trimmed = path.replace(/\/+$/, '')
  return trimmed === '' ? '/' : trimmed
}

/** Lem's installs in the list's text; none when it does not read. */
export function installsOf (listed: string | null): Install[] {
  if (listed === null) return []
  let found: unknown
  try {
    found = JSON.parse(listed)
  } catch {
    return []
  }
  const plugins: unknown = found !== null && typeof found === 'object' ? (found as { plugins?: unknown }).plugins : null
  const entries: unknown = plugins !== null && typeof plugins === 'object' ? (plugins as Record<string, unknown>)[PLUGIN] : null
  if (!Array.isArray(entries)) return []
  const text = (value: unknown): string | null => (typeof value === 'string' && value !== '' ? value : null)
  return entries.filter((entry): entry is Record<string, unknown> => entry !== null && typeof entry === 'object').map((entry) => ({
    scope: text(entry.scope),
    project: text(entry.projectPath),
    folder: text(entry.installPath),
    version: text(entry.version)
  }))
}

/** The install whose folder is `root`, the one this session loaded; null for a `--plugin-dir` session. */
export function installAt (installs: Install[], root: string): Install | null {
  return installs.find((each) => each.folder !== null && plain(each.folder) === plain(root)) ?? null
}

/**
 * The install Claude Code loads in the project `projects` names, by the rule of
 * `src/lem/adapters/claude_plugin.py` (`selected_for`): a user's install counts
 * everywhere, a project's only in its project; a project's comes first, then
 * the newest. `projects` are the session's project root and the project of the
 * install it loaded, since a worktree's session loads its main checkout's.
 */
export function selectedFor (installs: Install[], projects: string[]): Install | null {
  const here = projects.map(plain)
  const counts = installs.filter((each) => {
    if (each.scope !== null && USER_SCOPES.includes(each.scope)) return true
    return each.scope !== null && PROJECT_SCOPES.includes(each.scope) && each.project !== null && here.includes(plain(each.project))
  })
  let best: Install | null = null
  for (const each of counts) {
    if (best === null || ranksAbove(each, best)) best = each
  }
  return best
}

function ranksAbove (one: Install, other: Install): boolean {
  const oneProject = one.scope !== null && PROJECT_SCOPES.includes(one.scope)
  const otherProject = other.scope !== null && PROJECT_SCOPES.includes(other.scope)
  if (oneProject !== otherProject) return oneProject
  return newer(one.version, other.version)
}

/** The one line of a reload of `target` that did not take, with the command that loads it. */
export function lineOf (target: string, force: boolean): string {
  const command = force ? `/${COMMAND} --force` : `/${COMMAND}`
  return `Lem ${target} is installed, and the reload of this session did not take: run ${command} to load it.`
}

/** Whether the command's output says that Claude Code asked for `--force` and reloaded nothing. */
export function askedForForce (output: string): boolean {
  return /--force/.test(output)
}

/** The record in a record's text; null for anything else. */
export function readTry (text: string | null): Try | null {
  if (text === null) return null
  let found: unknown
  try {
    found = JSON.parse(text)
  } catch {
    return null
  }
  if (found === null || typeof found !== 'object') return null
  const record = found as Partial<Try>
  const fine = typeof record.session === 'string' && typeof record.target === 'string' && typeof record.at === 'number' &&
    typeof record.status === 'string' && typeof record.line === 'string'
  if (!fine) return null
  const tried = Array.isArray(record.tried) ? record.tried.filter((each): each is string => typeof each === 'string') : []
  return { ...record, tried } as Try
}

/** The versions a record says the session tried; a pending or closed try counts its own target, a withdrawn or a loaded record none. */
export function triedOf (record: Try | null): string[] {
  if (record === null) return []
  if (record.status === 'withdrawn' || record.status === 'loaded' || record.tried.includes(record.target)) return record.tried
  return [...record.tried, record.target]
}

/** The tick's rule and the check-in, over a `Host`. */
export class Reloader {
  readonly #host: Host
  readonly #loaded: Loaded
  /** The versions this module ran the command for. */
  readonly #ran = new Set<string>()
  #running = false
  #disposed = false
  #turn = false
  /** The main-loop turns that started, so a prompt can tell whether its turn started while it was submitted. */
  #starts = 0
  #ticks = 0
  #submitting = 0
  #awaiting = 0
  #awaitingTick = 0
  #retryAt = 0
  #held: string | null = null

  constructor (host: Host, loaded: Loaded) {
    this.#host = host
    this.#loaded = loaded
  }

  /** A main-loop turn started: the prompts that entered have their turn. */
  turnStarted (): void {
    this.#turn = true
    this.#starts += 1
    this.#awaiting = 0
  }

  /** A main-loop turn ended. */
  turnEnded (): void {
    this.#turn = false
  }

  /** A prompt reached `prompt.submit`: busy until the hooks beneath have finished with it. Gives the turns started so far, for `promptLeft`. */
  promptSubmitting (): number {
    this.#submitting += 1
    return this.#starts
  }

  /**
   * `prompt.submit` finished with a prompt: `new-turn` when it entered as a
   * turn of its own, which it waits for unless a turn started since
   * `startsBefore` (the engine can start it before the hook resolves).
   */
  promptLeft (how: 'dropped' | 'into-turn' | 'new-turn', startsBefore: number): void {
    if (this.#submitting > 0) this.#submitting -= 1
    if (how !== 'new-turn' || this.#starts !== startsBefore) return
    this.#awaiting += 1
    this.#awaitingTick = this.#ticks
  }

  dispose (): void {
    this.#disposed = true
  }

  /** Why not now, from what the module heard; null when the session is quiet but for its prompt box. */
  busy (): string | null {
    if (this.#disposed) return 'the module was disposed'
    if (this.#turn) return 'a turn runs'
    if (this.#submitting > 0) return 'a prompt is being submitted'
    if (this.#awaiting > 0) return 'a prompt waits for its turn to start'
    return null
  }

  /** One look, from the clock. Never throws; one run at a time. */
  async tick (): Promise<void> {
    this.#ticks += 1
    if (this.#awaiting > 0 && this.#ticks - this.#awaitingTick > PROMPT_GAP_TICKS) this.#awaiting = 0
    if (this.#running || this.#disposed || this.#loaded.version === null) return
    this.#running = true
    try {
      await this.#consider()
    } catch (error) {
      this.#host.debug(`the look failed: ${error instanceof Error ? error.message : String(error)}`)
    } finally {
      this.#running = false
    }
  }

  #hold (reason: string): void {
    if (reason === this.#held) return
    this.#held = reason
    this.#host.debug(`not now: ${reason}`)
  }

  async #consider (): Promise<void> {
    const early = this.busy()
    if (early !== null) return this.#hold(early)
    const target = await this.#host.target()
    const from = this.#loaded.version
    if (target === null || from === null || !newer(target, from)) return
    if (this.#ran.has(target)) return this.#hold(`this module already ran for ${target}`)
    const start = await this.#host.now()
    if (start < this.#retryAt) return
    const session = await this.#host.session()
    const previous = readTry(await this.#host.readTry(session))
    const tried = triedOf(previous)
    if (tried.includes(target)) {
      this.#ran.add(target)
      return this.#hold(`this session tried ${target} already`)
    }
    if ((await this.#host.promptText()).trim() !== '') return this.#hold('text is in the prompt box')
    const beforeWrite = this.busy()
    if (beforeWrite !== null) return this.#hold(beforeWrite)
    const at = await this.#host.now()
    const record: Try = {
      v: FORM,
      session,
      from,
      target,
      at,
      status: 'pending',
      line: lineOf(target, false),
      tried: [...tried, target].slice(-TRIED_KEEP),
      ...this.#rootPart()
    }
    await this.#host.writeTry(session, JSON.stringify(record))
    const kept = readTry(await this.#host.readTry(session))
    if (kept === null || kept.at !== at || kept.target !== target || kept.status !== 'pending') {
      this.#retryAt = at + RETRY_MS
      return this.#host.debug('the home did not keep the record; nothing runs')
    }
    // The last look: the box, then every gate the module heard, with no await between it and the run.
    const box = await this.#host.promptText()
    const late = box.trim() !== '' ? 'text is in the prompt box' : this.busy()
    if (late !== null) {
      // This run never happened: the record says so, and the target stays untried.
      await this.#host.writeTry(session, JSON.stringify({ ...record, status: 'withdrawn', tried }))
      return this.#hold(late)
    }
    this.#held = null
    this.#ran.add(target)
    this.#host.debug(`running /${COMMAND} ${ARGS}: loaded ${from}, target ${target}`)
    let output: string
    try {
      // Queued by the engine and run once the session is idle. When the reload
      // replaces this module, nothing below runs: the new module checks in.
      output = await this.#host.run()
    } catch (error) {
      this.#host.debug(`the engine refused the run: ${error instanceof Error ? error.message : String(error)}`)
      return this.#close(record, record.line)
    }
    if (askedForForce(output)) return this.#close(record, lineOf(target, true))
    this.#host.debug('the command ran; waiting for the new module to check in')
    this.#host.after(CHECK_IN_MS, () => {
      this.#close(record, record.line).catch(() => undefined)
    })
  }

  /** The record's `root`: this module's folder, when it knows it. */
  #rootPart (): { root?: string } {
    return this.#loaded.root !== undefined ? { root: this.#loaded.root } : {}
  }

  /**
   * No try of this run loaded this module, as after a `/reload-plugins` the
   * person typed (the line's own `--force`, or one before any try): its folder
   * goes into the record all the same, with the rest kept, or into a record of
   * the status `loaded` when the session has none. Only into a home that holds
   * Lem's marker, whether a record is there or not, since no try of this run
   * asked for the write; a new record also needs the version this module
   * loaded, which it names as `from` and `target`.
   */
  async #rootNoted (session: string, record: Try | null): Promise<void> {
    const { root, version, at } = this.#loaded
    if (root === undefined || record?.root === root) return
    const noted: Try | null = record ?? (version === null ? null : { v: FORM, session, from: version, target: version, at, status: 'loaded', line: '', tried: [] })
    if (noted === null || !(await this.#host.homeMarked())) return
    await this.#host.writeTry(session, JSON.stringify({ ...noted, root }))
  }

  /** The reload of `record` did not take: the record says so, then the person, once. Only over this run's own pending record. */
  async #close (record: Try, line: string): Promise<void> {
    if (this.#disposed) return
    const current = readTry(await this.#host.readTry(record.session))
    if (current === null || current.at !== record.at || current.status !== 'pending') return
    await this.#host.writeTry(record.session, JSON.stringify({ ...current, status: 'did_not_take', line }))
    this.#host.debug(`the reload of ${record.target} did not take`)
    await this.#host.notice(line)
  }

  /**
   * The module's first instance in this session: when the session's try is
   * pending and this module loaded after it was written, this module is the
   * reload's result. `checked_in` when it loaded the target or a newer
   * version, else `did_not_take` with the line. The record written, or null;
   * in every other case only this module's folder goes into the record
   * (`#rootNoted`).
   */
  async checkIn (): Promise<Try | null> {
    const session = await this.#host.session()
    const record = readTry(await this.#host.readTry(session))
    const loadedAt = this.#loaded.at
    if (record === null || record.status !== 'pending' || loadedAt < record.at || loadedAt - record.at > QUEUE_MAX_MS) {
      await this.#rootNoted(session, record)
      return null
    }
    const version = this.#loaded.version
    const took = version !== null && !newer(record.target, version)
    const checked: Try = { ...record, status: took ? 'checked_in' : 'did_not_take', ...(version !== null ? { loaded: version } : {}), ...this.#rootPart() }
    await this.#host.writeTry(session, JSON.stringify(checked))
    this.#host.debug(`${took ? 'checked in' : 'the reload did not take'}: loaded ${version ?? 'no version'}, target ${record.target}`)
    if (!took) await this.#host.notice(record.line)
    return checked
  }
}
