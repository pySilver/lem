---
worth: no
where: src/lem/addons/experts/record.py:OPEN
added: 2026-11-28
---
# An expert answer whose answer: stands alone on its line is refused

An expert's answer whose `answer:` stands alone on its line, with its text on the next line
(`answer:`, then `Use Redis.`, then `why: It is there.`), is refused by `lem experts record` with
"the reply does not follow the brief": the `OPEN` pattern wants a character other than a space
after `answer:` on the same line. The `PICK` pattern refuses `pick:`, then `Redis`, then
`why: ...` the same way. No expert has written that form yet: Astra put only `why:` alone on its
line, in both answers of 2026-11-27. Seen outside the change by the builder of task
expert-answers-why-on-next-line (2026-11-28); the base commit has it.
Decided against: no expert writes that form today, and the refusal says to ask once more
