"""The rows of the table test `sessions` for a task's session in another agterm window of this
Mac: `lem session list` and the board count it as live, the owner's Inbox reply wakes it once,
also in the right half of his own session after a swap, and a window whose tree fails makes
every session unknown. A session Lem closed is not live when a window shows it again, and
Lem's close of a session in another window closes nothing. The rows of `Seen` give the three
states of a pane a look cannot place.

Each row binds the agterm adapter over the stand-in (`tests/contract/agterm_standin.py`) with
`AGTERM_WINDOW_ID="W1"`, the window of the command, and the stand-in's other open window W2 and
a window W9 that mirrors another Mac. A board's check of the sessions is the look the Inbox
look reads (`looking.looked_with`, `live.live_of`, `again_wakes.stepped`).
"""

import dataclasses
from datetime import timedelta
from functools import partial
from typing import TYPE_CHECKING

import msgspec
import pytest

from contract.agterm_standin import Standin, install
from fakes import sessions as on_record
from fakes.plannotator import FakePlannotator
from fakes.records import MOMENT
from lem.adapters import terminal_agterm
from lem.addons.inbox import again_wakes, replies
from lem.addons.inbox import records as server_records
from lem.addons.inbox.delivery import Delivery
from lem.addons.inbox.live import live_of
from lem.app.asks import put, recorded
from lem.app.owner import looking, merge_bases
from lem.app.sessions import closing, log, seen, waking
from lem.app.sessions.acts import HERE, Close, Open
from lem.app.sessions.listing import task_session
from lem.board.duties import wakes
from lem.board.duties.memory import Kept
from lem.kernel.errors import Refusal
from lem.ports.place import Place
from lem.ports.terminal import Pane
from lem.records.sessions import SessionLine
from lem.store import survey
from unit.asks import answered_take, world
from unit.board.duties.world import duty_of
from unit.sessions.world import here_of, made

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping
    from pathlib import Path

    from lem.app.sessions.here import Here
    from lem.model.owner.looks import Session

EXPORT = "export-notes"
LATER = MOMENT + timedelta(minutes=5)
AGENT = ["/usr/local/bin/claude"]
LINE = f"lem: {EXPORT} inbox"
# The Claude Code id of the task's new session, which did not ask the question.
LIVE = "c-live"
# The owner's own session in window W1, where the command runs.
MINE = {
    "id": "S-MINE",
    "name": "main",
    "workspace": "W-1",
    "window": "W1",
    "active": True,
}
# The task's session in window W2, its agent in the main pane.
TAKEN = {
    "id": "S-2",
    "name": EXPORT,
    "workspace": "W-2",
    "window": "W2",
    "active": False,
    "foreground": AGENT,
    "surfaces": [{"kind": "left", "paneID": "P-LEFT-2"}],
}
# The owner's own session in window W2, and the stable token of its half the task's agent
# started in.
HIS = "S-HIS"
SHAPE = "P-SHAPE"
# Lem's open of the task's session `S-2`, with no token: its agent runs in the main pane.
TAKEN_OPEN = Open(at=MOMENT, session="S-2", name=EXPORT, phase="shape", why="new")
# The here open of the task in the right half of `HIS`, which records that half's token.
SHAPED = Open(
    at=MOMENT,
    session=HIS,
    name="main",
    phase="shape",
    why=HERE,
    pane="right",
    pane_id=SHAPE,
)


def bound(tmp_path: Path, *nodes: Mapping[str, object]) -> tuple[Standin, Here]:
    """A workspace whose terminal is the agterm adapter over the stand-in, with the owner's
    session in W1 and `nodes`; the command runs in W1, beside W2 and the mirror W9."""
    here = here_of(tmp_path / "repo")
    standin = install(tmp_path / "agterm", [MINE, *nodes])
    standin.change(windows=["W1", "W2"], mirrors=["W9"])
    place = Place(
        checkout=standin.folder,
        home=standin.folder / "home",
        environ=standin.environ(AGTERM_WINDOW_ID="W1"),
    )
    ports = dataclasses.replace(here.ports, terminal=terminal_agterm.bind(place))
    return standin, dataclasses.replace(here, ports=ports)


def opened(here: Here, slug: str, act: Open, claude: str = LIVE) -> None:
    """The open `act` on the record of the task `slug`, and the hook's record of its Claude
    Code session `claude`."""
    log.append(here.folder(slug), act)
    line = SessionLine(
        at=act.at,
        source="startup",
        claude=claude,
        transcript="t",
        pane=act.session,
        task=slug,
    )
    on_record.append(here.folder(slug), line)


