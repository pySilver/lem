---
worth: no
where: tests/contract/test_harness.py:test_the_machines_process_table_gives_the_children_of_a_live_process
added: 2026-12-12
---
# The contract case of a live process's children failed once in about 42 runs

`test_the_machines_process_table_gives_the_children_of_a_live_process` of
`tests/contract/test_harness.py` failed once at its assert on line 798, in about 1 of 42 runs, on
2026-12-12 while task lighter-board-server measured the board server on the same Mac (its report
04). It passed in the 41 runs after. The failure's detail was not kept, and no later run
reproduced it.

Decided against: one failure under the load of a measurement, with no detail and no second sight of it.
