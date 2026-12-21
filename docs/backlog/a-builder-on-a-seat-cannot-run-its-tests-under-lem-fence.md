---
worth: later
where: src/lem/adapters/seat_profile.py
added: 2026-12-21
---
# A builder on a seat cannot run its tests under lem fence

In the task keep-the-original-in-shape on 2026-12-21, the builder seat came from the settings, so
the builder and then the landing's polish pass ran through `lem seat run SLUG builder`. Inside that
worker, `lem fence -- COMMAND` stops with `Operation not permitted: '~/.config/lem/load.lock'`: the
seat's write profile does not let the worker write Lem's load lock in the owner's config folder.

Rule 4 of `agents/lem-builder.md` says to run each test as `lem fence -- COMMAND`. So each builder
on a seat either fails at its first test or, as in this task, gets a `failed:` line in its brief
and runs its tests with no fence. A test run with no fence takes no place of the machine's load,
so builders on seats can run their tests at the same time past the load the fence keeps.
