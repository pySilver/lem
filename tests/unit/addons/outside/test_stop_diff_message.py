"""The change the owner answers, in the review's stop's Inbox message
(`docs/plans/2026-12-10-stop-merge-answer-merges-once.md`, task 3): under the reasons, the
message names the commit round 3 reviewed and attaches its diff from the task's folder, whose
line turns into a `Missing:` line when the Inbox refuses the file, and the question still goes.
"""

from typing import TYPE_CHECKING

from fakes.forge import LocalForge
from lem.addons.inbox import refused
from lem.app.landing import stop_diff
from lem.app.sessions.here import Here
from lem.app.tasks import where
from unit.addons.outside.test_stop_reasons_message import (
    BOARD,
    OTHERS,
    QUESTION,
    STOPPED,
    sent,
)
from unit.landing.notes_in_order import stopped_alone
from unit.landing.test_review_stop import SLUG
from unit.landing.test_stop_merge import landed, ports_of

if TYPE_CHECKING:
    from pathlib import Path

    from lem.addons.inbox.records import Entry

REFUSAL = "validation_error: attachments[0]: the file changed while the Inbox read it"


def diffed(tmp_path: Path) -> tuple[Entry, str, str]:
    """The message the server prepares for the stop of export-notes-in-order, with the diff of
    round 3 that the record of that round wrote; the reviewed commit and the diff's path."""
    git, made = landed(tmp_path)
    record = stopped_alone(made.tip)
    called = Here(where=made.space, ports=ports_of(git, LocalForge(remote=git)))
    folder = called.folder(SLUG)
    worktree = where.worktree(made.space, SLUG)
    stop_diff.written(git, worktree, git.fetched["main"], folder, record)
    path = (folder / "stops" / "round-3.diff").resolve()
    return sent(called, record), made.tip, str(path)


def test_the_stop_names_the_commit_it_reviewed_and_attaches_its_diff(
    tmp_path: Path,
) -> None:
    entry, tip, path = diffed(tmp_path)

    assert entry.payload is not None
    assert entry.payload.body == (
        f"{QUESTION}\n\n{STOPPED}\n\n{OTHERS}\n\n"
        f"Round 3 reviewed commit {tip}: the change the owner answers.\n"
        "Attached: the diff of that commit against the base, `stops/round-3.diff`.\n\n"
        f"[Open the task on the board]({BOARD}/tasks/{SLUG})"
    )
    assert entry.payload.attachments == (path,)


def test_a_refused_diff_goes_as_missing_and_the_question_still_goes(
    tmp_path: Path,
) -> None:
    entry, tip, _ = diffed(tmp_path)

    again = refused.without(entry, REFUSAL)

    assert again is not None
    assert again.payload is not None
    assert again.payload.attachments == ()
    said = again.payload.body
    assert (
        f"Round 3 reviewed commit {tip}: the change the owner answers.\n"
        "Missing: the diff of that commit against the base, `stops/round-3.diff`, because "
        "the owner's Inbox refused it: the file changed while the Inbox read it.\n\n"
    ) in said
    assert said.startswith(f"{QUESTION}\n\n{STOPPED}\n\n{OTHERS}\n\n")
