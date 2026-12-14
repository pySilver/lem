// The rule of Lem's hooks module (`hooks/mod/reloader.ts`) on a host made from memory: a live
// Claude Code session reloads Lem's plugin once for each newer release, at its first quiet
// moment, and a reload that does not take says one line and tries no more for that release (the
// plan live-sessions-take-a-new-release-without-a-stop, criteria 1 and 3); a module that a reload
// the person typed loaded writes its folder into the session's record, only in a home that holds
// Lem's marker, and uses up no try (the plan hooks-hold-after-the-keg-of-the-old-release-is-gone,
// criteria 5 and 6). `reload.ts` wires the
// same rule to the engine; only a live session shows the engine's side (task 4's report).
//
//     node --test tests/unit/hooks/reloader.test.ts
//
// tests/unit/hooks/test_reload_module.py runs this file from the unit level.
import { test } from 'node:test'
import assert from 'node:assert/strict'

import { ARGS, CHECK_IN_MS, COMMAND, Reloader, readTry } from '../../../hooks/mod/reloader.ts'
import type { Host, Try } from '../../../hooks/mod/reloader.ts'

const SESSION = 'a1b2c3'
const LOADED = '0.4.33'
const NEWER = '0.4.34'

/** One session's machine: the clock, the version a reload would load, the prompt box, the
 * records of Lem's home, the runs of the command, the notices and the waits of the module. */
class World {
  clock = 1_000_000
  target: string | null = NEWER
  box = ''
  output = 'Reloaded: 1 plugin'
  refused = false
  /** Whether Lem's home holds its marker, `lem-state.json`. */
  marked = true
  runs = 0
  readonly records = new Map<string, string>()
  readonly notices: string[] = []
  waits: Array<() => void> = []

  host (): Host {
    return {
      now: async () => this.clock,
      session: async () => SESSION,
      target: async () => this.target,
      promptText: async () => this.box,
      run: async () => {
        this.runs += 1
        if (this.refused) throw new Error('the engine refused the run')
        return this.output
      },
      readTry: async (session) => this.records.get(session) ?? null,
      writeTry: async (session, text) => {
        this.records.set(session, text)
      },
      homeMarked: async () => this.marked,
      notice: async (text) => {
        this.notices.push(text)
      },
      after: (ms, fn) => {
        assert.equal(ms, CHECK_IN_MS)
        this.waits.push(fn)
      },
      debug: () => undefined
    }
  }

  /** A module of `version` that loaded now in this session, from the folder `/plugins/VERSION`. */
  module (version: string): Reloader {
    return new Reloader(this.host(), { version, at: this.clock, root: `/plugins/${version}` })
  }

  record (): Try {
    const found = readTry(this.records.get(SESSION) ?? null)
    assert.notEqual(found, null)
    return found as Try
  }

  /** The module's waits run out, and what they started ends. */
  async waited (): Promise<void> {
    const due = this.waits
    this.waits = []
    for (const fn of due) fn()
    await new Promise((resolve) => setImmediate(resolve))
  }
}

test('criterion 1: a newer release is reloaded once, at the first quiet moment, never with --force', async () => {
  const world = new World()
  const session = world.module(LOADED)
  session.turnStarted()
  await session.tick()
  assert.equal(world.runs, 0, 'a turn runs')
  session.turnEnded()
  world.box = 'half a message'
  await session.tick()
  assert.equal(world.runs, 0, 'text is in the prompt box')
  world.box = ''
  world.clock += 5_000
  await session.tick()
  assert.equal(world.runs, 1, 'the turn ended and the box is empty')
  assert.equal(COMMAND, 'reload-plugins')
  assert.equal(ARGS.split(/\s+/).includes('--force'), false)
  // The module the reload loaded checks in, and names its folder for the session's `lem`
  // (review 1, must-fix 1: `LEM_PLUGIN_ROOT` in the session's shell names the start's folder).
  await world.module(NEWER).checkIn()
  assert.equal(world.record().status, 'checked_in')
  assert.equal(world.record().root, `/plugins/${NEWER}`)
  for (let look = 0; look < 3; look += 1) {
    world.clock += 5_000
    await session.tick()
  }
  // A second module of the same session, as one a reload loaded with the old version again.
  const again = world.module(LOADED)
  await again.tick()
  assert.equal(world.runs, 1, `${NEWER} is never tried again in this session`)
  assert.deepEqual(world.record().tried, [NEWER])
  world.target = '0.4.35'
  world.clock += 5_000
  await session.tick()
  assert.equal(world.runs, 2, '0.4.35 gets its own one try')
  assert.deepEqual(world.record().tried, [NEWER, '0.4.35'])
})