def asked(here: Here) -> FakePlannotator:
    """The task `EXPORT`, whose earlier session asked a question in its Inbox thread, and the
    owner's reply there: the fake Inbox."""
    checkout = here.where.checkout
    world.inbox_task(checkout, EXPORT)
    fake = FakePlannotator(session=world.SESSION)
    path = world.ask_file(checkout.parent / "session", world.LINE_ASK)
    sent = recorded.Asked(path=path, claude=world.SESSION)
    assert isinstance(put.put(checkout, EXPORT, sent, fake), put.Put)
    receipt = world.ask_of(checkout, EXPORT).receipt
    assert receipt is not None
    fake.owner_reply(receipt.thread_id, "B")
    return fake


def board_look(here: Here) -> looking.Looked:
    """The board's look at the workspace's tasks and their sessions at LATER."""
    state = here.where.state
    return looking.looked_with(here, LATER, survey.records(state), merge_bases.Bases())


def session_on_board(here: Here, slug: str = EXPORT) -> Session | None:
    """The session of the task `slug` as the board's look gives it."""
    found = board_look(here).looks
    return next(one.session for one in found if one.record.task.slug == slug)


def checked(here: Here, fake: FakePlannotator) -> list[str]:
    """One check of the board's server: its look, the live sessions a reply reaches, and the
    look of the Inbox with the server's wake; its problem lines."""
    shown = board_look(here)
    with answered_take.server(here.where.checkout) as service:
        delivery = Delivery(
            state=here.where.state,
            now=LATER,
            service=service,
            wake=partial(replies.wake, here, LATER),
            prepare=answered_take.no_prepare,
            saved=server_records.Record(),
        )
        live = live_of(here, shown)
        again_wakes.stepped(delivery, port=fake, looks=shown.looks, live=live)
    return delivery.problems


def lines_to(standin: Standin) -> list[tuple[str, str]]:
    """Each line sent to a pane's mailbox, with the pane its `--to` names."""
    sends = [call for call in standin.raw() if call[:2] == ["msg", "send"]]
    return [(call[2], call[call.index("--to") + 1]) for call in sends]


def none_opened(standin: Standin) -> None:
    """No session was opened in agterm."""
    assert [call for call in standin.calls() if call[:2] == ["session", "new"]] == []


def listed(here: Here) -> dict[str, object]:
    """`lem session list EXPORT` at LATER, as the command prints its entry."""
    (entry,) = task_session(here, EXPORT, LATER)
    return msgspec.to_builtins(entry)


def live_in_another_window(tmp_path: Path) -> None:
    """Criterion 1: the session runs in W2, not in the board's window W1. `lem session list`
    gives it as live, the board gives it the same session as in W1, and the mirror W9 of
    another Mac is never read."""
    standin, here = bound(tmp_path, TAKEN)
    made(here, EXPORT, status="building", lead="builder")
    opened(here, EXPORT, TAKEN_OPEN)
    entry = listed(here)
    assert (entry["live"], entry["agent"]) == (True, True)
    in_b = session_on_board(here)
    standin.change(sessions=[MINE, {**TAKEN, "window": "W1"}])
    in_a = session_on_board(here)
    assert in_a is not None
    assert (in_a.live, in_a.gone) == (True, False)
    assert in_b == in_a
    assert [call for call in standin.raw() if "W9" in call] == []


def reply_wakes_another_window_once(tmp_path: Path) -> None:
    """Criterion 2: a new session of the task took over in W2, and the owner replied to the
    question an earlier session asked. Two checks of the board send `lem: export-notes inbox`
    once, to that session, and open no session."""
    standin, here = bound(tmp_path, TAKEN)
    fake = asked(here)
    opened(here, EXPORT, TAKEN_OPEN)
    assert checked(here, fake) == []
    assert checked(here, fake) == []
    sent = lines_to(standin)
    assert [(line, to.split(":")[0]) for line, to in sent] == [(LINE, "S-2")]
    none_opened(standin)


def his_split(
    left: Mapping[str, object], right: Mapping[str, object]
) -> dict[str, object]:
    """The owner's own session `HIS` in W2, its halves `left` and `right`, each a surface
    with the program in it under `ground`."""
    node: dict[str, object] = {
        "id": HIS,
        "name": "main",
        "workspace": "W-2",
        "window": "W2",
        "active": False,
        "surfaces": [
            {"kind": "left", "paneID": left["pane"]},
            {"kind": "right", "paneID": right["pane"]},
        ],
    }
    if left["ground"]:
        node["foreground"] = left["ground"]
    if right["ground"]:
        node["splitForeground"] = right["ground"]
    return node


