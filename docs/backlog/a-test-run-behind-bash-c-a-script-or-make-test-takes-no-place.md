---
worth: later
where: src/lem/app/landing/checks_outside.py
added: 2026-12-12
---
# A test run behind bash -c, a script or make test takes no place

The load fence sends a Bash part through `lem fence` only when its words, past `timeout`, `time`
and `env`, start with an entry of `[checks] tests` (`hooks/test_runs.py`). A builder that runs
the suite behind `bash -c`, in a script of its own or as `make test` starts it at once, with no
place, beside the counted runs. `checks_outside.py` only counts such runs at each take: on the
owner's Mac on 2026-12-12, 33 of the 92 takes of a test place had at least one run outside the
count beside them, and 4 of the 18 landing takes (the scout's report of the task
fewer-test-runs-at-once, read from `places.log`). So the count of 1 test run at a time, the
default since that task, is not a ceiling: each such run adds its own workers to those of the
counted runs on the Mac's 10 cores. The owner chose to leave this out of that task and to file this
item (his O3a).
