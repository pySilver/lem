---
worth: no
where: tests/release/test_package.py:test_both_archives_contain_the_plugin_files_and_the_wheel_its_commands
added: 2026-12-12
---
# ConfigParser lowercases the command names before the comparison

a wheel whose pyproject.toml declared LEM-HOOK = "lem.launch:hook" reads as lem-hook and passes the check; the base has the same ConfigParser read

Seen outside the change by review round 1 of task release-level-after-the-new-suite (2026-12-12); the base commit has it.

Decided against: only an uppercase typo in [project.scripts] meets it, and the default case-insensitive file system of macOS still finds that command for hooks/run
