"""The builder's own edits in its repair of a conflict, beyond git's stops, which the merge page's
part "The repair" names beside the conflict files and which make a criterion's proof again
(`model/landing/page_kept.py`, `app/landing/explainer_repaired.edited_of`,
`docs/plans/2026-12-12-repair-page-keeps-what-did-not-change.md`, task 1, criteria 2 and 3).

`Resolution.files` holds only the files git stopped on. A builder that also edits another file so
that the checks pass (the change's own test, or a test the base added) leaves no trace there, so
the rule reads the paths of git's diffs instead. The rule reads no git and no file.
"""


def builder_edits(
    diffs: tuple[tuple[str, ...], ...], left_out: frozenset[str]
) -> tuple[str, ...]:
    """Each path the builder's repair changed beyond git's stops, from the paths of git's four
    diffs `diffs`, in this order: the base's since the old proposal (`Proposed.base` to
    `Resolution.base`), the repair's (the tip proposed before to `Resolution.after`), the change
    before (`Proposed.base` to the tip proposed before) and the change now (`Resolution.base` to
    `Resolution.after`); less `left_out`, the resolution's files and Lem's rebuilds.

    Each path of the repair's diff that the base's diff does not name, in its order, since a
    rebase carries such a path unchanged; then each path of the base's diff that the change now
    touches and the change before did not, in its order, since a rebase that does not stop never
    makes the change touch a new path."""
    base, repair, before, now = diffs
    found = (
        *(path for path in repair if path not in base),
        *(path for path in base if path in now and path not in before),
    )
    return tuple(path for path in found if path not in left_out)
