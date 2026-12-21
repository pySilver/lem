"""Find the harness and id of the task's current live session."""

from typing import TYPE_CHECKING

from lem.app.sessions import identity, log, reply_line

if TYPE_CHECKING:
    from lem.app.owner.looking import Looked
    from lem.app.sessions.here import Here
    from lem.model.owner.looks import Look


def session_of(here: Here, look: Look) -> str | None:
    """The session a reply reaches (`reply_line.reached`), by the open that carries the task and
    its rule (with none, by the session's moment in any pane, on the rule of the release before),
    while the task's session is live and its newest wake was answered."""
    if look.session is None or not look.session.live or look.session.unanswered:
        return None
    slug = look.record.task.slug
    folder = here.folder(slug)
    opened = log.carrier(log.read(folder))
    if opened is None:
        since = look.session.since
        line = reply_line.reached(folder, slug, since, None, launch=None)
    else:
        line = reply_line.reached(
            folder, slug, opened.at, opened.session, launch=opened.launch
        )
    return None if line is None else identity.named(line.agent, line.session_id)


def live_of(here: Here, seen: Looked) -> dict[str, str]:
    """The live sessions able to pick up a reply."""
    return {
        look.record.task.slug: name
        for look in seen.looks
        if (name := session_of(here, look)) is not None
    }
