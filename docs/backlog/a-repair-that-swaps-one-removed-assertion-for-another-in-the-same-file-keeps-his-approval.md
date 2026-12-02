---
worth: later
where: src/lem/model/landing/green_checks.py:checks
added: 2026-12-02
---
# A repair that swaps one removed assertion for another in the same file keeps his approval

Found by GPT 6.2 Sol's second read of the one rule of the owner's approval (finding 1,
2026-12-02); checked in the code, not run.

1. The owner approves a pull request whose run lowered the bar in `tests/unit/test_login.py`:
   one assertion removed (assertion A), and no review holds the reason.
2. The base moves, and the recheck on it is red. A builder repairs it: the repair restores
   assertion A and removes assertion B in the same file.
3. The review does not hold the new removal and leaves no must-fix. The run records one lowered
   bar for that file, `1 assertion(s) fewer` (`bar_lines.py:153`), as before.
4. The key of the lowered bar holds the file and how much lower it is
   (`green_checks.py:53`), so it is the key he approved. The approval carries over the repair,
   and the board server merges in his name a change that removes another assertion than the one
   he saw.

`main` before the one rule holds the same facts in its words (the file and the count), so this
is no regression of the rule. The repair needs a new fact on the record: which assertions a
patch removes (the lines of the bar check that each removal names), so that the lowered bar's
key holds their identity and a swapped assertion is another key.
