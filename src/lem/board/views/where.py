"""Where the owner answers a row of what waits for him (`board_model.wait_say` on `main`, its
`where`): a session the task lacks or one that stopped, a merge review, the question of what
the owner's repair at the merge call should change, an answered task's choice in his Inbox, a
refused or conflicting merge; every other row is answered where the task says (`answer`).

Waits for you, the sidebar's hover, a task's header and its large card say the same words.
"""

import re
from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.app.sessions.guard_rule import ANSWER_SECONDS
from lem.board.views import merge_state, words
from lem.board.views.panel.answer import answer as answer_of
from lem.model.owner.merges import repair_key
from lem.model.owner.stalled import QUIET_SECONDS
from lem.records.landing.merge import MergeIntent

if TYPE_CHECKING:
    from lem.board.views.world import Seen
    from lem.model.owner.looks import Row, Rows, Session
    from lem.records.landing.merge import Refused
    from lem.records.record import Record

QUIET = QUIET_SECONDS // 60
ANSWERED = ANSWER_SECONDS // 60
OPEN = "Open the session from this row or the task’s header, at the Mac:"
# Where he answers a session the task lacks, by the task's status.
LACKS = MappingProxyType(
    {
        "dropped": (
            f"{OPEN} it gives a ticket what it is still owed, then removes the "
            "worktree; the branch keeps its commits."
        ),
        "landed": (
            f"{OPEN} it removes the worktree, and the branch when it holds nothing "
            "that was not merged, and updates the ticket."
        ),
    }
)
FRESH = f"{OPEN} a fresh agent reads the task’s state and goes on from there."
DEAF = (
    "A wake-up has waited in the task’s session for 10 minutes or more. "
    "Look at the session: its agent may wait for an answer, or run a long turn."
)
VERDICT = re.compile(r"^\s*Verdict:\s*(call|merge)\.\s*", re.IGNORECASE)
CONFLICT = (
    "Nothing to do now: the board’s server wakes the task’s session, which "
    "brings it onto the base, and then it waits for you again."
)
# Where he answers the question of what his repair at the merge call should change, which his
# Repair with no note left (`merges.repair_row`): its one place, the task's thread in his Inbox.
REPAIRING = "Answer the question of what to repair in the task’s thread in your Inbox."
# Where he answers an answered task's choice: its one place, the task's thread in his Inbox.
# A session that runs takes his own words too; one that is gone takes nothing, and the board's
# server keeps his pick (`asks.py`); one Lem cannot tell is named neither way.
PICK = "Pick an option in the task’s thread in your Inbox."
CHOICE = (
    "Pick an option, or write your answer, in the task’s thread in your Inbox. "
    "The task’s session takes your answer."
)
ENDED = (
    f"{PICK} The task’s session ended: Lem keeps your pick on the task and tells you in "
    "the thread how to start the work. Your pick starts no work by itself."
)
# The kinds of a session the task lacks or one that stopped.
SESSIONS = frozenset(("session", "stopped"))


def where(seen: Seen, row: Row) -> str:
    """Where the owner answers `row` of the task of `seen`. A landed task's cleanup that waits
    gives the record's own way on: the worktree, Lem's next try, and the command."""
    task = seen.record.task
    if row.kind in SESSIONS:
        return lacking(task.status, row)
    fixed = fixed_where(row, seen.session)
    if fixed is not None:
        return fixed
    if row.kind in {"review", "merge"}:
        return merge(seen, row)
    landing = seen.record.landing
    if row.kind == "blocked" and landing is not None and landing.unclean is not None:
        return landing.unclean.fix
    return answer_of(task, row.after)


def fixed_where(row: Row, session: Session | None) -> str | None:
    """Where he answers a row whose one place is the task's thread in his Inbox: the question
    of what his repair should change, or an answered task's choice, by its `session`; None for
    another row."""
    if row.key == repair_key(row.task):
        return REPAIRING
    return choice(session) if row.kind == "choice" else None


def choice(session: Session | None) -> str:
    """Where he answers an answered task's choice: with the words a session that runs takes, or
    that the session ended, or, when Lem cannot tell, only where he picks."""
    if session is None or session.gone is None:
        return PICK
    return ENDED if session.gone else CHOICE


