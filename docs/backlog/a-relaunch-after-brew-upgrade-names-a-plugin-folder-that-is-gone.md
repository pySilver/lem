---
worth: later
where: src/lem/adapters/claude_launch.py:launch_words
added: 2026-12-12
---
# A relaunch after brew upgrade names a plugin folder that is gone

A repository with no enabled install of `lem@lem` gets `--plugin-dir` on each task session's
launch line (`ClaudeHarness.plugin_folder` in `src/lem/adapters/harness_claude.py`), and that
folder is the plugin folder of the running release, under its Cellar folder, for example
`/opt/homebrew/Cellar/lem/0.4.29/libexec/lib/python3.14/site-packages/lem/data`. `brew upgrade
lem` to 0.4.30 removes the Cellar folder of 0.4.29. When the owner starts agterm again, agterm
runs each session's saved launch line, and Claude Code starts with a `--plugin-dir` that is gone:
the session has no plugin of Lem, so no hook of Lem records it and no `lem:` skill or agent is
there, or Claude Code does not start at all and its pane closes with the error. The file of the
standing texts in Lem's home folder outlives the upgrade; the plugin folder on the same line does
not.

Seen by the grilling of task standing-texts-in-the-system-prompt (2026-12-11), and filed by its
polish pass (2026-12-12).
