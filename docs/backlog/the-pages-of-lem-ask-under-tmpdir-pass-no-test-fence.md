---
worth: no
where: src/lem/cli/ask/temp_pages.py:page_file
added: 2026-11-28
---
# The pages of lem ask under TMPDIR pass no test fence

While the test entry sets `LEM_TEST_ROOT`, `lem ask` makes the folder `$TMPDIR/lem-ask`
(`temp_pages.page_file`: `home.mkdir`, then a `NamedTemporaryFile` in it), and `asking.py` and
`board/page_copy.py` unlink and make files there; none of these passes `fence.inside_test_root`.
Only the wait word, written through `files.write_whole`, passes the fence. A case that ran
`lem ask` with a `TMPDIR` outside the run's root would write there, and no trip would fail it.
The entry points `TMPDIR` into the run's root, so no case writes outside it today.

Decided against: only a test that sets its own `TMPDIR` outside the run's root meets it, and none does.
