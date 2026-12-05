---
worth: later
where: docs/assets/lem-site.css
added: 2026-12-05
---
# The docs break inline code after a hyphen on a phone

On a phone 375 px wide, the docs site breaks a name in inline code after its hyphen:
`mac-mini:4538` of `docs/two-computers.md` shows as `mac-` at the end of one line and `mini:4538`
at the start of the next, and `/lem i-review <task>` shows as `/lem i-` and `review <task>`. A
reader who types what he sees types a break or a space that is not in the command. The landing
page had the same break in its install lines (`--scope`), which the task
docs-and-site-after-plannotator repaired with a span that does not wrap; `docs/assets/lem-site.css`
has no such rule for inline code.

Seen by the lead of task docs-and-site-after-plannotator (2026-12-05).
