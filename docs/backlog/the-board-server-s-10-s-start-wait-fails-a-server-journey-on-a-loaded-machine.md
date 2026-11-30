---
worth: later
where: src/lem/board/start.py:started
added: 2026-11-30
---
# The board server's 10 s start wait fails a server journey on a loaded machine

`started` waits `START_WAIT = 10.0` seconds for a new board server to answer, else refuses with
`server-start-timeout`. On 2026-11-30, in the `--level full` run of task
landing-check-in-two-tiers on the owner's MacBook Pro at a load average of 43, the journey
`tests/journeys/test_server_handover.py::test_a_server_whose_keg_an_update_removed_hands_over_and_the_board_says_lem_was_updated[the-same-release-at-a-new-revision]`
failed with `server-start-timeout` ("gave no answer in 10 s"). The commit under test changed one
line of a stage file, so the red came from the load and not from the change. A red full run on
`main` now stops a release (`AGENTS.md`, "A release"), so this red costs another full run of about
40 minutes (42 min 24 s in that measurement).
