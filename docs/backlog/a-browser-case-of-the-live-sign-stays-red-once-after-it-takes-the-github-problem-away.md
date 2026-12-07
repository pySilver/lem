---
worth: later
where: tests/browser/test_live_sign.py:test_a_look_at_github_that_failed_turns_the_sign_red_in_its_own_words
added: 2026-12-07
---
# A browser case of the live sign stays red once after it takes the GitHub problem away

The landing check `.venv/bin/python -I -B tests --level landing` of task
board-clock-icon-and-decisions-link failed on its tip ab42147c6 in one case only:
`browser.test_live_sign.test_a_look_at_github_that_failed_turns_the_sign_red_in_its_own_words`
(line 8279 of `.lem/state/tasks/board-clock-icon-and-decisions-link/checks/r1-1-eb2142684bda.log`;
"level browser: collected 237, passed 236, skipped 0, failed 1"). The case put the GitHub line
into the server's memory (`kept.problems[forge_look.PROBLEM] = GITHUB`), saw the sign red in those
words, then popped the line. At line 258, `shows(page, "live", "ok")` waited its 15 s: Playwright
resolved the sign 34 times, and each time it was still `st-live bad` with the GitHub line in its
text and its title.

The task's diff touches no Python of the board. Run alone, the case passed on the tip and on the
base a5c66e6a4 ("collected 1, passed 1" each). Of the 93 check logs under
`.lem/state/tasks/*/checks/` that name the case on 2026-12-07, 92 say `ok` and only this one says
`FAIL`. So the defect is intermittent and is the base's. Its cause is not found: the case's
docstring says that a board of example tasks runs no duty of the server, so nothing should put
the line back once the case pops it.

A red landing check stops the landing and starts a builder to repair it, so each such failure
costs a task a repair round on a change that did not cause it.
