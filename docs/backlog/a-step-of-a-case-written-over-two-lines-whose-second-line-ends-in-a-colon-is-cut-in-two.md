---
worth: later
where: src/lem/model/criteria/lines.py:worded
added: 2026-12-07
---
# A step of a case written over two lines whose second line ends in a colon is cut in two

A criteria file has the step "   2. The owner opens the tab and reads what it" with its next line
"      says:". `worded` stores a line under a case that ends in ":" as an entry of its own, the
way it stores a label between two runs ("After:"), so the case holds "2. The owner opens the tab
and reads what it" and "says:" as two entries, though the module's docstring says that a step
written over two lines is one. The tab Criteria and decisions then shows "says:" as a label
between two runs, and the owner reads the step cut in two before his yes.

Seen outside the change by the builder of task criterion-case-number-once (2026-12-07); the base
commit has it.
