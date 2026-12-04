---
worth: no
where: src/lem/cli/board/page_copy.py:openable
added: 2026-11-28
---
# The temporary pages under TMPDIR pass no test fence

While the test entry sets `LEM_TEST_ROOT`, `lem board --page` makes the folder `$TMPDIR/lem-ask`
(`openable`: `folder.mkdir`), and `lem ask page` writes and removes the page's small file in
`$TMPDIR/lem-page` (`src/lem/hooks/page_mark.py:write` and its removal there); none of these
passes `fence.inside_test_root`. One write there passes the fence: the copy of a page, through
`files.publish`. A case that ran `lem board --page` or `lem ask page` with a `TMPDIR` outside the
run's root would write there, and no trip would fail it. The entry points `TMPDIR` into the run's
root, so no case writes outside it today.

Decided against: only a test that sets its own `TMPDIR` outside the run's root meets it, and none does.
