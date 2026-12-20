"""The lines put on the pull request after it opens, at the merge review and after the merge
(`merge_text.edited`): the moved base's, each final line of a stand-in of the merge agent, the
owner's word that he reviews the task when he said it after the text was written, each
decision taken for him after it was written, by Lem or by any level but his (`merge_fold.lines`),
which the command that took it edits in at once (`text_now.py`), the line of each Repair of his
(`pr_his_repairs.py`), and after the merge the line of who gave it its word, the owner's words or
the rule Lem merged by (`merge_decided.merged_by`). The proposal writes the short frame
(`pr_text.body`). These steps bring it to the rule of now."""

from typing import TYPE_CHECKING

from lem.app import publication
from lem.app.landing import (
    merge_fold,
    merge_picks,
    merge_world,
    pr_his_repairs,
    stand_ins,
)
from lem.kernel.errors import Refusal
from lem.model.landing import autonomous, merge_decided, merge_lines, reconcile
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.app.landing.frame import Context
    from lem.records.record import Record

# The code of the refusal of a failed edit of the pull request's text.
EDIT = "text"


def moved_line(context: Context, landing: Landing) -> str | None:
    """The line of a merge on a moved base, if it needs one."""
    merged = landing.merged
    if merged is None or merged.text_updated:
        return None
    if merged.uncovered is not None:
        return merged.uncovered
    tree = context.ports.git.tree(context.workspace.checkout, merged.parent)
    trees = reconcile.Trees(checks=merge_world.checks_tree(context), parent=tree)
    return reconcile.line_of(landing, merged, trees, context.world.rules.base)[0]


def said(record: Record) -> tuple[str, ...]:
    """The line of who gave the merge on record its word, as the one commit of a squash has
    it (`merge_decided.merged_by`); none before the merge, and none for a merge on GitHub."""
    landing = record.landing or Landing()
    merged, standing = landing.merged, landing.standing
    if merged is None:
        return ()
    approved = None if standing is None else standing.at
    line = merge_decided.merged_by((merged.by, merged.via), merged.proof, approved)
    return () if line is None else (publication.masked(line),)


def decisions(record: Record) -> tuple[str, ...]:
    """Use the proposal's public form for the edit and for its confirmation."""
    taken = merge_fold.lines(record, merge_picks.one_lab_of(record))
    return tuple(map(publication.masked, taken))


def repairs(record: Record) -> tuple[str, ...]:
    """The public lines of the owner's Repairs, with private text marked."""
    return tuple(map(publication.masked, pr_his_repairs.lines(record.landing)))


def wanted(record: Record, moved: str | None) -> tuple[str, ...]:
    """The lines the pull request's text must hold: the moved base's, the final line of each
    stand-in of the merge agent, the line of the owner's mark that he reviews the task
    (`autonomous.reviews`), each decision taken for him, each Repair of his, and the line of
    who gave the merge its word."""
    fallback = stand_ins.finals(record.task.stand_ins, "merger")
    for_him = (
        *autonomous.reviews(record.task),
        *decisions(record),
        *repairs(record),
    )
    based = () if moved is None else (publication.masked(moved),)
    return (*based, *fallback, *for_him, *said(record))


def wanted_of(context: Context, record: Record) -> tuple[str, ...]:
    """The lines the edit of the pull request's text puts on it now."""
    landing = record.landing or Landing()
    return wanted(record, moved_line(context, landing))


def body_of(body: str, record: Record, moved: str | None) -> str | None:
    """The body with the lines of the moved base, the merger's stand-ins, the line of the
    owner's mark that he reviews the task, each decision taken for him, each Repair of his,
    and the line of who gave the merge its word, that it lacks, if any."""
    fallback = stand_ins.lines(record.task.stand_ins, "merger")
    picks = merge_picks.missing(body, decisions(record))
    lines = owed(body, record)
    if moved is None and not fallback and not picks and not lines:
        return None
    shown = body
    if moved is not None:
        shown = merge_lines.noted_body(body, publication.masked(moved)) or body
    shown = merge_picks.placed(with_stand_ins(shown, fallback), picks)
    return reviewed(shown, lines)


def owed(body: str, record: Record) -> tuple[str, ...]:
    """The lines after the body's own that it lacks or keeps once: the owner's mark that he
    reviews the task, each Repair of his that the body lacks, and who gave the merge its
    word."""
    his = merge_picks.missing(body, repairs(record))
    return (*autonomous.reviews(record.task), *his, *said(record))


def reviewed(body: str, lines: tuple[str, ...]) -> str:
    """The body with each of `lines` once, in their order: the line of the owner's mark that
    he reviews the task, each Repair of his, and the line of who gave the merge its word."""
    for line in lines:
        body = merge_lines.noted_body(body, line) or body
    return body


def with_stand_ins(body: str, fallback: tuple[stand_ins.Line, ...]) -> str:
    """The body with each stand-in's final line, in place of its earlier one; an earlier line
    that a later stand-in has as its own stays once the final line is in."""
    finals = {final for _, final in fallback}
    for earlier, final in fallback:
        if earlier in finals and final in body.splitlines():
            continue
        replaces = None if earlier == final else earlier
        body = merge_lines.noted_body(body, final, replaces=replaces) or body
    return body


def edit_refusal(record: Record, said: str) -> Refusal:
    """The forge's edit failed, leaving the same step due."""
    slug = record.task.slug
    if record.landing is not None and record.landing.merged is not None:
        return Refusal(
            EDIT,
            f"GitHub merged the pull request and its newer text waits ({said})",
            f"lem land merged {slug} tries the edit again",
        )
    return Refusal(
        EDIT,
        f"the merge agent's read waits for the pull request's newer text ({said})",
        f"give lem land merge-review {slug} the same reply again",
    )
