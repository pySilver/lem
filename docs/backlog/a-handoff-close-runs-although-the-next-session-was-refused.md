---
worth: yes
where: src/lem/cli/session/close.py
added: 2026-12-05
---
# A handoff's close runs although the next session was refused

The build session of `go-alone-and-the-count-of-waits` ended its phase on 2026-12-05 at 14:31:55
UTC with two commands in one turn: `lem session next go-alone-and-the-count-of-waits` and, in the
background, `lem session close ... --why handoff --when-unselected`. `next` refused with
`handoff-form` (a line of `## Changed files` had no path and status), so no landing session opened.
`close` still closed the build session at 14:31:57. The task stayed `ready` with no live session
for 40 minutes, until the maintaining session opened one by hand (`lem session open ... --why dead`
at 15:12 UTC).

What a reader could get wrong: the refusal of `next` is right; the gap is that a close with
`--why handoff` does not check that a next session of the task opened after it.

The fix: `lem session close SLUG --why handoff` refuses while no session of the task opened after
the one it closes (`session-acts.jsonl` holds no newer `open`), and says to run `lem session next`
again; the stage text that tells a session to run both says to run the close only after `next`
printed `ok`.

Surfaced by the maintaining session's watch on 2026-12-05 (the task's transcript
`cc074285-4e62-415d-a88b-70064fae0a76`, the result of `lem session next`).
