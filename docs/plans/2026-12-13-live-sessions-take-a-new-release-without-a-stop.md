# Live sessions take a new release without a stop

careful: yes, because it reaches two topics in the owner's words: "Lem as a plugin does not load in a developer's Claude Code, or brings a hook or a command he did not install" (task 4 adds a plugin module that runs a reload in every Claude Code session with Lem), and "A change bends a ruling of the owner" (tasks 1 and 6 change the ruling of 2026-11-23 on the version stop, on his word of 2026-12-13); task 1 also reaches "A builder or a lead works outside its brief", since the reach guard now runs whole with an older plugin.

## Acceptance criteria

Size: full, because it adds a plugin module to Lem's plugin, takes the version stop out of the app and its hooks, and changes the stage texts, the docs and a ruling.

1. A Claude Code session with Lem's plugin runs the plugin reload once for each newer Lem release, at its first quiet moment, never with `--force`:
   1. Session A has Lem 0.4.32 loaded, and Lem 0.4.33 is installed.
   2. A turn of session A runs, or its prompt box holds text: nothing happens yet.
   3. The turn ends and the prompt box is empty: session A runs `/reload-plugins` once.
   4. Session A never runs it again for 0.4.33; Lem 0.4.34 later gets its own one try.
2. A subagent, background agent or background command that session A started before the reload keeps running, and a builder started before the reload still delivers its report to session A once the reload is done.
3. When the reload of 0.4.33 fails, the session shows one line, 'Lem 0.4.33 is installed, and the reload of this session did not take', with the command that loads it, makes no more tries for 0.4.33, and goes on with the task:
   1. Session A runs the reload for 0.4.33.
   2. The reload does not take: another plugin asks for `--force`, or Lem 0.4.33 does not answer from the session after it.
   3. Session A shows that one line, with the command that loads 0.4.33.
   4. Session A tries no more for 0.4.33, and its task goes on with its old texts and the new app.
4. A `lem` command of a live session whose plugin is older than the app answers, and refuses no more with the code `version`: task A's lead on plugin 0.4.32 runs `lem task note A ...` on app 0.4.33, the note is written, and the task stays in its phase in the same session.
5. While the plugin is older than the app, Lem's hooks still all work: a builder that edits the main checkout is still stopped, a correction I type is still queued, and a session that compacts its context still gets its task's record back.
6. A session keeps working after an upgrade deletes the folder of the old version it was started from, and its commands and checks still answer: session A opened on Lem 0.4.33 with no install of Lem's plugin, Homebrew removes the 0.4.33 folder at the upgrade to 0.4.34, and session A's hooks and `lem` commands still answer. A session that 0.4.32 or an older release opened is out of its reach.
7. When a session's loaded instructions call a `lem` command or an option that the new release removed, as `lem session next SLUG --update`, the command refuses and names the command or step that replaces it, the session runs that instead, and the task goes on in the same session.
8. A task record that the new release cannot read is repaired by the live session of its task, with no hand-over: session A runs `lem task repair A` as `stages/record.md` says, and goes on in its phase.
9. If Lem's app is older than its plugin, only the commands the old app lacks are refused, each with one line, 'Lem's app 0.4.32 is behind Lem's plugin 0.4.33', followed by the exact command to update the app; everything else keeps working; and when the task's session cannot go on without such a command, it waits for the owner as for any step of his, with the session's waiting mark and the task's row in Waits for you, whose line names the update command:
   1. Session A runs on plugin 0.4.33, and the app is still 0.4.32.
   2. Its next step runs `lem NEW VERB`, which only 0.4.33 has.
   3. The command refuses with "Lem's app 0.4.32 is behind Lem's plugin 0.4.33" and `brew upgrade pySilver/tap/lem`.
   4. Session A shows its waiting mark, and task A's row in Waits for you names `brew upgrade pySilver/tap/lem`.
   5. The owner runs it, and task A goes on in session A with no hand-over.