def shaped_in(
    tmp_path: Path, node: Mapping[str, object]
) -> tuple[Standin, Here, FakePlannotator]:
    """The task `EXPORT` shaped in the right half of the owner's session `node` by a here open
    that records the half's token `SHAPE`, with his reply to an earlier session's question."""
    standin, here = bound(tmp_path, node)
    fake = asked(here)
    opened(here, EXPORT, SHAPED)
    return standin, here, fake


def reached_once(standin: Standin, here: Here, fake: FakePlannotator) -> None:
    """The session counts as live in `lem session list` and on the board, and two checks
    send the reply's line once, to the pane that holds the token `SHAPE` now."""
    entry = listed(here)
    assert (entry["live"], entry["agent"]) == (True, True)
    on_board = session_on_board(here)
    assert on_board is not None
    assert (on_board.live, on_board.gone) == (True, False)
    assert checked(here, fake) == []
    assert checked(here, fake) == []
    assert lines_to(standin) == [(LINE, f"{HIS}:{SHAPE}")]
    none_opened(standin)


def right_pane_in_another_window(tmp_path: Path) -> None:
    """Criterion 3: the task's agent runs in the right half of the owner's session in W2,
    beside his shell."""
    node = his_split({"pane": "P-MAIN", "ground": []}, {"pane": SHAPE, "ground": AGENT})
    reached_once(*shaped_in(tmp_path, node))


def right_pane_swapped_in_another_window(tmp_path: Path) -> None:
    """Criterion 3: agterm moved the token `SHAPE` from the right half to the left before the
    look, with the agent in it, and a shell in the right half now."""
    node = his_split({"pane": SHAPE, "ground": AGENT}, {"pane": "P-MAIN", "ground": []})
    reached_once(*shaped_in(tmp_path, node))


def right_pane_ended_in_another_window(tmp_path: Path) -> None:
    """Criterion 3: the task's agent in the right half quit long ago, and the owner's own agent
    runs in the left half. The session is listed with no agent and counts as gone, and no
    line goes to it."""
    node = his_split({"pane": "P-MAIN", "ground": AGENT}, {"pane": SHAPE, "ground": []})
    standin, here, fake = shaped_in(tmp_path, node)
    on_board = session_on_board(here)
    assert on_board is not None
    assert (on_board.live, on_board.gone) == (False, True)
    assert checked(here, fake) == []
    assert lines_to(standin) == []
    entry = listed(here)
    assert (entry["live"], entry["agent"]) == (True, False)
    assert entry["counted_live"] is False


def unplaced_in_another_window(tmp_path: Path) -> None:
    """Criterion 3: the owner's session in W2 is listed, and none of its panes holds the token
    of the here open that carries the task: the read cannot place the agent, so the board
    gives the task no session facts, and offers no open beside a session that may be live."""
    node = his_split(
        {"pane": "P-MAIN", "ground": []}, {"pane": "P-OTHER", "ground": AGENT}
    )
    _, here, _ = shaped_in(tmp_path, node)
    assert listed(here)["unplaced"] is True
    assert session_on_board(here) is None


def window_tree_fails(tmp_path: Path) -> None:
    """Criterion 4: the tree of W2, which holds the task's session, fails while W1 answers.
    The board says that it could not check the sessions, the task is no task with no session,
    and no wake goes and no session opens; the next check, which reads, wakes it once."""
    standin, here = bound(tmp_path, TAKEN)
    fake = asked(here)
    opened(here, EXPORT, TAKEN_OPEN)
    standin.change(fail_window="W2")
    shown = board_look(here)
    assert shown.unknown is not None
    assert [one.session for one in shown.looks] == [None]
    duty = duty_of(here, LATER, Kept())
    assert wakes.known(duty) is False
    assert wakes.SESSIONS in duty.kept.problems
    checked(here, fake)
    with pytest.raises(Refusal):
        waking.sent(here, EXPORT, waking.Aim(why="status"), LATER)
    assert lines_to(standin) == []
    none_opened(standin)
    standin.change(fail_window=None)
    assert checked(here, fake) == []
    assert [line for line, _ in lines_to(standin)] == [LINE]
    none_opened(standin)


