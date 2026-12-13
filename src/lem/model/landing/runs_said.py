"""The lines of the pull request's text on where its checks ran, each only while its case holds:
the base of the checks when origin's base moved since; a rebase after the owner's approval and
the checks that ran again; and each red run since his approval with the commits after it, which
the text calls "the commits after the red run" and never the fix alone, since a later review
fix or a rebased commit can fall in that range too (`propose_runs.py`).

A red run's line says its result and its tip, the reason of a refusal and each failed command
with its exit (`checks_result.ended`), and under it the last line of each failed command whole in
a closed fold (`checks_fold.py`; `docs/plans/2026-12-13-each-tab-opens-with-an-overview.md`,
criteria 5 and 9). It is the one line of a red run that reaches a body on GitHub: no body is
written while the newest run is red or refused (`checks.holds` before `propose.holds` in
`phases.PREPARING`)."""

from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.model.landing import checks_fold, checks_result, merge_approval_given
from lem.model.landing.propose_runs import SHORT, red_ends

if TYPE_CHECKING:
    from lem.model.landing.propose_runs import AfterRed, Runs
    from lem.records.journal.landing import CheckEnd
    from lem.records.record import Record

APPROVED = "After the owner's approval"
UNKNOWN = "Git does not know the red run's tip, so no commit after it is named."
NO_TIP = "a tip Lem did not keep"
# What a run since the owner's approval did, by its outcome.
DID = MappingProxyType(
    {
        "passed": "the checks passed",
        "red": "the checks were red",
        "refused": "the checks refused the change",
        "stopped": "the checks were stopped",
    }
)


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


def said_of(red: checks_result.RunResult) -> str:
    """A run since the owner's approval in one sentence: what the checks did on its tip, then
    the reason of a refusal and each failed command with its exit. The run's own line for the
    owner is not quoted: it speaks to him in the second person and names the next step of that
    moment."""
    tip = red.tip[:SHORT] if red.tip else NO_TIP
    reason = (red.reason or "").rstrip(".")
    did = DID[red.outcome]
    head = f"{APPROVED}, {did} on {tip}"
    said = checks_fold.sentence(head, (reason, checks_fold.failures(red.failed)))
    return f"{said}."


def folds_of(red: checks_result.RunResult) -> tuple[str, ...]:
    """The last line of each failed command of `red`, each whole in a closed fold."""
    return checks_fold.folds(red.failed)


def red_words(end: CheckEnd) -> str:
    """A red run: its sentence (`said_of`), then the fold of each failed command's last
    line."""
    red = checks_result.ended(end)
    return "\n".join((said_of(red), *folds_of(red)))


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
    """One red run since the owner's approval and the commits after it, then the fold of each
    failed command's last line."""
    red = checks_result.ended(end)
    after = after_words(runs.of(end.tip))
    said = " ".join((said_of(red), after))
    return "\n".join((said, *folds_of(red)))


def lines(record: Record, runs: Runs) -> tuple[str, ...]:
    """Each line whose case holds, in the order the owner reads them."""
    head = (ran_on(record, runs), rebased(record, runs))
    red = (red_line(end, runs) for end in red_ends(record))
    return (*filter(None, head), *red)