10. A fresh agent at the task's next change of phase takes the new release's texts: session A, on the texts of 0.4.32, runs `lem session next A` at `ready`, and the landing's session opens with the texts of 0.4.33 in its system prompt.
11. The update hand-over (`lem session next SLUG --update` and the steps of the version refusal) is removed from Lem's texts, docs and commands, and a record that 0.4.32 wrote with it still reads on 0.4.33: a `session-acts.jsonl` line with `"why": "update"` reads, and its session counts as one a hand-over opened.
12. The bullet of `docs/rulings/rulings.md` that says "When the two versions differ, Lem stops with one line that names the one that is behind" keeps its sentence on Homebrew and the plugin's own update, and its sentence on the two versions takes the owner's word of 2026-12-13 ("a new release should not block the work of ongoing tasks"): a live session whose plugin is older than the app goes on, and takes the new release at a reload or at its next phase; an app older than the plugin refuses only the commands it lacks, with one line that names the app and its update command; on a Mac that runs `main`, the two versions never stop a command.
13. Task B's Codex session on 0.4.32 keeps working after 0.4.33 is installed, reloads if Codex offers a way to, and its next phase opens on 0.4.33.

## How it works

The reload of criteria 1 to 3:

```mermaid
flowchart TD
  A["A newer Lem plugin is installed"] --> B{"Is the session quiet: no turn, an empty prompt box?"}
  B -->|"no"| W["The session waits"]
  W --> B
  B -->|"yes"| C{"Did the session try this release already?"}
  C -->|"yes"| N["Nothing more happens"]
  C -->|"no"| D["The session runs the plugin reload once"]
  D --> E{"Did the reload take?"}
  E -->|"yes"| F["The session runs the new texts and goes on"]
  E -->|"no"| G["One line says the reload did not take"]
  G --> H["The task goes on with its old texts and the new app"]
```

### Today and after

Today:

1. Task A's lead runs three builders on Lem 0.4.32.
2. Lem 0.4.33 is installed.
3. The lead's next `lem task note A ...` refuses with the code `version` (`src/lem/__main__.py`, `refusal`).
4. The lead waits for its builders, writes `handoff.md` and runs `lem session next A --update`.
5. A fresh session opens and reads the task's files again.

After:

1. Task A's lead runs three builders on Lem 0.4.32.
2. Lem 0.4.33 is installed (the app by Homebrew, the plugin by its own update).
3. The lead's `lem task note A ...` answers on app 0.4.33, and every hook of the session runs.
4. The lead's turn ends with an empty prompt box: Lem's plugin module runs `/reload-plugins` once; the builders run on.
5. The new module checks in. When it does not, one line says that the reload did not take, and the task goes on with its old texts.
6. At `ready`, `lem session next A` opens the landing's session with the texts of 0.4.33.

## Tasks

