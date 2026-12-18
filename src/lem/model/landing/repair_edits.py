"""The builder's own edits in its repair of a conflict, beyond git's stops, which the merge page's
part "The repair" names beside the conflict files and which make a criterion's proof again.

`Resolution.files` holds only the files git stopped on. A builder that also edits another file
so that the checks pass (the change's own test, or a test the base added) leaves no trace there,
so the rule reads the paths of git's diffs instead. The rule reads no git and no file.
"""


def builder_edits(
    diffs: tuple[tuple[str, ...], ...], left_out: frozenset[str]
) -> tuple[str, ...]:
    """Beyond git's stops and Lem's rebuilds, take repair paths absent from the base diff, then
    base paths newly touched by the change. A clean rebase adds neither. Give `diffs` in order:
    base, repair, change before and change now.
    """
    base, repair, before, now = diffs
    found = (
        *(path for path in repair if path not in base),
        *(path for path in base if path in now and path not in before),
    )
    return tuple(path for path in found if path not in left_out)
