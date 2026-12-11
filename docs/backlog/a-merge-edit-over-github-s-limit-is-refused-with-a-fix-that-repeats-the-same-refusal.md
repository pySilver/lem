---
worth: later
where: src/lem/app/landing/merge_notes.py:edit_refusal
added: 2026-12-11
---
# A merge edit over GitHub's limit is refused with a fix that repeats the same refusal

The text of a pull request on GitHub is 65,400 characters. The merge on a moved base adds its
lines to it, and the body of the edit comes to 65,700 characters. `merge_text.fits` refuses it
before the send by `edit_refusal`: code `text`, why "the merge agent's read waits for the pull
request's newer text (the body of the pull request is 65,700 characters, GitHub takes 65,536; its
largest part is the text on GitHub; nothing went to GitHub)", fix "give lem land merge-review SLUG
the same reply again". The same reply makes the same body and the same refusal, and no stage file
names the refusal `text` or says which part to make shorter, so the session follows the fix again
until the owner sees it. `merge_text.fits` is new in fix/lowered-bars-listed-by-file, so the
refusal's fix is wrong from the first release that refuses this size.
