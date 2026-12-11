---
worth: later
where: src/lem/cli/doctor/agents.py:agent_at
added: 2026-12-11
---
# The doctor finds an agent in any install of Lem that reaches the repository, not in the one Claude Code selects

With an old project-scope install of lem@lem and a newer user-scope one in the same repository, agent_at takes any reaching install whose folder holds the agent's file and says found, while claude_plugin.Installs.selected_for ranks the project install first, so the session has no lem:lem-persona and the panel stops; the builder, tester and writer rows read the same way on the base.

Seen outside the change by review round 1 of task persona-starts-with-no-instruction-files (2026-12-11); the base commit has it.
