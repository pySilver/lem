"""A task's shape that runs in the owner's own session, where he typed `/lem new` and answered
`here` (`docs/plans/2026-12-11-shape-here-or-new-session.md`, tasks 1 and 4).

While the shape runs, Lem's wake goes to the pane his shape runs in, the hooks of that pane find
the task and those of his other pane do not; when he closes his session, the task has no session
and the board's click opens one (criterion 5). The board server's wait for the plan limit wakes
that pane too, and never his session once the shape let it go. The here open is on record as the
raw lines `lem session open SLUG --why here` writes (`here_world.shaped`).
"""

import json
from datetime import timedelta
from typing import TYPE_CHECKING

import msgspec
import pytest

from fakes.records import MOMENT
from lem.adapters import seat_process
from lem.adapters.seat_command import Access
from lem.addons.inbox.live import session_of
from lem.app.sessions import acts, identity, limit_step, listing, log, waking
from lem.board.acts import going
from lem.hooks import here as here_hook
from lem.hooks import session as session_hook
from lem.model.owner import limit_record
from lem.model.owner.looks import Look, Session
from lem.ports.harness import Limit, Signs, Transcript
from lem.store import tasks
from unit.sessions.harness import SigningHarness
from unit.sessions.here_world import (
    CLAUDE,
    GONE,
    SHELL,
    SLUG,
    TALK,
    WOKEN,
    Panes,
    framed,
    hook_task,
    shaped,
    workspace,
)
from unit.sessions.terminal import CALLER, LookingTerminal
from unit.sessions.world import made

if TYPE_CHECKING:
    from collections.abc import Mapping
    from datetime import datetime
    from pathlib import Path

    from lem.ports.terminal import Side

# The 429 his Claude Code met in his session, and the transcript of that session.
LIMITED = MOMENT + timedelta(minutes=30)
TRANSCRIPT = "/claude/projects/-work/talk-1.jsonl"


@pytest.mark.parametrize(
    "panes",
    [Panes(shape="right", other=SHELL), Panes(shape="left", other=CLAUDE)],
    ids=["a-shape-in-the-right-pane", "a-chat-of-his-in-the-other-pane"],
)
def test_a_here_shape_takes_wakes_and_hooks_in_its_own_pane_and_a_closed_one_reopens(
    tmp_path: Path, panes: Panes
) -> None:
    """Criterion 5: Lem's wake reaches the pane the shape runs in and opens no session; a hook
    of that pane finds the task, one of his other pane none; when he closes his session, `lem
    session list` gives it as gone and the board's click opens a new session in the shape."""
    here = workspace(tmp_path, panes)
    made(here, SLUG, status="shaping")
    shaped(here, SLUG, panes.shape)
    terminal = here.ports.terminal
    assert isinstance(terminal, LookingTerminal)
    woken = waking.wake(here, SLUG, "owner", None, WOKEN)
    assert (woken.woke, woken.session) == (True, CALLER.id)
    assert terminal.sent == [(CALLER.id, f"lem: {SLUG} owner", panes.shape)]
    assert terminal.openings == []
    other: Side = "left" if panes.shape == "right" else "right"
    assert hook_task(here, panes.shape) == str(here.folder(SLUG).resolve())
    assert hook_task(here, other) is None
    del terminal.panes[CALLER.id]
    entries = {one.task: one for one in listing.list_sessions(here, GONE)}
    assert entries[SLUG].live is False
    going.gone_to(here, SLUG, "local", GONE)
    assert len(terminal.openings) == 1
    newest = log.newest_open(log.read(here.folder(SLUG)))
    assert newest is not None
    assert (newest.why, newest.phase) == ("dead", "shape")
    assert not log.same(newest.session, CALLER.id)