test('criterion 3: a reload that does not take says one line with its command, and tries no more for that release', async () => {
  const ways = [
    { name: 'no module checks in', set: (_: World) => undefined, force: false },
    { name: 'the engine refuses the run', set: (world: World) => { world.refused = true }, force: false },
    { name: 'the output asks for --force', set: (world: World) => { world.output = 'Run /reload-plugins --force to apply' }, force: true }
  ]
  for (const way of ways) {
    const world = new World()
    way.set(world)
    const session = world.module(LOADED)
    await session.tick()
    assert.equal(world.runs, 1, way.name)
    world.clock += CHECK_IN_MS
    await world.waited()
    assert.equal(world.notices.length, 1, way.name)
    const [line] = world.notices
    assert.ok(line.includes(NEWER), `${way.name}: ${line}`)
    assert.ok(line.includes(way.force ? `/${COMMAND} --force` : `/${COMMAND}`), `${way.name}: ${line}`)
    assert.equal(world.record().status, 'did_not_take', way.name)
    world.refused = false
    for (let look = 0; look < 3; look += 1) {
      world.clock += 5_000
      await session.tick()
      await world.module(LOADED).tick()
    }
    await world.waited()
    assert.equal(world.runs, 1, `${way.name}: no more tries for ${NEWER}`)
    assert.equal(world.notices.length, 1, `${way.name}: the line is said once`)
  }
  // The reload loaded a module, but of another version than the target: it says the line.
  const world = new World()
  await world.module(LOADED).tick()
  world.clock += 2_000
  const reloaded = world.module(LOADED)
  await reloaded.checkIn()
  assert.equal(world.record().status, 'did_not_take')
  assert.equal(world.notices.length, 1)
  assert.ok(world.notices[0].includes(NEWER))
  await reloaded.tick()
  assert.equal(world.runs, 1)
})

test('a reload the person types: the module it loads writes its folder into the record', async () => {
  // After the line of a reload that did not take, the person types `/reload-plugins --force`,
  // and the module of 0.4.34 loads over a record that says `did_not_take`: the session's `lem`
  // reads the plugin it runs now in `root`.
  const world = new World()
  world.output = 'Run /reload-plugins --force to apply'
  await world.module(LOADED).tick()
  assert.equal(world.record().status, 'did_not_take')
  world.clock += 60_000
  await world.module(NEWER).checkIn()
  assert.equal(world.record().root, `/plugins/${NEWER}`)
  assert.equal(world.record().status, 'did_not_take')
  assert.equal(world.notices.length, 1, 'the line is said once')
  // A `/reload-plugins` typed before any try: the session has no record yet.
  const typed = new World()
  await typed.module(NEWER).checkIn()
  assert.equal(typed.record().root, `/plugins/${NEWER}`)
  assert.equal(typed.record().status, 'loaded')
  assert.deepEqual(typed.notices, [])
  // That record holds no try: a newer release still gets its one run.
  typed.target = '0.4.35'
  await typed.module(NEWER).tick()
  assert.equal(typed.runs, 1)
  // A home with no marker of Lem gets no record that no try asked for, and keeps the one it has.
  const bare = new World()
  bare.marked = false
  await bare.module(NEWER).checkIn()
  assert.equal(bare.records.size, 0)
  const kept = new World()
  kept.output = 'Run /reload-plugins --force to apply'
  await kept.module(LOADED).tick()
  const before = kept.records.get(SESSION)
  kept.marked = false
  kept.clock += 60_000
  await kept.module(NEWER).checkIn()
  assert.equal(kept.records.get(SESSION), before)
})
