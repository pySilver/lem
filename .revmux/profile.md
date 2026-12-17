# Lem: what a reviewer here reads first

## What the project is

Lem carries one unit of work from an ask to a pull request that says green or not green.
Its skills for Claude Code and Codex call the Python app in `src/lem/`. On a Mac that runs
`main`, each local merge into Lem's `main` updates the build. A release user gets the change
with an update (`AGENTS.md`, "A release").

## Read first

- `AGENTS.md`, "Rules for a change here", names the app's libraries. A Python hook uses only
  the standard library.
- `docs/rulings/rulings.md` holds the owner's rulings and `docs/rulings/history.md` the ones a
  test or one place holds. A finding that asks for what a ruling forbids is wrong. A change
  that bends a ruling is a must-fix.
- Before you report a missing test, read "Checks" in `AGENTS.md` and the criterion's test or
  `- no test:` line. A criterion gets a test only when its change reaches a topic of `flow.topics`
  in the main checkout's `.lem/settings.toml` or Lem's two-release rule. It gets a new test
  only for a break no test on the base catches.
- For a stage file: `skills/lem/SKILL.md`, which holds what is true in every stage.

## What counts as a defect here

- A sentence in a skill file that an agent would follow into a wrong act, or that two stage files
  say differently.
- A number in a skill file with no source and date.
- A tool's name in a stage file. It belongs in the agent's file under `skills/lem/harness/`.
- A command that falls back without a word, or refuses with no fix in its message.
- Documentation that describes a past state.

## Findings rejected here

None yet.
