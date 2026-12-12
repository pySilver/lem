---
worth: no
where: src/lem/addons/cast/person.py:named
added: 2026-12-12
---
# The panel's default Codex seat is named sol whatever model answers

A persona whose file names no seats answers on the panel's two default seats, `claude/opus` and
`codex` with no model. `named` in `src/lem/addons/cast/person.py` names a `codex` seat with no model
`sol`, so the persona's answer goes to `<persona>.sol.md`, and `skills/lem-panel/SKILL.md` says the
default seats are named `opus` and `sol`. That seat names no model, so Codex runs its own default:
on a machine whose `~/.codex/config.toml` sets `model = "gpt-6.3-astra"`, Astra writes the answer in
`seller.sol.md`. The file's name then names a model that did not answer.

Seen outside the change by the builder of task shipped-codex-seats-on-astra-6-3 (2026-12-12); the base commit has it.

Decided against: only a reader of the answer files meets the name, and no result changes with it