@pytest.mark.parametrize(
    ("panes", "closed", "sent"),
    [
        (
            Panes(shape="right", other=SHELL),
            None,
            [(CALLER.id, f"lem: {SLUG} limit", "right")],
        ),
        (Panes(shape="left", other=SHELL), "ended", []),
    ],
    ids=["a-shape-in-the-right-pane", "his-own-work-after-the-shape-let-it-go"],
)
def test_the_plan_limit_wait_wakes_a_here_shape_in_its_pane_and_never_a_session_it_let_go(
    tmp_path: Path, panes: Panes, closed: str | None, sent: list[tuple[str, str, Side]]
) -> None:
    """The board server's wait for the plan limit sends its line to the pane a here shape runs
    in, with a `tried` act in the task's acts (criterion 5); once the shape let his session go
    (a close of it, why `closed`, on record), his own work there that meets the limit gets no
    line and leaves no act of the task."""
    harness = SigningHarness(
        by_task={SLUG: (Transcript(path=TRANSCRIPT, claude=TALK),)},
        signs_of={
            TRANSCRIPT: Signs(
                sign=LIMITED, turn="ended", ended=LIMITED, limit=Limit(at=LIMITED)
            )
        },
    )
    here = workspace(tmp_path, panes, harness)
    made(here, SLUG, status="shaping")
    shaped(here, SLUG, panes.shape)
    folder = here.folder(SLUG)
    if closed is not None:
        close = {"kind": "close", "at": WOKEN, "session": CALLER.id, "why": closed}
        framed(folder / "session-acts.jsonl", close)
    assert here.home is not None
    said: list[str] = []
    limit_step.stepped(
        limit_step.Ground(
            home=here.home,
            heres=(here,),
            kept=frozenset(),
            claude=tmp_path / "claude",
            now=LIMITED + limit_record.EVERY,
            say=said.append,
        )
    )
    terminal = here.ports.terminal
    assert isinstance(terminal, LookingTerminal)
    assert terminal.sent == sent
    tried = [act for act in log.read(folder) if isinstance(act, acts.Tried)]
    assert len(tried) == len(sent)


# The stable token agterm gives the pane of his shape (`AGTERM_PANE_ID`), and that of a pane he
# opened later in the same session.
SHAPE_PANE = "7F3A9C2E-0B1D-4E8F-9A6C-5D2B1E0F4A37"
NEW_PANE = "2C9E4B71-5A3D-4F60-8B1E-9D7A0C3F6E25"


def test_a_hook_finds_the_here_task_by_the_token_of_the_shapes_pane(
    tmp_path: Path,
) -> None:
    """`docs/plans/2026-12-17-codex-here-interview.md`, task 2: when the here open names the
    token of the shape's pane, a hook matches its pane by `AGTERM_PANE_ID`. A thread started in
    a new pane on the shape's side, after agterm moved the shape's terminal, finds no task, so
    its start hook puts no line of the task on record; the shape's own thread finds the task on
    either side; a hook with no token in its environment matches by the side, as before."""
    here = workspace(tmp_path, Panes(shape="left", other=SHELL))
    made(here, SLUG, status="shaping")
    opened = {
        "kind": "open",
        "at": MOMENT,
        "session": CALLER.id,
        "name": CALLER.name,
        "phase": "shape",
        "why": "here",
        "workspace": CALLER.workspace,
        "pane": "left",
        "pane_id": SHAPE_PANE,
    }
    framed(here.folder(SLUG) / "session-acts.jsonl", opened)
    hooks: dict[str, tuple[Side, str | None]] = {
        "a new pane on the shape's side": ("left", NEW_PANE),
        "the shape's pane where it opened": ("left", SHAPE_PANE),
        "the shape's pane on the other side": ("right", SHAPE_PANE),
        "a hook with no token on the shape's side": ("left", None),
    }
    found: dict[str, str | None] = {}
    for name, (side, token) in hooks.items():
        environ = {"AGTERM_SESSION_ID": CALLER.id, "AGTERM_PANE": side}
        if token is not None:
            environ["AGTERM_PANE_ID"] = token
        found[name] = here_hook.slug_in(str(here.where.checkout), environ)
    assert found == {
        "a new pane on the shape's side": None,
        "the shape's pane where it opened": SLUG,
        "the shape's pane on the other side": SLUG,
        "a hook with no token on the shape's side": SLUG,
    }


