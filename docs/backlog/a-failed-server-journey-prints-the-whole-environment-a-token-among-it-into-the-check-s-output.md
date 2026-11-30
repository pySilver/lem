---
worth: later
where: tests/journeys/test_server_handover.py:env
added: 2026-11-30
---
# A failed server journey prints the whole environment, a token among it, into the check's output

The `env` fixture of `tests/journeys/test_server_handover.py`, and the same fixture of
`tests/journeys/test_server_slice.py`, returns `{**os.environ, "XDG_CONFIG_HOME": ...,
"LEM_SERVE": "off"}`. When a case that takes it fails, pytest prints the fixture's value in the
traceback, so the whole environment of the test entry, `CLAUDE_CODE_MESSAGING_TOKEN` among it, goes
into the output file of the check. On 2026-11-30 the measurement of task
landing-check-in-two-tiers ran `--level full`; the journey
`test_a_server_whose_keg_an_update_removed_hands_over_and_the_board_says_lem_was_updated[the-same-release-at-a-new-revision]`
failed, and its log held the token's value until the builder removed it by hand.