def closed_shown_again(tmp_path: Path) -> None:
    """Criterion 4: Lem's close of the task's session is on record after its newest open, and
    agterm shows the session again, as its undoable close can, in W1 and then in W2: it is
    not live in `lem session list` or on the board, an Inbox wake does not reach it, and the
    owner's reply wakes it not and opens no session."""
    standin, here = bound(tmp_path, {**TAKEN, "window": "W1"})
    fake = asked(here)
    opened(here, EXPORT, TAKEN_OPEN)
    shut = Close(at=MOMENT + timedelta(minutes=1), session="S-2", why="ended")
    log.append(here.folder(EXPORT), shut)
    assert listed(here)["live"] is False
    on_board = session_on_board(here)
    assert on_board is not None
    assert on_board.live is False
    assert waking.sent(here, EXPORT, waking.Aim(why="inbox"), LATER).woke is False
    checked(here, fake)
    checked(here, fake)
    assert lines_to(standin) == []
    none_opened(standin)
    standin.change(sessions=[MINE, TAKEN])
    entry = listed(here)
    assert (entry["live"], entry["counted_live"]) == (False, False)


def no_pause(every: float) -> None:
    """The pause of a close that must not wait: the row fails when the close waits."""
    message = f"the close waited {every} s"
    raise AssertionError(message)


def close_in_another_window(tmp_path: Path) -> None:
    """Criterion 4: `lem session close` in W1 of the task's session, which runs in W2, closes
    nothing and puts no close on record: its outcome says it stays open, and the session is
    still live."""
    standin, here = bound(tmp_path, TAKEN)
    made(here, EXPORT, status="building", lead="builder")
    opened(here, EXPORT, TAKEN_OPEN)
    asked_for = closing.Closing(slug=EXPORT, why="owner", every=0.0)
    outcome = closing.close_session(here, asked_for, no_pause, lambda: LATER)
    assert (outcome.closed, outcome.kept) == (False, True)
    closes = [call for call in standin.calls() if call[:2] == ["session", "close"]]
    assert closes == []
    found = log.read(here.folder(EXPORT))
    assert [act for act in found if isinstance(act, Close)] == []
    assert listed(here)["counted_live"] is True


def look_at(tmp_path: Path, node: Mapping[str, object]) -> seen.Seen:
    """The look of the sessions over the stand-in with the session `node` beside the
    owner's."""
    return seen.look(bound(tmp_path, node)[1])


def unknown(found: object) -> bool:
    """Whether `carries` gave the third state: neither a pane (live) nor None (gone)."""
    return found is not None and not isinstance(found, Pane)


def token_lost(tmp_path: Path) -> None:
    """Rule 2: the session is listed and drawn in W1, and none of its panes holds the token
    the open names: the look cannot place the agent, so neither side is its pane, and the
    session is unknown, not live and not gone."""
    node = {
        **his_split(
            {"pane": "P-MAIN", "ground": []}, {"pane": "P-OTHER", "ground": AGENT}
        ),
        "window": "W1",
    }
    shown = look_at(tmp_path, node)
    assert shown.side(SHAPED) not in {"left", "right"}
    assert unknown(shown.carries(SHAPED, LATER))


def right_with_no_token(tmp_path: Path) -> None:
    """Rule 2: an open of the right half that records no token, of a session in W1 with an
    agent in its right half: the look cannot tell that half is the open's, so it is unknown."""
    node = {
        **his_split(
            {"pane": "P-MAIN", "ground": []}, {"pane": "P-OTHER", "ground": AGENT}
        ),
        "window": "W1",
    }
    act = Open(
        at=MOMENT, session=HIS, name="main", phase="shape", why=HERE, pane="right"
    )
    assert unknown(look_at(tmp_path, node).carries(act, LATER))


def not_drawn_yet(tmp_path: Path) -> None:
    """Rule 2: the task's session in W2 is listed and agterm has not drawn its main pane yet,
    long after its open: it is live."""
    node = {
        "id": "S-2",
        "name": EXPORT,
        "workspace": "W-2",
        "window": "W2",
        "active": False,
        "realized": False,
        "surfaces": [{"kind": "left"}],
    }
    shown = look_at(tmp_path, node)
    assert shown.side(TAKEN_OPEN) == "left"
    assert isinstance(shown.carries(TAKEN_OPEN, LATER), Pane)


ROWS: dict[str, Callable[[Path], None]] = {
    "live-in-another-window": live_in_another_window,
    "reply-wakes-another-window-once": reply_wakes_another_window_once,
    "right-pane-in-another-window": right_pane_in_another_window,
    "right-pane-swapped-in-another-window": right_pane_swapped_in_another_window,
    "right-pane-ended-in-another-window": right_pane_ended_in_another_window,
    "unplaced-in-another-window": unplaced_in_another_window,
    "window-tree-fails": window_tree_fails,
    "closed-shown-again": closed_shown_again,
    "close-in-another-window": close_in_another_window,
    "seen-token-lost": token_lost,
    "seen-right-with-no-token": right_with_no_token,
    "seen-not-drawn-yet": not_drawn_yet,
}
