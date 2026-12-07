"""The two reasons a merge read holds, in each form the record has had: the merge agent's reason
for its verdict, and the sentence of its call on a moved base (`MergeRead`).

`merge_said.answered` writes a read on a moved base with the call's sentence in `why`, where
Lem 0.4.25 reads it (the merge commit's line, `merge_call.moved_line`, and the line of the
covered base, `reconcile_coverage.on_other_tree`), and the text after the verdict on its line in
`verdict_why`, which Lem 0.4.25 reads past. A read of Lem 0.4.25 on a moved base has the call's
sentence in `why` and no reason for its verdict. `verdict_why` and `base_why` are the one place
that tells the forms apart, and `shown` gives a reader the one to show on top of them, so a
reader of the verdict's reason never gives the base sentence as one.
"""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from lem.records.landing.propose import MergeRead


def verdict_why(read: MergeRead, reads: tuple[MergeRead, ...]) -> str | None:
    """The merge agent's reason for the verdict of `read`, one of the landing's `reads`, or
    None: on a read with a call on a moved base its `verdict_why`, which a read of Lem 0.4.25
    and a read of another round that Lem wrote (`merge_said.unrecorded`) have none of; on any
    other read its `why`. Lem 0.4.25 carried a read on a moved base with that call's sentence
    in `why` and no call, and kept the carry beside the read it came from: a carry with no
    `verdict_why`, which this release always writes beside a `why`, whose `why` is the `why` of
    a read with a call is such a carry, or a carry of one, and gives None too."""
    if read.base_call is not None:
        return read.verdict_why
    old_carry = read.carried_from is not None and read.verdict_why is None
    if old_carry and any(
        found.base_call is not None and found.why == read.why for found in reads
    ):
        return None
    return read.why


def base_why(read: MergeRead) -> str | None:
    """The sentence of the call of `read` on a moved base, or None for a read with no call."""
    return None if read.base_call is None else read.why


def shown(read: MergeRead, reads: tuple[MergeRead, ...]) -> str | None:
    """The reason a reader shows for `read`, one of the landing's `reads`: of a read that calls
    the owner, the merge agent's reason for that call (`verdict_why`), never the sentence of its
    call on a moved base; of any other read, its `why` as recorded, which for a read that says
    merge on a moved base is still that sentence."""
    return verdict_why(read, reads) if read.verdict == "call" else read.why
