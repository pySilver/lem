---
worth: no
where: tests/unit/guides/test_rulings.py:test_each_rule_kept_in_one_place_names_a_path_that_exists
added: 2026-12-05
---
# The rulings test checks a kept rule's path, not the part it quotes

`test_each_rule_kept_in_one_place_names_a_path_that_exists` checks that each line of "Kept in one
place" in `docs/rulings/history.md` has a day and names a path that exists. It does not check the
heading or the row the line quotes in parentheses. On `main` `26bcc9381` the line "A decision of the
plan does not hold the task: `held` keeps ..." named `skills/lem/SKILL.md` ("Where a task keeps its
state", the row `held`), that row was gone since the hold became `owner`, and the test passed. The
task instruction-files-get-smaller corrected the line.
Decided against: only a reader of the rulings history meets it, and a task that moves a part finds the lines that name it
