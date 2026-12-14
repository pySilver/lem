"""The close of the old task's open pull request at a start again, before its drop, so that no
merge can come after the old task ends
(`docs/plans/2026-12-14-start-again-with-what-was-learned.md`,
"How it works", step 6; criterion 5, decision 5 of the plan, 6 and 9 of the task's record).

The request is the one the landing record names, or, when it names none but the branch was pushed,
the open request whose head is the old branch at Lem's recorded push, as `model/landing/propose.py`
`adopted` adopts one; a request at another head is somebody else's and stays open, and the line
names it. A request the forge shows queued is taken out of the queue first and read back out of
it, since GitHub's docs do not say that a close alone takes it out. A request the forge shows merged
is refused with the drop's code, `merged`, and its fix: the task lands. A run cut between the
close's comment and the close finds Lem's own comment and posts no second one.
"""

from typing import TYPE_CHECKING, NamedTuple

from lem.kernel.errors import Refusal

if TYPE_CHECKING:
    from lem.app.wiring import Ports
    from lem.ports.forge_facts import Pull
    from lem.records.record import Record


OPEN = "open"
# The old task's request, or None, and the line of a request at another head that stays open.
type Found = tuple[Pull | None, str | None]


class Closed(NamedTuple):
    """What the close did: the address of the request it closed (or found closed), and the
    line of a request at another head that stays open."""

    url: str | None = None
    left: str | None = None


def by_head(ports: Ports, branch: str, pushed: str) -> Found:
    """The open request on `branch` at Lem's recorded push `pushed`, and the line of one at
    another head, which stays open."""
    pulls = ports.forge.find_pulls(branch, None)
    shown = [one for one in pulls if one.state == OPEN]
    mine = [one for one in shown if one.head == pushed]
    ours = mine[0] if mine else None
    others = [one.url for one in shown if one.head != pushed]
    if not others:
        return ours, None
    return ours, f"pull request {others[0]} at another head than Lem's push stays open"


def found(ports: Ports, record: Record) -> Found:
    """The old task's request, and the line of one at another head that stays open."""
    landing, branch = record.landing, record.task.branch
    if landing is None:
        return None, None
    if landing.pull is not None:
        return ports.forge.pull(landing.pull.number), None
    if landing.pushed is None or branch is None:
        return None, None
    return by_head(ports, branch, landing.pushed)


def merged(record: Record, pull: Pull) -> Refusal:
    """The refusal of a start again whose request the forge merged: the task lands."""
    slug = record.task.slug
    return Refusal(
        "merged",
        f"the forge merged the pull request {pull.url} of {slug}: a merged task is not "
        "started again, and the task lands",
        f"lem land merged {slug}",
    )


def unqueued(ports: Ports, pull: Pull) -> Pull:
    """The request out of the merge queue, read back; refused when it stays there."""
    if pull.queued is None:
        return pull
    ports.forge.unqueue(pull.number)
    shown = ports.forge.pull(pull.number)
    if shown.queued is None:
        return shown
    raise Refusal(
        "again-queued",
        f"the pull request {pull.url} stays in the merge queue ({shown.queued}) after Lem "
        "took it out, and a close could let it merge: nothing was closed",
        f"the owner takes {pull.url} out of the merge queue on GitHub, then the start again "
        "runs again",
    )


def posted(ports: Ports, number: int, text: str) -> bool:
    """Whether the request holds Lem's own comment `text` already, by the account the forge
    runs as."""
    login = ports.forge.signed_in()
    shown = ports.forge.comments(number)
    mine = [one.body for one in shown if one.author == login]
    return text in mine


def closed(ports: Ports, record: Record, text: str) -> Closed:
    """Close the old task's open request with the comment `text`, out of the merge queue
    first; refused when the forge merged it."""
    pull, left = found(ports, record)
    if pull is None:
        return Closed(left=left)
    if pull.state == "merged":
        raise merged(record, pull)
    if pull.state == OPEN:
        pull = unqueued(ports, pull)
        said = None if posted(ports, pull.number, text) else text
        ports.forge.close_pull(pull.number, said)
    return Closed(url=pull.url, left=left)