1. **The app and its hooks run on with an older plugin, and an older app refuses only what it lacks** (criteria 4, 5, 9). Tests first: each rule is a call of a function with two manifests, and a red case tells the builder what to make.
   - `src/lem/__main__.py`: `refusal` refuses no command for the versions. Keep `on_main` only if something else still needs it.
   - `src/lem/hooks/main.py`: every selector runs whatever the versions (as `switch.build_of` makes them run on `main` today). `RUN_BEHIND` and the silence go. `src/lem/hooks/reach.py`: `faulted` stops being the answer for two versions. `src/lem/hooks/session.py`: `started` records the session line for every version pair. The `systemMessage` of the version line shows only when the app is behind the plugin.
   - An older app: a Click usage error (`src/lem/cli/lazy.py`, `clicked`) in a session whose plugin (`LEM_PLUGIN_ROOT`) is newer than the app gets one more line on standard error: `Lem's app 0.4.32 is behind Lem's plugin 0.4.33`, then `brew upgrade pySilver/tap/lem`. The exit stays 2. In a task's session (`where.slug_of`, or the owner's own session of a here shape), the app also holds the task for the owner's step, by the same means that `src/lem/app/landing/review_archive.py` uses (`waits for the owner's step: ...` with the update command), so that the board shows the row in Waits for you. The line tells the session to mark itself as waiting and, after the owner's step, to lift the hold as `skills/lem/stages/land.md` says for that hold ("A hold for the owner"). One place writes this line; task 2 calls it, and never writes a second copy.
   - `src/lem/hooks/versions.py` keeps `behind`, `ordered` and `damaged` for the line of the older app and for `lem doctor`; a function that says which half is behind is shared by the CLI and the hooks.
   - Proof: unit cases of `refusal`, `hooks.main.run` and the usage-error line, with a plugin folder whose manifest is older, and one whose manifest is newer. The tester rewrites `tests/unit/cli/test_version_refusal.py`, `tests/hooks/test_host_versions.py` and `tests/unit/cli/test_version_guard_on_main.py` where they pin the stop.
2. **The update hand-over leaves the commands, and a removed command or option names its replacement** (criteria 7, 8, 11). Tests after: the shape of the removed-words table decides where its cases go.
   - Remove `src/lem/cli/version_guard.py`, the option `--update` of `lem session next` (`src/lem/cli/session/next.py`), `UPDATE` and its paths in `src/lem/app/sessions/handing.py` (`unread_handed`, the `same=` of an update), and `hand_checks.loads_this_release`, whose only callers are those paths (`handing.py:77`, `:92`).
   - Keep every reader of `"update"` in records (two-release rule, AGENTS.md): `brief.HANDED` (`src/lem/app/sessions/brief.py:35`), `limit_hold.AUTOMATIC` (`limit_hold.py:39`), and the `why` of `acts.Open`. A `session-acts.jsonl` line of 0.4.32 with `"why": "update"` reads, and counts as a hand-over's open.
   - `src/lem/cli/older_words.py` becomes the one table of removed words for every app, release or `main`: each entry is a command or an option that a release or a merge removed, with the step that replaces it. Its first entry is `session next ... --update`. Its line says: no hand-over is needed after an update; this session keeps the task in its phase; do not run the command again and start no close; read each other file of Lem under the `root` that `lem version` prints now; go on with the task's next step (in the landing, `lem land next SLUG`). This line ends the "run it again" loop of the 0.4.32 header (`skills/lem/harness/claude-code/system-prompt.md`, step 3.4). The line of an older commit of `main` names no hand-over either: it says that the session goes on, and names `lem help NOUN` for a word the table does not hold. Exit stays 2; the line is on standard error after Click's error.
   - A record the new release cannot read: with no guard, the live session meets `record-unread`, whose fix already names `lem task repair` (`src/lem/store/unread.py:30`). Check that the fix needs no stage file (the 0.4.32 keg may be gone), and that `opening_unread.py` keeps only the paths other whys need (`dead`, `record`).
   - `src/lem/app/sessions/guarded.py` goes when nothing else calls it.
   - Proof: a unit case for the removed option's line; a unit case that reads a 0.4.32 `session-acts.jsonl` line with `"why": "update"`.
3. **A session's plugin folder survives the upgrade, and a fresh phase opens on the new texts, for Claude Code and Codex** (criteria 6, 10, 13). Tests after: whether Claude Code keeps a symlinked `--plugin-dir` as given or resolves it is a fact to probe first, and it decides the shape.
   - `lem session open` (the launch line of `src/lem/adapters/harness_claude.py` and `claude_launch`, `kernel/paths.py:18` resolves the keg path today) names the plugin folder by a path that a Homebrew upgrade moves: the `opt` link (`/opt/homebrew/opt/lem/...`, then `/usr/local/opt/lem/...`) when it resolves to the same folder as the app's root now, else the root as today. The same path goes into the system prompt's header (`claude-code/system-prompt.md`), `LEM_PLUGIN_ROOT`, and `lem session plugin-dir` for the plan talk's pair. On a Mac that runs `main`, the link `current` stays.
   - First probe, in a throwaway Claude Code session, whether Claude Code 2.1.346 keeps `--plugin-dir` as given or resolves it, and whether a hook's `CLAUDE_PLUGIN_ROOT` is the link. When it resolves it, say so in the report, keep the closest path that works, and log the decision.
   - Criterion 10: `lem session next` at a change of phase opens with the app's texts already (the system prompt is built from the app's root). Check it with a session whose plugin is older, now that `loads_this_release` is gone (task 2).
   - Codex: `CodexHarness.launch` (`src/lem/adapters/harness_codex.py:43-50`) refuses `codex-plugin-mismatch` no more when the Codex plugin is older than the app; the fresh session reads the app's texts. What Codex offers for a reload: codex-cli 0.177.3 has no plugin module and no reload command (`codex --help`, `codex plugin --help`: add, list, marketplace, remove). Check the TUI's slash commands for a reload; when there is none, a Codex session takes the new texts at its next phase, and `skills/lem/harness/codex.md` says so (task 5).
   - Proof: a unit case of the launch line's plugin folder with a fake `opt` link, and a unit case of the Codex launch with an older plugin.
4. **Lem's plugin module reloads a Claude Code session once for each newer release** (criteria 1, 2, 3). Tests after: the host's API decides where the pure logic and its cases go.
   - `hooks/hooks.json` gets `"modules": ["./mod/reload.ts"]` (the name is the builder's); `hooks/codex.json` gets none. The module follows Plannotator's `hooks/mod/auto-reload.ts` and its wiring in `register.ts` (in `~/.claude/plugins/cache/plannotator/plannotator/0.29.29`), cut to what Lem needs: `register(on)`; a `$.clock.every` tick, never a hook a turn waits on; busy while a main-loop turn runs (`turn.start` and `turn.complete` with no `agentId`) or a prompt is on its way in (`prompt.submit`); the prompt box empty (`$.prompt.read()`); `$.command.run({ command: 'reload-plugins', args: 'lem' })`, never `--force`; tried versions per session in `$.store`, written and read back before the run, and also in memory; the new module checks in at its first instance (`checked_in`, or `did_not_take` when it loaded another version); an old module still there 30 s after its run writes `did_not_take`.
   - The target, the version a reload would load: for an install of `lem@lem`, the entry in `~/.claude/plugins/installed_plugins.json` whose scope covers the session's project (the same rule as `src/lem/adapters/claude_plugin.py`, `selected_for`); for a `--plugin-dir` session, the manifest under the module's own plugin folder as it reads now (task 3 makes that folder a link that the upgrade moves). A target equal to the loaded version, or one that does not read, starts nothing.
   - The new module sets `LEM_PLUGIN_ROOT` to its own folder (`$.env.set`) when it loads, so the session's `lem` commands see the plugin that the reload loaded. Check whether a reload fires SessionStart (whose hook writes the same variable to `CLAUDE_ENV_FILE`), and which value wins.
   - A reload that does not take: one notice the person sees and the model does not read (`$.session.append`, as Plannotator's `appendNotice`): `Lem 0.4.33 is installed, and the reload of this session did not take`, with the command that loads it (`/reload-plugins`, or `/reload-plugins --force` when Claude Code's own output asked for it). No line on a reload that took: Claude Code's own echo row is the sign (decision 9). No more tries for that version.
   - Any failure inside the module ends its work and leaves the session as it was: no throw reaches Claude Code, and a session where the module does not load still has every hook of `hooks.json`.
   - Language: TypeScript with erasable syntax only, which Node 26 runs as is, so its pure logic is tested with `node --test`. The gate covers it: ESLint (neostandard's TypeScript support) in `--level gates`, and `claude plugin validate` where the journeys check the plugin (`tests/journeys/test_plugin_load.py`). When Claude Code loads a `.js` module the same way, the builder may take `.js` and log it.
   - Proof: `node --test` cases of the logic (quiet, tried, target, check-in, did not take), run from the unit level; the plugin's load journey with the module in place.
5. **The skill texts say what holds now** (criteria 7, 8, 10, 11, 13). No test: a change of stage files is proven by a real task.
   - `skills/lem/prompts/session.md`: "An update." goes; a session whose `lem version` differs from its header goes on with its texts and reads each other file under the `root` that `lem version` prints; a removed command's line is a step of the work; a record that does not read is repaired here (`stages/record.md`).
   - `skills/lem/harness/claude-code/system-prompt.md`: the header's steps 2 and 3 (the hand-over with `--update`) go; when `lem version` differs, the session goes on, and reads Lem's other files under the new `root`.
   - `skills/lem/SKILL.md` (lines 74 and 120 name the hand-over), `skills/lem/harness/claude-code/task-session.md:65-66`, `skills/lem/templates/handoff.md:6`, `skills/lem/stages/record.md` where it names an update's hand-over, `skills/lem/stages/land.md` where it names one, and `skills/lem/harness/codex.md` (a Codex session takes the new texts at its next phase; what Codex offers for a reload, by task 3).
   - `rg -n -- "--update|version guard|fresh session of the same phase" skills/` finds no word of the hand-over left.
6. **The documents and the ruling say what holds now** (criterion 12; writer).
   - `docs/rulings/rulings.md:47-50`: the bullet keeps its Homebrew sentence; its version sentence takes the owner's word of 2026-12-13 in his own quote ("a new release should not block the work of ongoing tasks"): a live session whose plugin is older than the app goes on and takes the new release at a reload or at its next phase; an app older than the plugin refuses only the commands it lacks, with one line that names the app and its update command; on a Mac that runs `main`, the two versions never stop a command. His day goes at the end. Decision 18 is the wording's source.
   - `docs/update.md`, "A live task at an update" (lines 51-91): the reload at a quiet moment, the line when it does not take, the next phase on the new texts, and the older app's one line. `docs/main.md`, "A live task at a merge": no hand-over. `README.md` and `landing/` only where they name the stop.
   - `AGENTS.md`: the paragraph on a task session's texts (a session already open keeps its texts) stays true; add that the plugin's module is TypeScript, its gate and its test command, under "Checks".
   - Each changed page is looked at on the built site at 375, 390, 430, a tablet and a desktop width.

The rule tasks 1 and 2 share: one function says which half is behind (`hooks/versions.py`), and one place writes the older app's line (task 1); task 2's table never repeats it.

## Decisions of the plan

- The guard goes, and nothing replaces it for an older plugin: the owner's word ("a new release should not block the work of ongoing tasks") and decision 5 (the hooks run on the new app, as on `main`). It rests on `__main__.on_main`, which has run this way on this Mac since `0f438e729`.
- A removed command or option is a usage error (exit 2) with one more line, as `older_words.py` does on `main` today: AGENTS.md says a wrong syntax is Click's error with exit 2, and the 0.4.32 header reads any refusal's words.
- The older app's line holds the task for the owner's step by the existing hold (`waits for the owner's step:`), so the board's row and the Inbox come from what Lem has (decision 16).
- The plugin folder of a launch is the Homebrew `opt` link, which an upgrade moves (decision 21: a session that 0.4.32 opened is out of reach).
- The module is TypeScript that Node 26 runs as is; its logic is tested with `node --test`. It adds no npm package to a developer's machine: `package.json` is the maintainer's lint only.
- Codex has no module and no reload a plugin can start (codex-cli 0.177.3 help); its session takes the new texts at its next phase (direction 3).

## What this plan will not verify

- A real upgrade by Homebrew in a test: the unit cases fake the `opt` link and the manifests; the probe of task 3 runs once by hand.
- A real reload in a test: Claude Code's `/reload-plugins` runs only in an interactive session. The module's logic is tested on a fake host; the builder of task 4 runs one live reload by hand in a throwaway session (a `--plugin-dir` of a copy whose manifest it raises) and reports what it saw.