def ended(rows: Rows, session: Session | None) -> bool:
    """Whether `rows` hold an answered task's choice whose `session` Lem knows is gone
    (`Session.gone`), whose words then say more than where he picks."""
    gone = session is not None and session.gone is True
    return gone and any(row.kind == "choice" for row in rows)


def fixed_of(rows: Rows, session: Session | None) -> str | None:
    """Where he answers `rows` but a session's when each has its one place in his Inbox's
    thread (`fixed_where`): those words; None when another row is among them, which the task's
    own words then answer."""
    others = [row for row in rows if row.kind not in SESSIONS]
    places = [fixed_where(row, session) for row in others]
    found = [place for place in places if place is not None]
    if not others or len(found) < len(others):
        return None
    return " ".join(dict.fromkeys(found))


def lacking(status: str, row: Row) -> str:
    """Where he answers a session the task lacks, or one the guard stopped."""
    if row.kind == "stopped":
        return stopped(row)
    return DEAF if row.deaf else LACKS.get(status, FRESH)


def stopped(row: Row) -> str:
    """Where he answers a session the guard stopped: a fresh one, opened here; or a due step
    of the session that did not start: the session itself."""
    if row.stalled:
        step = f"the step `{row.step}`" if row.step else "a step of its landing"
        return (
            f"The task’s session showed no sign of work for {QUIET} minutes while {step} "
            "was due. Look at the session from this row or the task’s header, at the Mac: "
            "tell it to go on."
        )
    if row.unread:
        return (
            "Lem cannot read whether the task’s session works. It sent the session "
            f"the status message after {QUIET} minutes with no event of the task, and "
            f"saw no event of the task in the {ANSWERED} minutes after it. Lem opens no "
            "second session by itself. Look at the task’s session in agterm first: it may "
            "still work. When it is gone or does no work, open the session from this row "
            "or the task’s header, at the Mac: a fresh agent reads the task’s state and "
            "goes on from there, and the old pane stays open in agterm."
        )
    if row.restarted:
        said = (
            f"The task’s session showed no sign of work for {QUIET} minutes, nor in "
            f"the {ANSWERED} minutes after Lem asked it for its status, and neither did "
            "the fresh session that took its place."
        )
    else:
        said = (
            f"The task’s session showed no sign of work in the {ANSWERED} minutes "
            "after Lem asked it for its status, and Lem opened no fresh session by "
            "itself, since the task already stopped once after its last work."
        )
    return (
        f"{said} {OPEN} a fresh agent reads the task’s state and goes on from there, "
        "and the old pane stays open in agterm."
    )


def why(row: Row) -> str:
    """The merge agent's one sentence of why it calls the owner, without the verdict the row
    says already (`board_model.review_why` on `main`)."""
    said = VERDICT.sub("", row.why or "").strip()
    said = words.capital(said or "the merge agent calls you")
    return said if said.endswith((".", "!", "?")) else f"{said}."


def merge(seen: Seen, row: Row) -> str:
    """Where he answers a merge review, or a merge: a refusal of the proposed tip, a
    conflict, or his merge."""
    record = seen.record
    if row.kind == "review":
        return f"The merge review is the first card of the task’s Overview. {why(row)}"
    pending = recovery(record)
    if pending is not None:
        return pending
    landing = record.landing
    proposed = landing.proposed if landing else None
    refused = landing.refused if landing else None
    if refused is not None and proposed is not None and refused.tip == proposed.tip:
        return refusal(refused)
    if row.conflict:
        return CONFLICT
    return answer_of(record.task)


def recovery(record: Record) -> str | None:
    """The owner's GitHub check while a merge call has no reply on record."""
    landing = record.landing
    if landing is None or not isinstance(merge_state.current(record), MergeIntent):
        return None
    pull = landing.pull
    named = f"[pull request #{pull.number}]({pull.url})" if pull else "the pull request"
    return (
        f"Check {named} on GitHub. The merge call has no reply on record. "
        "If the pull request is still open, tell the task’s session what GitHub shows."
    )


def refusal(refused: Refused) -> str:
    """Where he answers a merge Lem or GitHub refused: what it said, and what comes next."""
    line = refused.line or "nothing"
    if refused.source == "lem":
        return (
            f"Lem said: {line}. The board’s server woke the task’s session: it runs "
            "the steps the line names, or waits for you."
        )
    return (
        f"GitHub said: {line}. Act on GitHub, or ask the task’s session for a change."
    )
