"""Open a draft for one independent review of a small change. Publish only a neutral
title and status before the review. A stop after either remote write can resume from
the recorded push and the matching draft. A final proposal makes only that draft ready.
"""

from dataclasses import replace
from typing import TYPE_CHECKING

from lem.app import publication
from lem.app.criteria import protected
from lem.app.landing import changes, propose_push
from lem.kernel.errors import Refusal
from lem.model.landing import merge_careful, propose
from lem.model.landing.propose_facts import small
from lem.records.landing.record import Draft, Landing

if TYPE_CHECKING:
    from lem.app.landing.frame import Context
    from lem.model.landing.world import PullSeen
    from lem.ports.forge_facts import Pull as Remote
    from lem.records.landing.record import Pull

BODY = "Lem is checking this change. The review and the results will follow."


def opened(context: Context) -> Context:
    """Start CI after the local checks. A task with an existing proposal follows its usual path."""
    record, world = context.record, context.world
    landing = record.landing or Landing()
    if not small(record) or merge_careful.careful(record) or world.feature:
        return context
    if landing.pull or landing.proposed or not world.tip:
        return context
    checked = landing.checked
    if not checked or checked.outcome != "passed" or checked.tip != world.tip:
        return context
    found = propose.adopted(record, world)
    if isinstance(found, Refusal):
        raise found
    if found and not found.draft and not landing.draft:
        return context
    own(context, found)
    protected.checked(
        context.ports.git, context.worktree, record.task.criteria, world.tip
    )
    return published(context)


type Words = tuple[str, str]


def own(context: Context, found: PullSeen | None, words: Words | None = None) -> None:
    """Check identity before any push, edit or ready call. A closed draft needs attention."""
    landing = context.record.landing or Landing()
    saved = landing.draft
    if not saved and not (found and found.draft):
        return
    if not found or len(context.world.candidates) != 1:
        raise mismatch()
    if found.author != context.ports.forge.signed_in():
        raise mismatch()
    if not matches(found, saved, context.record.task.slug, words):
        raise mismatch()


def matches(
    found: PullSeen, saved: Draft | None, slug: str, words: Words | None
) -> bool:
    """A retry can find the neutral draft or the proposal it already wrote."""
    if saved is None:
        return neutral(found, slug)
    if (saved.number, saved.url) != (found.number, found.url):
        return False
    return neutral(found, slug) or (found.title, found.body) == words


def neutral(pull: PullSeen | Remote, slug: str) -> bool:
    """Recognize the draft after an interrupted create."""
    title = f"Draft for {slug}"
    return pull.draft and pull.title == title and pull.body.strip() == BODY


def checked(context: Context, pull: Remote) -> None:
    """Refuse a different source, destination, status or author."""
    world = context.world
    if (pull.head, pull.head_ref, pull.base) != (
        world.tip,
        world.branch,
        world.rules.base,
    ):
        raise mismatch()
    if pull.state != "open" or pull.author != context.ports.forge.signed_in():
        raise mismatch()


def created(context: Context) -> Remote:
    """Reuse the draft only after the push reached the forge."""
    world, forge = context.world, context.ports.forge
    slug = context.record.task.slug
    if world.candidates:
        return forge.pull(world.candidates[0].number)
    title = f"Draft for {slug}"
    publication.check("draft title", title)
    return forge.draft_pull(world.branch, world.rules.base, title, BODY)


def published(context: Context) -> Context:
    """Use only the draft with the task's own recorded push, title and destination."""
    world = context.world
    record = propose_push.pushed(
        context, push=world.remote != world.tip, link_case=world.link_case
    )
    pull = created(context)
    checked(context, pull)
    if not neutral(pull, record.task.slug):
        raise mismatch()
    prior = (record.landing or Landing()).draft
    if prior and (prior.tip, prior.base) == (pull.head, world.base):
        return replace(context, record=record)
    draft = Draft(
        number=pull.number,
        url=pull.url,
        tip=pull.head,
        base=world.base,
    )
    record = context.write(record, lambda old: changes.landing(old, draft=draft))
    return replace(context, record=record)


def mismatch() -> Refusal:
    """The owner may have changed the pending draft on the forge."""
    return Refusal(
        "draft-moved",
        "the draft on the forge differs from the task's draft",
        "check its number, branch, destination, status and text before the next proposal",
    )


def ready(context: Context, pull: Pull) -> None:
    """A lost reply after the ready call needs only a fresh look."""
    draft = (context.record.landing or Landing()).draft
    if draft is None:
        return
    if (draft.number, draft.url) != (pull.number, pull.url):
        raise mismatch()
    forge = context.ports.forge
    current = forge.pull(pull.number)
    checked(context, current)
    if current.draft:
        current = forge.ready_pull(pull.number)
        checked(context, current)
    if current.draft:
        raise mismatch()
