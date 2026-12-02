"""The lines of the pull request's text on where its checks ran, each only while its case holds:
the base of the checks when origin's base moved since; a rebase after the owner's approval and
the checks that ran again; and each red run since his approval with the commits after it, which
the text calls "the commits after the red run" and never the fix alone, since a later review
fix or a rebased commit can fall in that range too (`propose_runs.py`)."""

from typing import TYPE_CHECKING

from lem.model.landing import merge_approval_given
from lem.model.landing.propose_runs import SHORT, red_ends

if TYPE_CHECKING:
    from lem.model.landing.propose_runs import AfterRed, Runs
    from lem.records.journal.landing import CheckEnd
    from lem.records.record import Record

APPROVED = "After the owner's approval"
UNKNOWN = "Git does not know the red run's tip, so no commit after it is named."


def ran_on(record: Record, runs: Runs) -> str | None:
    """The base the checks ran on, when origin's base is another commit as the text is
    written."""
    checked = record.landing.checked if record.landing else None
    if checked is None or runs.origin is None or checked.base == runs.origin:
        return None
    name = f"`{runs.base}`"
    ran = checked.base[:SHORT]
    now = runs.origin[:SHORT]
    return f"The checks ran on {name} at {ran}; {name} is at {now} now."


def rebased(record: Record, runs: Runs) -> str | None:
    """The rebase after the owner's approval that stands, and the run of the checks after
    it."""
    landing = record.landing
    if landing is None:
        return None
    standing = merge_approval_given.given(landing)
    based, checked = landing.based, landing.checked
    if standing is None or based is None or checked is None:
        return None
    if based.at <= standing.at or checked.at < based.at:
        return None
    onto = based.base[:SHORT]
    return (
        f"{APPROVED}, the branch was rebased onto `{runs.base}` at {onto}, "
        "and its checks ran again."
    )


def failed_of(end: CheckEnd) -> str:
    """The commands of a run that failed, each with its last line when it printed one."""
    words: list[str] = []
    for command in end.commands:
        if not command.passed:
            name = f"`{command.name}`"
            words.append(f"{name} ({command.last})" if command.last else name)
    return ", ".join(words)


def red_words(end: CheckEnd) -> str:
    """A red run: its tip and the commands that failed with their last line, or a refusal of
    the change that named no command. The run's own line for the owner is not quoted: it
    speaks to him in the second person and names the next step of that moment."""
    tip = end.tip[:SHORT] if end.tip else "a tip Lem did not keep"
    failed = failed_of(end)
    if failed:
        return f"{APPROVED}, the checks were red on {tip}: {failed} failed."
    if end.outcome == "red":
        return f"{APPROVED}, the checks were red on {tip}."
    return f"{APPROVED}, the checks refused the change on {tip}."


def after_words(found: AfterRed | None) -> str:
    """The commits of the tip after a red run, by short sha and subject."""
    commits = found.commits if found else None
    if commits is None:
        return UNKNOWN
    if not commits:
        return "No commit came after the red run."
    listed = "; ".join(commit.line for commit in commits)
    return f"The commits after the red run: {listed}."


def red_line(end: CheckEnd, runs: Runs) -> str:
    """One red run since the owner's approval, and the commits after it."""
    found = runs.of(end.tip)
    return " ".join((red_words(end), after_words(found)))


def lines(record: Record, runs: Runs) -> tuple[str, ...]:
    """Each line whose case holds, in the order the owner reads them."""
    head = (ran_on(record, runs), rebased(record, runs))
    red = (red_line(end, runs) for end in red_ends(record))
    return (*filter(None, head), *red)
