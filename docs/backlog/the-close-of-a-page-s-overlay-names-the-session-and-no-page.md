---
worth: no
where: src/lem/adapters/agterm_pages.py:AgtermPages.close_overlay
added: 2026-11-27
---
# The close of a page's overlay names the session and no page

`close_overlay` reads the session's overlay tree, and when the tree shows the page it runs
`agtermctl session overlay close --target SESSION`, which names the session and no page.
`lem ask page` closes its page this way when the page ends (`src/lem/app/asks/page_shown.py`):
after his answer, after an answer that came from elsewhere, or after his close. When another page
opens over that session between the read of the tree and the close (a text to mark up, or the
next page of the task once the first one's end is on record), the close shuts that page in place
of the first. That needs the other page to open within milliseconds of the first one's end; no
test measured it.

Decided against: nobody saw it happen, and the close of agterm names no page to aim at.
