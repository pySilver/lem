"""The lines of a bare `/lem`, which `lem waiting` says, so that the session says them as they are
and writes no summary of its own (`docs/plans/2026-12-10-fewer-commands-first-packet-asks.md`,
criterion 1 and task 3).

One line for each thing that waits, in the board's order: the task's name, what waits (the
thing's verb, as the board says it, `stacks.thing_of`), and where the owner acts. A question has
one place (`skills/lem/SKILL.md`; `model/asks/place.py`), so the place goes by the thing's kind:
a breaker and a plan to read in the task's thread of his Inbox; the criteria and his other waits
where the write of their hold or ask kept the question (`model/asks/place_kept.py`, as the board
reads it): a wait of the shape in the task's session, a fact or any other question past his yes in
the Inbox; a merge review and a merge at the pull request's address, but the question of what
the owner's repair at the merge call should change, which his Repair with no note left
(`merges.repair_row`), in the task's thread of his Inbox; a task with no session or
a stopped one by the command that opens one; a task queued after dropped ones and a block by the
words their entries carry, but a hold that waits for a release of Lem or for the owner's step,
whose verb says its fix already, by the task's session (`held_where`). Before them, one line for
each line of an open that waits with no task, oldest first: its request, its short words and the
session that asks it, "SLUG: here or new? In session NAME at the Mac." (`line_said`). The lines of
what Lem cannot see (a task record or a line's file that does not read, the sessions, the forge)
follow the rows, and with neither a row nor a line the first line says whether the list is whole.
"""

from typing import TYPE_CHECKING

from lem.app.owner import briefs, stacks
from lem.model.asks import place_kept
from lem.model.landing import waits_for
from lem.model.owner import inbox_line, merges, waiting

if TYPE_CHECKING:
    from collections.abc import Callable

    from lem.app.owner.line_looks import LineWaits
    from lem.app.owner.listed import ForgeSeen, Known
    from lem.app.owner.scope import Scope
    from lem.model.owner.looks import Look, Row

# The board's address of a task's thread in the owner's Inbox, by the task's name, or None.
type Link = Callable[[str], str | None]

NOTHING = "Nothing waits for you."
UNSEEN = "Nothing that Lem can see waits for you."
# The kinds whose one place is the task's thread in the Inbox.
INBOX = frozenset(("breaker", "plan"))
# The kinds whose place the write of their hold or ask kept.
KEPT = frozenset(("criteria", "held"))
PULL = frozenset(("review", "merge"))


def said(
    scope: Scope,
    unseen: tuple[str, ...],
    link: Link | None,
    waits: tuple[LineWaits, ...] = (),
) -> str:
    """The lines of the lines of an open that wait, `waits`, and of what waits in `scope`, then
    each line of what Lem cannot see, `unseen`; with neither, that nothing waits, or nothing
    that Lem can see."""
    lines = [line_said(one) for one in waits]
    lines.extend(
        line_of(row, scope.looks[row.task], link)
        for group in waiting.stacks(scope.rows)
        for row in group
    )
    if not lines:
        lines.append(UNSEEN if unseen else NOTHING)
    return "\n".join((*lines, *unseen))


def line_said(line: LineWaits) -> str:
    """One line of an open that waits: its request, its short words, and the session that asks
    it."""
    return f"{line.said()} In session {line.name} at the Mac."


def unseen_of(
    sessions: Known, forge: ForgeSeen, unread: tuple[str, ...] = ()
) -> tuple[str, ...]:
    """The lines of what the list could not read: each task record that does not read
    (`unread`, the lines standard error says too), the sessions, then the forge."""
    lines = (None if sessions.known else sessions.said, forge.said)
    return (*unread, *(line for line in lines if line))


def line_of(row: Row, look: Look, link: Link | None) -> str:
    """One thing that waits: its task, what waits, and where the owner acts."""
    verb = inbox_line.sentence(stacks.thing_of(row, look).verb)
    where = where_of(row, look, link)
    return f"{row.task}: {verb} {where}"


def where_of(row: Row, look: Look, link: Link | None) -> str:
    """Where the owner acts on the thing `row`, by its kind."""
    slug = row.task
    kind = row.kind
    if kind in INBOX:
        return in_inbox(slug, link)
    if kind in KEPT:
        here = place_kept.in_session(look.record.task)
        return in_session(slug) if here else in_inbox(slug, link)
    if kind in PULL:
        return pull_where(row, look, link)
    if kind == "blocked" and waits_for.held(look.record.task) is not None:
        return held_where(slug, look)
    return by_entry(row, look)


def pull_where(row: Row, look: Look, link: Link | None) -> str:
    """Where the owner acts on a merge review or a merge: the pull request's address, or the
    task's session with no pull request on record; but the task's thread in his Inbox for the
    question of what his repair at the merge call should change (`merges.repair_row`), whose
    one place it is."""
    slug = row.task
    if row.key == merges.repair_key(slug):
        return in_inbox(slug, link)
    landing = look.record.landing
    pull = landing.pull if landing else None
    return f"At {pull.url}." if pull else in_session(slug)


def held_where(slug: str, look: Look) -> str:
    """Where the owner acts on a hold that waits for a release of Lem or for his own step,
    whose verb already says the step and its fix (`verbs.held_step`): the release lifts the
    hold with no act in the session, which waits until then; his go on goes to the task's
    session."""
    if waits_for.release_of(look.record.task) is not None:
        return f"The session of {slug} waits until then."
    return in_session(slug)


def by_entry(row: Row, look: Look) -> str:
    """Where the owner acts on a task with no session, a stopped one, a task queued after
    dropped ones, or a block: the words its entry of `lem waiting` carries."""
    slug = row.task
    if row.kind == "session":
        return f"Open one with lem session open {slug} --why dead."
    entry = briefs.entry_of(row, look)
    if entry.open:
        return f"Open one with {entry.open}."
    if entry.start and entry.drop:
        return f'Say "{entry.start}", or {entry.drop}.'
    if entry.fix:
        return inbox_line.sentence(entry.fix)
    return in_session(slug)


def in_session(slug: str) -> str:
    """The task's session, named by the task."""
    return f"In the session of {slug}."


def in_inbox(slug: str, link: Link | None) -> str:
    """The task's thread in the owner's Inbox, by the board's address, or by the task with
    none."""
    address = link(slug) if link else None
    thread = address or f"the thread of {slug}"
    return f"In the Inbox ({thread})."
