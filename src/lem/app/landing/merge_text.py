"""The lines of a merge on a moved base and its agents in the pull request's text, once
(`seam:pr-text-edit-fails`; `main:land.noted`). The new text is published at a path of its own
and waits on record (`text_waits`) before the forge's edit; the record keeps citing the text the
forge confirmed until the edit succeeds. The edit sends the body alone, so that a title the
owner gave on the forge since Lem's look stays (`main:land.noted`), and the text confirmed is
the body the forge gives back, with the owner's own words in it, once it holds every line the
edit was for. A failed edit, or a body given back without a line, leaves the step due, and the
step that needs the line tries again. The merge call edits the text at once after the forge merged
(`merged_shown`), so that the line of who gave the merge its word is on the merged pull request
when the call ends; a failed edit there leaves the text waiting on record, and `lem land
merged`, which comes next, tries it again.
"""

from functools import partial
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app import publication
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
    """Publish the newer pull request body and record that it waits before the send. Refuse an
    oversized body with what to cut before the forge sees it, so the record still names the
    edit due.
    """
    pull, body = edit
    publication.check("pull request", body)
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
    """Refuse an oversized body with the larger part and what to cut. When the merge lines alone
    exceed the limit, hold for a later release unless already held. Use the waiting record's
    revision: the write made the first one stale.
    """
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
