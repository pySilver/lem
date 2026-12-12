"""The lines of a merge on a moved base and its agents in the pull request's text, once
(`landing.md` E, "Merge taken, text not updated"; `seam:pr-text-edit-fails`;
`main:land.noted`).

The new text is published at a path of its own and waits on record (`text_waits`) before the
forge's edit; the record keeps citing the text the forge confirmed until the edit succeeds. The
edit sends the body alone, so that a title the owner gave on the forge since Lem's look stays
(`main:land.noted`), and the text confirmed is the body the forge gives back, with the owner's
own words in it, once it holds every line the edit was for. A failed edit, or a body given back
without a line, leaves the step due, and the step that needs the line tries again. A body over
GitHub's limit whose merge's lines alone are over it puts the hold of a release on the task
(`docs/plans/2026-12-11-owner-refusals-hold-the-task.md`, criterion 3): only a newer Lem makes
those lines shorter, and the board's retry or `lem land merged` is the step again after it.

The merge call edits the text at once after the forge merged (`merged_shown`), so that the line
of who gave the merge its word is on the merged pull request when the call ends
(`docs/plans/2026-12-11-owner-word-and-builder-reach-held-in-code.md`, criteria 2, 5 and 10); a
failed edit there leaves the text waiting on record, and `lem land merged`, which comes next,
tries it again.
"""

from functools import partial
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.landing import changes, merge_notes, merge_picks, pr_size
from lem.kernel import files, release
from lem.kernel.errors import Refusal
from lem.ports.faults import Unanswered
from lem.records.landing.merge import Merged
from lem.records.landing.record import Landing
from lem.store import tasks

if TYPE_CHECKING:
    from lem.app.landing.frame import Context
    from lem.model.landing.world import PullSeen
    from lem.records.record import Record

TEXT = "pr-{0}-{1}.md"
SHORT = 12


def confirmed(record: Record, *, text: str | None) -> Record:
    """The record with the merge's text updated, citing the text the forge confirmed."""
    landing = record.landing or Landing()
    proposed, merged = landing.proposed, landing.merged
    if proposed is not None and text is not None:
        proposed = replace(proposed, text=text, text_waits=None)
    if merged is not None:
        merged = replace(merged, text_updated=True)
    return changes.landing(record, proposed=proposed, merged=merged)


def waiting(record: Record, *, text: str) -> Record:
    """The record with a newer text of the pull request that waits for the forge."""
    landing = record.landing or Landing()
    proposed, merged = landing.proposed, landing.merged
    if proposed is not None:
        proposed = replace(proposed, text_waits=text)
    if merged is not None:
        merged = replace(merged, text_updated=False)
    return changes.landing(record, proposed=proposed, merged=merged)


def named_of(record: Record, body: str) -> str:
    """The path of a body of the pull request's text in the task's folder: by its round and
    its digest, so a cut-off never changes a cited text."""
    digest = files.digest(body.encode())
    landing = record.landing or Landing()
    return TEXT.format(landing.round, digest[:SHORT])


def sent(context: Context, record: Record, edit: tuple[PullSeen, str]) -> Record:
    """Publish the newer text (`edit`: the pull request and its newer body), note that it
    waits, and send the body alone to the forge; the body it gives back is the text
    confirmed. A body over GitHub's limit is refused with what to cut, after the text waits on
    record and before it is sent (`pr_size.edit_refusal`), so the merge agent's call to the owner
    waits as after any failed edit, and with the hold of a release on the record of the text
    that waits when the merge's lines alone are over the limit (`fits`); a failed edit, or a
    body given back without a line the edit was for, is refused too, and the step stays due."""
    pull, body = edit
    named = named_of(record, body)
    files.publish(context.folder / named, body.encode())
    waits = context.write(record, partial(waiting, text=named))
    fits(context, (record, waits), body)
    try:
        given = context.ports.forge.update_pull(pull.number, None, body).body
    except Unanswered as error:
        raise merge_notes.edit_refusal(record, error.said) from error
    return context.write(
        waits, partial(confirmed, text=held_of(context, record, given))
    )


def fits(context: Context, records: tuple[Record, Record], body: str) -> None:
    """Refuse the edit's newer `body` when it is over GitHub's limit, with its size, the limit,
    the larger of the text on GitHub and the merge's lines (each line `merge_notes.wanted`
    names, by the record the edit was built from), and what to cut, never with the same step
    again, which gives the same body. When the merge's lines alone are over the limit, the hold
    of a release after the one that runs goes first on the record of the text that waits
    (`records`: the record the edit was built from, then that one), through its revision
    (`Context.write`), never on the first, whose revision that write made stale; a task that a
    hold keeps already gets no write."""
    if not pr_size.over(body):
        return
    record, waits = records
    parts = pr_size.edited(body, merge_notes.wanted_of(context, record))
    running = release.running() if pr_size.lem_over(parts) else None
    refused = refusal_of(waits, (body, parts), running)
    if running is not None:
        pr_size.held(context, waits, refused, running)
    raise refused


def refusal_of(
    waits: Record,
    edit: tuple[str, tuple[pr_size.Part, ...]],
    running: str | None,
) -> Refusal:
    """The refusal of the edit's newer body over GitHub's limit (`edit`: the body and its
    parts), by whether GitHub merged the pull request; `running` is the release that refused
    when the merge's lines alone are over the limit."""
    landing = waits.landing
    merged = landing is not None and landing.merged is not None
    return pr_size.edit_refusal(waits.task.slug, *edit, merged=merged, running=running)


def held_of(context: Context, record: Record, given: str) -> str:
    """The body the forge gave back after the edit, published by its digest; refused when it
    lacks a line the edit was for."""
    lacking = merge_picks.missing(given, merge_notes.wanted_of(context, record))
    if lacking:
        said = f"the text GitHub gave back lacks the line {lacking[0]!r}"
        raise merge_notes.edit_refusal(record, said)
    held = named_of(record, given)
    files.publish(context.folder / held, given.encode())
    return held


def edited(context: Context, record: Record) -> Record:
    """Confirm the lines of the merge agent and the moved base on the forge."""
    landing, pull = record.landing or Landing(), context.world.pull
    if pull is not None:
        body = merge_notes.body_of(
            pull.body, record, merge_notes.moved_line(context, landing)
        )
        if body is not None:
            return (
                observed(context, record, body)
                if body == pull.body
                else sent(context, record, (pull, body))
            )
    if landing.merged is not None and not landing.merged.text_updated:
        return context.write(record, partial(confirmed, text=None))
    return record


def observed(context: Context, record: Record, body: str) -> Record:
    """The forge holds the line already (an edit that a stop cut off before its record):
    the body it shows is published by its digest and cited as the confirmed text, and the
    text that waited is cleared."""
    named = named_of(record, body)
    proposed = record.landing.proposed if record.landing else None
    merged = record.landing.merged if record.landing else None
    if (
        merged is None
        and proposed
        and proposed.text == named
        and proposed.text_waits is None
    ):
        return record
    files.publish(context.folder / named, body.encode())
    return context.write(record, partial(confirmed, text=named))


def merged_shown(context: Context, outcome: object) -> object:
    """After the forge's merge (`outcome`), the pull request's text with the lines the merge
    wants (`edited`), the line of who gave it its word among them; an edit GitHub refused
    leaves the text waiting on record, for `lem land merged` to try again. Any other outcome
    as it is."""
    if not isinstance(outcome, Merged):
        return outcome
    record = tasks.read(context.workspace.state, context.record.task.slug)
    try:
        edited(context, record)
    except Refusal as refusal:
        if refusal.code != merge_notes.EDIT:
            raise
    return outcome
