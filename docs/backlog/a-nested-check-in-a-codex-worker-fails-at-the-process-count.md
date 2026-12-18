---
worth: later
where: src/lem/app/landing/checks_outside.py:counted
added: 2026-12-17
---
# A nested check in a Codex worker fails at the process count

The Codex builder of fast-track-reuses-valid-review ran the review, review stop and
fast track journeys through `lem fence` on macOS. In both runs, 8 of 17 cases failed at
`lem land checks readme-says-receive`. The stop case reported `PermissionError` from
`sysctl()`. The other seven assertions hid the cause (`reports/01-read.md`).

The nested check counts other test runs when it takes a place. The lead reproduced
the error with `psutil.process_iter()` in the sandbox. Even when the outer command runs
outside it, `seat_profile.sandboxed` puts the test back in the worker's profile.
The lead ran the same files at `5d03c2ff3` outside that profile and all 17 passed
(the task's report, “Journey checks”).
