"""The two reasons a merge read holds, in each form the record has had: the merge agent's reason
for its verdict, and the sentence of its call on a moved base (`MergeRead`).

`merge_said.answered` writes a read on a moved base with the call's sentence in `why`, where
Lem 0.4.25 reads it (the merge commit's line, `merge_call.moved_line`, and the line of the
covered base, `reconcile_coverage.on_other_tree`), and the text after the verdict on its line in
`verdict_why`, which Lem 0.4.25 reads past. A read of Lem 0.4.25 on a moved base has the call's
sentence in `why` and no reason for its verdict. `verdict_why` and `base_why` are the one place
that tells the forms apart, and `shown` gives a reader the one to show on top of them, so a
reader of the verdict's reason never gives the base sentence of a call that stands as one; a read
of another round shows that sentence, since its call on the base, not its verdict, decides it.
"""

from typing import TYPE_CHECKING

from lem.model.landing import merge_said

if TYPE_CHECKING:
    from lem.records.landing.propose import MergeRead


def verdict_why(read: MergeRead, reads: tuple[MergeRead, ...]) -> str | None:
    """Give the verdict's reason, `verdict_why` on a moved-base call. Give None when an older read
    or carry kept only the base sentence. A carry can copy that sentence through more than one
    read.
    """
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
    the owner on a base that did not move or is safe, the merge agent's reason for that call
    (`verdict_why`), never the sentence of its call on the moved base; of a read of another round,
    whatever its verdict, that sentence, the reason the checks run again; of any other read, its
    `why` as recorded, which for a read that says merge on a moved base is still that sentence."""
    if read.verdict == "call" and read.base_call != merge_said.ROUND:
        return verdict_why(read, reads)
    return read.why
