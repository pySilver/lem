"""The retro's line of builder decisions reaches the owner's Inbox, also from a retro that holds
no proposal, and its told file reads in the release before (the plan of 2026-12-11, criterion 4).

The record is written by the app's own add (`adding.added`), as `lem proposals add` writes it.
The readers of a told file that the release before has, `told_files.numbers_in` and
`told_sends.told_numbers`, are unchanged since `v0.4.29`.
"""

import datetime as dt
from pathlib import Path

from fakes.plannotator import FakePlannotator
from lem.addons.proposals import adding, telling, told_files, told_sends
from lem.addons.proposals.given import RunGiven

RETRO = dt.date(2026, 12, 11)
RAN = dt.datetime(2026, 12, 11, 6, 0, tzinfo=dt.UTC)
SENT = dt.datetime(2026, 12, 11, 6, 30, tzinfo=dt.UTC)
LINE = "builder decisions the plan did not take: 3 in 1 tasks (gift-note-in-export 3)"


def retro_with_no_proposal(state: Path) -> None:
    """The retro of 2026-12-11: one run that proposes nothing, its read ending with the line."""
    read = f"the tasks since the last retro: gift-note-in-export\n{LINE}"
    adding.added(state, "retro", RETRO, RunGiven(read=read, proposals=()), RAN)


def test_a_retro_with_no_proposal_sends_its_line_in_a_told_file_the_release_before_reads(
    tmp_path: Path,
) -> None:
    state = tmp_path / "state"
    state.mkdir()
    retro_with_no_proposal(state)
    inbox = FakePlannotator()

    told = telling.told(inbox, tmp_path / "shop", state, SENT)

    assert len(inbox.messages) == 1, told.held
    _, message = inbox.messages[0]
    assert LINE in message.body
    path = Path(told.sent[0].path)
    assert told_files.numbers_in(path.read_text(encoding="utf-8")) == ()
    sends = told_sends.sends_of(state)["retro", RETRO]
    assert told_sends.told_numbers(sends) == set()