# His Codex CLI thread of the here shape, a thread of the same pane before its open, and the
# thread that a fork of it started.
THREAD = "019b2c4d-7e10-7a3f-9c21-00000000beef"
EARLIER = "019b2c4d-7e10-7a3f-9c21-00000000cafe"
FORKED = "019b2c4d-7e10-7a3f-9c21-00000000f00d"
# A reviewer that the review tool started under the task in the session's agterm session, the
# Claude Code session a `clear` and a `resume` of the task's session start, and the agterm
# session and Claude Code session of a fresh session after a hand-over.
REVIEWER = "019b2c4d-7e10-7a3f-9c21-00000000d00d"
CLEARED = "talk-2"
RESUMED = "talk-0"
NEXT = "S-NEXT"
FRESH = "talk-3"
# The Claude Code session of agterm's re-run of the task's launch line in its pane, and a Codex
# worker that a seat started under the task there.
RERUN = "talk-4"
WORKER = "019b2c4d-7e10-7a3f-9c21-00000000b0b0"


def minutes(count: float) -> datetime:
    """The moment `count` minutes after the first open."""
    return MOMENT + timedelta(minutes=count)


def hooked(
    at: datetime, source: str, session: str, environ: Mapping[str, str]
) -> dict[str, object]:
    """The line of `sessions.jsonl` that the `session-start` hook writes at `at` in the agterm
    session `S-MINE` for an agent whose environment is `environ`."""
    found: dict[str, object] = {
        "session_id": session,
        "transcript_path": f"/t/{session}",
        "source": source,
    }
    agent = {**environ, "AGTERM_SESSION_ID": CALLER.id}
    encoded = session_hook.framed(found, f"/s/tasks/{SLUG}", agent)
    assert encoded is not None
    return {**json.loads(encoded), "at": at}


def session_line(
    at: datetime, source: str, session: str, agent: str, pane: str = CALLER.id
) -> dict[str, object]:
    """A line of `sessions.jsonl` of the agterm session `pane`, `S-MINE` unless named, as the
    hook or the here open writes it."""
    return {
        "v": 1,
        "at": at,
        "source": source,
        "claude": session,
        "transcript": f"/{agent}/sessions/{session}.jsonl",
        "pane": pane,
        "task": SLUG,
        "agent": agent,
    }


def open_act(at: datetime, session: str, why: str) -> dict[str, object]:
    """An open of the agterm session `session` in `session-acts.jsonl`, as Lem writes it."""
    return {
        "kind": "open",
        "at": at,
        "session": session,
        "name": CALLER.name,
        "phase": "shape",
        "why": why,
        "workspace": CALLER.workspace,
        "pane": "left",
    }


