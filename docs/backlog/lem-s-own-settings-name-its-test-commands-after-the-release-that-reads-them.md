---
worth: later
where: .lem/settings.toml
added: 2026-11-30
---
# Lem's own settings name its test commands after the release that reads them

The task load-fence-on-test-commands adds the key `checks.tests`, which the load fence reads, but
Lem's own `.lem/settings.toml` does not get it: the installed Lem reads the main checkout's file,
and Lem 0.4.4 refuses a key of `[checks]` it does not know (`settings/files.py`, `keyed`, code
`settings-key`), so a merge of the line would stop every `lem` command and every landing of this
repository until the release that knows the key. Until the line is there, the fence holds no test
run of a task's agent here, and `lem doctor` says that the project names no test commands.

After the release that reads `checks.tests`, and once this machine runs it, add to `[checks]` of
`.lem/settings.toml`, after `serial`:

    # The start of each command that runs the tests. A Bash command of a task's agent, or a part
    # of its shell line, that starts with one waits while the machine's load is at or above
    # load.start (the load fence); a builder's `.venv/bin/python -I -B tests --level unit PATHS`
    # starts with it. Lem does not run these.
    tests = [".venv/bin/python -I -B tests"]
