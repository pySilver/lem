---
worth: no
where: tests/levels.py:full_run_lock
added: 2026-12-11
---
# The full run waits with no time limit for another run's lock

A free hour runs `.venv/bin/python -I -B tests --level full` while another full run on the machine
holds `/tmp/lem-full-run.lock`. `full_run_lock` prints "waits for the full run that holds
/tmp/lem-full-run.lock" and then blocks on `fcntl.flock(held, fcntl.LOCK_EX)` with no time limit,
so the free hour's run waits until the other run ends, which can take the whole hour.

Decided against: only an unattended free hour meets it, it says that it waits, and the drift search of the free hour does not wait for the full run.
