---
worth: no
where: tests/unit/owner/test_fewer_commands_texts.py
added: 2026-12-11
---
# Two owner tests assert whole sentences of the texts

`tests/unit/owner/test_fewer_commands_texts.py` (`test_criterion_8_a_parked_task_resumes_and_a_breaker_offers_help_and_drop`)
asserts that `skills/lem/stages/park.md` holds the sentence "A parked task begun two or more
releases back comes back the same way", and `tests/unit/owner/test_waiting_say.py` compares the
whole lines of "Waits for you" with `==`. Rule 5 of "The rules of a test" in
`agents/lem-tester.md` allows no test of a sentence's exact wording: a message is checked by its
code or by the one value it must carry. A change of the words alone, with no change of what Lem
does, fails both files. The task a-release-stops-no-task changed the sentence of `park.md` and
the line in the test with it.
Decided against: only a builder who rewords a text meets it, and the open task tests-cut-to-breaks-worth-catching rewrites both files.