@pytest.mark.parametrize(
    ("opens", "lines", "listed"),
    [
        pytest.param(
            [open_act(MOMENT, CALLER.id, "here")],
            [session_line(MOMENT, "startup", THREAD, "codex")],
            ("codex", THREAD),
            id="a-here-open-from-a-codex-thread",
        ),
        pytest.param(
            [open_act(MOMENT, CALLER.id, "new")],
            [session_line(MOMENT, "startup", TALK, "claude")],
            ("claude", TALK),
            id="a-session-lem-launched-on-claude-code",
        ),
        pytest.param(
            [open_act(MOMENT, CALLER.id, "here")],
            [
                session_line(minutes(-5), "startup", EARLIER, "codex"),
                session_line(MOMENT, "startup", THREAD, "codex"),
                session_line(WOKEN, "fork", FORKED, "codex"),
            ],
            ("codex", THREAD),
            id="an-older-line-and-a-newer-fork-of-the-same-pane",
        ),
        pytest.param(
            [open_act(MOMENT, CALLER.id, "new")],
            [
                session_line(MOMENT, "startup", TALK, "claude"),
                session_line(minutes(1), "startup", REVIEWER, "claude"),
                session_line(minutes(2), "compact", REVIEWER, "claude"),
            ],
            ("claude", TALK),
            id="a-claude-code-reviewer-starts-and-compacts-after-the-session",
        ),
        pytest.param(
            [open_act(MOMENT, CALLER.id, "new")],
            [
                session_line(MOMENT, "startup", TALK, "claude"),
                session_line(minutes(1), "startup", REVIEWER, "codex"),
                session_line(minutes(2), "compact", REVIEWER, "codex"),
            ],
            ("claude", TALK),
            id="a-codex-reviewer-starts-and-compacts-after-the-session",
        ),
        pytest.param(
            [open_act(MOMENT, CALLER.id, "new")],
            [
                session_line(MOMENT, "startup", TALK, "claude"),
                session_line(minutes(1), "startup", REVIEWER, "codex"),
                session_line(minutes(2), "compact", TALK, "claude"),
                session_line(minutes(3), "compact", REVIEWER, "codex"),
            ],
            ("claude", TALK),
            id="the-sessions-own-compact-between-a-reviewers-lines",
        ),
        pytest.param(
            [open_act(MOMENT, CALLER.id, "new")],
            [
                session_line(MOMENT, "startup", TALK, "claude"),
                session_line(minutes(1), "clear", CLEARED, "claude"),
                session_line(minutes(2), "startup", REVIEWER, "codex"),
            ],
            ("claude", CLEARED),
            id="a-clear-of-the-session-before-a-reviewer",
        ),
        pytest.param(
            [open_act(MOMENT, CALLER.id, "new")],
            [
                session_line(MOMENT, "startup", TALK, "claude"),
                session_line(minutes(1), "startup", REVIEWER, "codex"),
                session_line(minutes(2), "resume", RESUMED, "claude"),
                session_line(minutes(3), "compact", REVIEWER, "codex"),
            ],
            ("claude", RESUMED),
            id="a-resume-of-the-session-between-a-reviewers-lines",
        ),
        pytest.param(
            [
                open_act(MOMENT, CALLER.id, "new"),
                open_act(minutes(5), NEXT, "handoff"),
            ],
            [
                session_line(MOMENT, "startup", TALK, "claude"),
                session_line(minutes(2), "startup", REVIEWER, "codex"),
                session_line(minutes(3), "compact", TALK, "claude"),
                session_line(minutes(5.5), "compact", TALK, "claude"),
                session_line(minutes(6), "startup", FRESH, "claude", NEXT),
                session_line(minutes(7), "compact", REVIEWER, "codex"),
            ],
            ("claude", FRESH),
            id="a-fresh-session-after-a-hand-over-with-the-old-panes-lines",
        ),
        pytest.param(
            [open_act(MOMENT, CALLER.id, "new")],
            [
                hooked(MOMENT, "startup", TALK, {}),
                hooked(minutes(1), "startup", REVIEWER, {"LEM_REVIEW": "1"}),
                hooked(minutes(2), "compact", REVIEWER, {"LEM_REVIEW": "1"}),
                hooked(minutes(3), "startup", RERUN, {}),
                hooked(
                    minutes(4),
                    "startup",
                    WORKER,
                    seat_process.environment("codex", SLUG, Access()),
                ),
            ],
            ("claude", RERUN),
            id="agterms-re-run-of-the-launch-line-between-a-reviewer-and-a-worker",
        ),
    ],
)
def test_lem_session_list_names_the_agent_and_the_id_the_owners_inbox_reply_reaches(
    tmp_path: Path,
    opens: list[dict[str, object]],
    lines: list[dict[str, object]],
    listed: tuple[str, str],
) -> None:
    """`lem session list SLUG` (`harness`, `agent_session`) and the recipient of the server's
    questions (`live.session_of`) name the task's own session, which the owner's Inbox reply
    reaches: the first line in the open's agterm session at or after it, then its own
    compactions, clears and resumes; never a reviewer under the task, never a fork, never the
    old session after a hand-over."""
    here = workspace(tmp_path, Panes(shape="left", other=SHELL))
    made(here, SLUG, status="shaping")
    folder = here.folder(SLUG)
    for line in lines:
        framed(folder / "sessions.jsonl", line)
    for opened in opens:
        framed(folder / "session-acts.jsonl", opened)
    (entry,) = listing.task_session(here, SLUG, WOKEN)
    found = msgspec.to_builtins(entry)
    assert (found.get("harness"), found.get("agent_session")) == listed
    look = Look(
        record=tasks.read(here.where.state, SLUG),
        session=Session(live=True, since=MOMENT),
    )
    assert session_of(here, look) == identity.named(*listed)
