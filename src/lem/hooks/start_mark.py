"""The session-start hook's mark: one line of context, at each start of a session in a checkout
with Lem's state, that names the session's task, or says that the session holds none
(`docs/plans/2026-12-13-ended-task-goes-whole-after-keep-days.md`, task 4).

The agent keeps a session-start hook's context in the session's own record, where no message the
owner types can write it: Claude Code as an `attachment` record with `hookEvent` `SessionStart`,
of type `hook_success` with the context as `content` when the hook prints plain text, and of type
`hook_additional_context` with the context in its `content` list when the hook prints JSON;
Codex as a `developer` message whose `content_item_kinds` is `hooks.additional_context`, for
plain text and JSON alike (probes of Claude Code 2.1.346 and codex-cli 0.177.3 on the owner's
Mac, 2026-12-14). Claude Code's `/clear` starts a new transcript whose marks come before the
`/clear` record, and a resume appends to the same transcript, its mark after the messages
before it. So the mark of a session's first start comes before any message the owner typed in
it, and the proof of his typed word reads the task of a session whose task folder is gone from
its marks (`app/owner/word_typed.py`).

The texts are the one form the hook writes and the readers of a transcript read
(`adapters/claude_placed.py`, `adapters/codex_talk.py`).
"""

from lem.hooks import where

TYPE_CHECKING = False
if TYPE_CHECKING:
    from collections.abc import Mapping

# The mark of a task's session, before the task's name, and the mark of a session with no task.
TASK = "lem: the session of the task "
NO_TASK = "lem: a session with no task"


def mark(environ: Mapping[str, str]) -> str:
    """The mark of the session `environ` names: of the task `LEM_TASK` names, else of a session
    with no task."""
    slug = where.slug_of(environ)
    return NO_TASK if slug is None else f"{TASK}{slug}"


def named(context: str) -> str | None:
    """The task the first mark of the hook's context `context` names: its slug, the empty text
    for the mark of a session with no task, and None for a context with no mark."""
    for line in context.splitlines():
        said = line.strip()
        if said == NO_TASK:
            return ""
        slug = said.removeprefix(TASK)
        if slug != said and where.slug_of({"LEM_TASK": slug}) == slug:
            return slug
    return None
