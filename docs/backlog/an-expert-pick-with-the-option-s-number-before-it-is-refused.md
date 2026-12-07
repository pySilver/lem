---
worth: later
where: src/lem/addons/experts/record.py:parsed
added: 2026-12-07
---
# An expert pick with the option's number before it is refused

An expert of the ladder answers a design choice with a pick that copies an option word for word
but puts the option's number before it, as `pick: 3. PLAIN WORDS FOR THE BASE: ...`, though the
brief lists the options with no numbers. `lem experts record` refuses it with `expert-pick` ("...
is not an option of the brief", fix "copy an option word for word"): `parsed` compares the pick
with the options exactly. On 2026-12-07, in the task review-rounds-stop-after-three, the Astra
expert answered so in 3 of its 4 answers, and two refusals in a row left that expert's answer out
of one decision of the ladder. Seen outside the change by the shape of task
review-rounds-stop-after-three (2026-12-07); the base commit has it.
