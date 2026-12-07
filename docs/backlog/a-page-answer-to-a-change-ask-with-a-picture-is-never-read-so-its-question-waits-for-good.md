---
worth: later
where: src/lem/app/asks/change_ask.py:stored_ask
added: 2026-12-07
---
# A page answer to a change ask with a picture is never read, so its question waits for good

Criterion 2 of a task shows a picture, `![The row](media/row.png)`, and the owner's help typed in
the session changes it (the fixture `pictured` of `tests/unit/asks/test_change_ask.py`).
`stored_ask` calls `change_ask.drafted`, which parses the text with the criterion's path as
written, and `change_ask.prompt_of` puts the whole criterion, its picture too, in the question's
one prompt line. `stored.stored_in` then copies the picture and writes its absolute path into the
stored file, but the prompt on record keeps `media/row.png`. A picture makes the ask a `page`
(`kind.kind_of`), and the place `session` opens it with `lem ask page`. He picks Yes.
`src/lem/model/asks/page_read.py:question_at` compares the heading's prompt, which the page took
from the stored file, with the prompt on record. The two differ, so the answer is the fault "Q1
answers ..., not ...", the whole page stays unread, and his Yes or No waits for good: the pull
request stays not green on a question he answered. Lem's question after his No (`change_follow`)
prompts with the criterion's text too. Read in the code, not run through Plannotator. Found by
review 2 of the task decision-pages-put-the-decision-first (should 2).

The repair takes the prompts on record from the stored text, after the paths move, or keeps the
picture out of the prompt line, on a line of the block of its own.
