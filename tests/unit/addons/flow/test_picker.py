"""`lem picker`: its rows, their words and their order, and the way to the task picked (`main`:
tests/lem-picker.sh and tests/unit/test_picker.py, `picker.py`). agterm is the fake terminal of
the ports, and the board's child command is recorded without opening it."""

import datetime as dt
import json
import os
import subprocess
import sys
from dataclasses import replace as replace_dataclass
from subprocess import CompletedProcess
from types import SimpleNamespace
from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from fakes.command import lem
from fakes.forge import LocalForge
from fakes.git import ModelGit
from fakes.ports import fake_ports
from fakes.records import MOMENT, record
from fakes.terminal import FakeTerminal
from lem.adapters import terminal_agterm
from lem.addons.picker import board, looks, picking, row, rows, sessions, words
from lem.app.sessions import acts, log
from lem.app.sessions.here import Here
from lem.cli.doctor.look import Look as DoctorLook
from lem.cli.doctor.picker import picker_row
from lem.kernel import clock
from lem.kernel.errors import Refusal
from lem.model.owner import waiting
from lem.ports.faults import Unanswered
from lem.ports.terminal import Pane, PickRow
from lem.records.holds import BreakerHold, OwnerHold, Parked
from lem.records.landing.record import Landing, Pull
from lem.records.task import Shape
from unit.owner.looked import look, proposed
from unit.task.spaces import SETTINGS, made, refusal, workspace
from unit.task.spaces import rows as printed

if TYPE_CHECKING:
    from pathlib import Path

    from lem.model.owner.looks import Look

NOW = MOMENT + dt.timedelta(hours=3)


def picked_rows(found: list[Look]) -> tuple[PickRow, ...]:
    records = looks.records_of(tuple(found))
    waits = waiting.rows(tuple(found), now=NOW)
    return rows.rows_of(records, waits, NOW)


def at(hours: float) -> dt.datetime:
    return MOMENT - dt.timedelta(hours=hours)


def test_each_row_is_the_ask_with_the_state_track_age_and_pull_request(
    tmp_path: Path,
) -> None:
    pull = Pull(number=44, url="https://github.com/o/r/pull/44", title="Gift note")
    landing = Landing(phase="open", pull=pull, proposed=proposed(green=False))
    shape = Shape(type="feat", why="a new note", track="small")
    found = [
        replace(
            look(
                "gift-note",
                ask="add a gift\nnote\tto orders",
                status="open",
                shape=shape,
            ),
            record=replace(
                record(
                    "gift-note",
                    ask="add a gift\nnote\tto orders",
                    status="open",
                    shape=shape,
                ),
                landing=landing,
            ),
        )
    ]
    picked = picked_rows(found)
    assert [(one.row_id, one.label, one.subtitle) for one in picked] == [
        (
            "gift-note",
            "add a gift note to orders",
            "Waits for the merge · fast track · 3h · #44 not green",
        ),
        (row.ALL, "All tasks", "the board of every task · 1 task"),
    ]
    assert tmp_path.is_dir()


def test_the_rows_come_in_the_order_a_developer_reads_them() -> None:
    found = [
        look("old-landed", status="landed", since=at(24 * 30)),
        look("queued-one", status="queued", since=at(1)),
        look("builds-one", status="building", since=at(2)),
        look("parked-one", status="building", hold=Parked(since=at(1))),
        look(
            "ask-criteria",
            status="shaping",
            hold=OwnerHold(on="criteria", line="read", since=at(3)),
        ),
        look("breaker-one", status="building", hold=BreakerHold(number=2, since=at(4))),
        look("new-landed", status="landed", since=at(1)),
    ]
    picked = picked_rows(found)
    assert [one.row_id for one in picked] == [
        "breaker-one",
        "ask-criteria",
        "builds-one",
        "queued-one",
        "parked-one",
        "new-landed",
        "old-landed",
        row.ALL,
    ]
    said = {one.row_id: one.subtitle for one in picked}
    assert said["breaker-one"].startswith("Stopped: breaker 2 waits for you")
    assert said["ask-criteria"].startswith("Waits for you: the acceptance criteria")
    assert said["parked-one"].startswith("Parked")
    assert said["old-landed"] == "Landed · 30d"


def test_with_25_ended_tasks_the_20_that_ended_last_have_a_row_the_newest_first() -> (
    None
):
    ended = [look(f"done-{n:02}", status="landed", since=at(n)) for n in range(25)]
    picked = picked_rows([*ended, look("still-going", status="building", since=at(99))])
    ids = [one.row_id for one in picked]
    assert ids[0] == "still-going"
    assert ids[1:-1] == [f"done-{n:02}" for n in range(20)]
    assert picked[-1].subtitle == "the board of every task · 26 tasks"


def test_an_investigation_is_its_own_state_until_a_lead_builds() -> None:
    shape = Shape(type="fix", why="a bug", track="full", then="investigation")
    investigates = record("why-crash", status="building", shape=shape).task
    assert words.state_words(investigates) == "Investigating"
    led = replace(investigates, lead="builder")
    assert words.state_words(led) == "Building"


def test_a_label_prints_and_a_long_one_ends_in_an_ellipsis() -> None:
    long_ask = record("long-one", ask="word " * 40).task
    assert len(words.label(long_ask)) == words.LABEL_WIDTH
    assert words.label(long_ask).endswith("…")
    blank = record("fix-the-login", ask="\x00\x07 ").task
    assert words.label(blank) == "Fix the login"
    assert [words.age(at(0) - dt.timedelta(seconds=s), MOMENT) for s in (30, 300)] == [
        "now",
        "5m",
    ]


def board_command(checkout: Path, *task: str) -> list[str]:
    """The command the picker must use to open the board."""
    return [
        sys.executable,
        "-B",
        "-P",
        "-s",
        "-m",
        "lem",
        "--repo",
        str(checkout),
        "board",
        "--follow",
        *task,
    ]


def here_of(tmp_path: Path, terminal: FakeTerminal) -> Here:
    where = workspace(tmp_path)
    made(where, "gift-note", ask="add a gift note")
    made(where, "fix-login", ask="fix the login", status="building")
    git = ModelGit(checkout=where.checkout)
    ports = fake_ports(git, LocalForge(remote=git), terminal=terminal)
    return Here(where=where, ports=ports)


@pytest.fixture
def opened(monkeypatch: pytest.MonkeyPatch) -> list[list[str]]:
    commands: list[list[str]] = []

    def run(command: list[str], **_options: object) -> CompletedProcess[str]:
        commands.append(command)
        return CompletedProcess(command, 0, "", "")

    monkeypatch.setattr(board, "subprocess", SimpleNamespace(run=run))
    return commands


def chosen(monkeypatch: pytest.MonkeyPatch, here: Here, row_id: str | None) -> None:
    monkeypatch.setattr(looks.session_here, "bound", lambda folder: here)
    terminal = here.ports.terminal
    assert isinstance(terminal, FakeTerminal)
    terminal.picked = row_id


@pytest.mark.parametrize(
    ("foreground", "age", "lives"),
    [(None, 90, True), ((), 30, True), ((), 90, False), (("claude",), 90, True)],
)
def test_a_pick_of_a_task_whose_session_lives_selects_that_session(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    opened: list[list[str]],
    foreground: tuple[str, ...] | None,
    age: int,
    *,
    lives: bool,
) -> None:
    terminal = FakeTerminal(
        panes={"s-7": Pane(id="s-7", name="fix-login")}, grounds={"s-7": foreground}
    )
    here = here_of(tmp_path, terminal)
    chosen(monkeypatch, here, "fix-login")
    log.append(
        here.folder("fix-login"),
        acts.Open(
            at=NOW - dt.timedelta(seconds=age),
            session="s-7",
            name="fix-login",
            phase="build",
            why="opened",
        ),
    )
    monkeypatch.setattr(clock, "now", lambda: NOW)
    went = picking.picked(tmp_path, NOW - dt.timedelta(seconds=80))
    assert went.picked == "fix-login"
    assert terminal.panes["s-7"].selected is lives
    if lives:
        assert (went.went, went.session, opened) == ("session", "s-7", [])
    else:
        assert (went.went, went.session, opened) == (
            "board",
            None,
            [board_command(here.where.checkout, "--task", "fix-login")],
        )


def test_a_pick_with_no_live_session_and_the_last_row_open_the_board(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, opened: list[list[str]]
) -> None:
    here = here_of(tmp_path, FakeTerminal())
    monkeypatch.setattr(sessions, "live_session", lambda *_: None)
    chosen(monkeypatch, here, "gift-note")
    assert picking.picked(tmp_path, NOW).went == "board"
    chosen(monkeypatch, here, row.ALL)
    assert picking.picked(tmp_path, NOW).picked == row.ALL
    assert opened == [
        board_command(here.where.checkout, "--task", "gift-note"),
        board_command(here.where.checkout),
    ]


def test_escape_opens_nothing_and_says_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, opened: list[list[str]]
) -> None:
    here = here_of(tmp_path, FakeTerminal())
    chosen(monkeypatch, here, None)
    assert picking.picked(tmp_path, NOW) == picking.Picked(picked=None)
    assert opened == []


@pytest.mark.parametrize(
    "said",
    ["not on the PATH: agterm's command line tool", "tree gave no answer in 30 s"],
    ids=["no agtermctl", "no answer in 30 s"],
)
def test_a_terminal_that_does_not_answer_is_a_refusal_with_its_line(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, opened: list[list[str]], said: str
) -> None:
    """agterm's words name the cause; the way on is a new start of the picker, and the install
    of agtermctl only where those words say it is not on the PATH."""

    class Deaf(FakeTerminal):
        def picker(self, rows: tuple[PickRow, ...], cwd: Path) -> str | None:
            raise Unanswered("agtermctl", said)

    here = here_of(tmp_path, Deaf())
    monkeypatch.setattr(looks.session_here, "bound", lambda folder: here)
    with pytest.raises(Refusal) as caught:
        picking.picked(tmp_path, NOW)
    assert caught.value.code == "terminal"
    assert caught.value.why == f"agterm did not answer: {said}"
    assert caught.value.fix.startswith(
        "the owner starts the picker again; when the words "
    )
    assert opened == []


def test_a_board_that_did_not_open_passes_on_its_own_refusal(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`lem board` refused with its own why and fix: the picker says both, and sends the owner
    to no check of the board server; with no refusal printed, its last line and a new pick."""
    printed = '{"ok": false, "refusal": {"code": "x", "why": "it said why", "fix": "do this"}}'
    runs = iter(
        (
            CompletedProcess([], 1, stdout=printed, stderr=""),
            CompletedProcess([], 3, stdout="", stderr="a fault\nits last line\n"),
        )
    )
    monkeypatch.setattr(
        board, "subprocess", SimpleNamespace(run=lambda *_args, **_kw: next(runs))
    )
    with pytest.raises(Refusal) as refused:
        board.opened(tmp_path, row.ALL)
    assert (refused.value.why, refused.value.fix) == ("it said why", "do this")
    with pytest.raises(Refusal) as faulted:
        board.opened(tmp_path, row.ALL)
    assert (faulted.value.why, faulted.value.fix) == ("its last line", board.AGAIN)


def test_a_folder_outside_lem_a_repository_with_no_task_and_its_rows(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("AGT_SESSION_PWD", raising=False)
    plain = tmp_path / "plain"
    plain.mkdir()
    assert refusal(lem("picker", "--list", cwd=plain))["code"] == "no-repository"
    where = workspace(tmp_path / "repo")
    empty = lem("picker", "--list", cwd=where.checkout)
    assert refusal(empty)["code"] == "no-task"
    assert empty.stderr == ""
    made(where, "gift-note", ask="add a gift note")
    listed = printed(lem("picker", "--list", cwd=where.checkout))
    assert [one["id"] for one in listed] == ["gift-note", row.ALL]
    assert listed[0]["label"] == "add a gift note"
    unset = tmp_path / "unset"
    (unset / ".git").mkdir(parents=True)
    (unset / ".lem").mkdir()
    assert refusal(lem("picker", "--list", cwd=unset))["code"] == "no-settings"


def test_the_picker_names_each_record_it_omitted(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("AGT_SESSION_PWD", raising=False)
    where = workspace(tmp_path)
    made(where, "gift-note", ask="add a gift note")
    made(where, "fix-export", ask="fix the export")
    made(where, "broken", ask="a broken one")
    damaged = where.state / "tasks/broken/task.json"
    damaged.write_text("{")

    ran = lem("picker", "--list", cwd=where.checkout)
    listed = printed(ran)
    assert [one["id"] for one in listed][-1] == row.ALL
    assert len(listed) == 3
    assert "1 record omitted" in listed[-1]["subtitle"]
    assert str(damaged) in ran.stderr

    for slug in ("gift-note", "fix-export"):
        (where.state / "tasks" / slug / "task.json").write_text("{")
    only = lem("picker", "--list", cwd=where.checkout)
    found = refusal(only)
    assert found["code"] == "unread-task-record"
    assert str(damaged) in found["why"]
    assert "restores" in found["fix"]


def chord(
    tmp_path: Path, checkout: Path, *, terminal_exits: int, cwd: Path | None = None
) -> subprocess.CompletedProcess[str]:
    """Run the generated keymap command as agterm does, with a stand-in terminal."""
    stand_in = tmp_path / "agtermctl"
    stand_in.write_text(
        '#!/bin/sh\n[ "$1" = pick ] || exit 99\ncat > "$PICK_ROWS"\n'
        'if [ "$PICK_EXIT" = 1 ]; then echo "terminal refused the picker" >&2; fi\n'
        'exit "$PICK_EXIT"\n'
    )
    stand_in.chmod(0o755)
    environ = {
        **os.environ,
        "PATH": f"{tmp_path}:/usr/bin:/bin",
        "PICK_ROWS": str(tmp_path / "rows.json"),
        "PICK_EXIT": str(terminal_exits),
        "AGT_SESSION_PWD": str(checkout),
        "AGT_SOCKET": str(tmp_path / "agterm.sock"),
        "AGT_SESSION_ID": "chord-session",
    }
    look = DoctorLook(environ=environ, home=tmp_path, folder=checkout, brews=())
    line = picker_row(look).line
    assert line is not None
    keymap, command = line.split(" --error-hud ", 1)
    assert keymap.startswith("command ")
    return subprocess.run(
        ["/bin/sh", "-c", command],
        cwd=cwd or checkout,
        env=environ,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        text=True,
        timeout=10,
        check=False,
    )


def test_the_generated_picker_chord_gives_refusals_to_the_hud(tmp_path: Path) -> None:
    checkout = workspace(tmp_path / "repo").checkout
    empty = chord(tmp_path, checkout, terminal_exits=2)
    assert empty.returncode == 1
    assert len(empty.stderr.splitlines()) == 1
    assert "there is no task yet" in empty.stderr
    assert "/lem and a request opens one" in empty.stderr
    assert not (tmp_path / "rows.json").exists()


def test_the_generated_picker_chord_opens_the_list_of_the_tasks(tmp_path: Path) -> None:
    where = workspace(tmp_path / "repo")
    other = workspace(tmp_path / "other")
    made(where, "gift-note", ask="add a gift note")
    made(other, "wrong-note", ask="edit a note in another checkout")
    escaped = chord(tmp_path, where.checkout, terminal_exits=2, cwd=other.checkout)
    assert (escaped.returncode, escaped.stderr) == (0, "")
    rows = json.loads((tmp_path / "rows.json").read_bytes())
    assert [one["id"] for one in rows] == ["gift-note", row.ALL]
    assert rows[0]["label"] == "add a gift note"

    refused = chord(tmp_path, where.checkout, terminal_exits=1)
    assert refused.returncode == 1
    assert len(refused.stderr.splitlines()) == 1
    assert "terminal refused the picker" in refused.stderr
    assert "lem picker --list prints the rows" in refused.stderr


def test_picker_list_prefers_the_explicit_repo_then_the_session_then_cwd(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    for name in ("explicit", "session", "working"):
        where = workspace(tmp_path / name)
        made(where, name, ask=f"work from {name}")
    cwd = tmp_path / "working"
    monkeypatch.setenv("AGT_SESSION_PWD", str(tmp_path / "session"))
    assert printed(lem("picker", "--list", cwd=cwd))[0]["id"] == "session"
    assert (
        printed(lem("--repo", str(tmp_path / "explicit"), "picker", "--list", cwd=cwd))[
            0
        ]["id"]
        == "explicit"
    )
    monkeypatch.delenv("AGT_SESSION_PWD")
    assert printed(lem("picker", "--list", cwd=cwd))[0]["id"] == "working"


@pytest.mark.parametrize(
    "environ",
    [
        {},
        {"AGT_SOCKET": "/test.sock"},
        {"AGTERM_SESSION_ID": "session"},
        {"AGT_SOCKET": "/test.sock", "AGTERM_SESSION_ID": " "},
    ],
)
def test_the_picker_requires_the_callers_socket_and_session(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, environ: dict[str, str]
) -> None:
    def unexpected(*_args: object, **_kwargs: object) -> None:
        pytest.fail("the picker called agterm without a caller")

    monkeypatch.setattr(terminal_agterm, "ctl", unexpected)
    terminal = terminal_agterm.AgtermTerminal(environ)
    with pytest.raises(Unanswered, match="agterm"):
        terminal.picker(
            (PickRow(row_id="gift-note", label="Gift note", subtitle="Queued"),),
            tmp_path,
        )


def test_brackets_in_the_first_label_reach_agterm_as_a_json_row(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def pick(*_args: object, stdin: str) -> CompletedProcess[str]:
        assert json.loads(stdin) == [
            {"id": "fix-checkout", "label": "[Bug] Fix checkout", "subtitle": "Queued"},
            {"id": "other", "label": "[Bug] Fix checkout", "subtitle": "Queued"},
        ]
        return CompletedProcess([], 0, '{"result":"picked","id":"other"}', "")

    here = here_of(tmp_path, FakeTerminal())
    environ = {
        "AGTERM_SOCKET": str(tmp_path / "agterm.sock"),
        "AGTERM_SESSION_ID": "s1",
    }
    ports = replace_dataclass(
        here.ports, terminal=terminal_agterm.AgtermTerminal(environ)
    )
    here = Here(where=here.where, ports=ports)
    monkeypatch.setattr(terminal_agterm, "ctl", pick)
    found = tuple(
        PickRow(row_id=slug, label="[Bug] Fix checkout", subtitle="Queued")
        for slug in ("fix-checkout", "other")
    )
    assert picking.chosen_row(here, found) == "other"


def test_a_late_home_value_puts_the_task_among_the_owners_waits_first(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Two open tasks: the older one proposed while the agent merged, its read says merge; the
    newer one not green, which waits for the owner. Then the developer's home file says `land =
    "owner"`: the older task waits for him too, and the picker lists it first, as the board
    does."""
    from lem.store import tasks
    from unit.landing.merges import alone, opened

    where = workspace(tmp_path / "repo", SETTINGS + 'land = "agent"\n')
    older = opened()
    tasks.create(where.state, older)
    newer = alone()
    later = older.task.since + dt.timedelta(minutes=5)
    newer = replace(newer, task=replace(newer.task, slug="not-green", since=later))
    tasks.create(where.state, newer)
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))
    _, before = looks.listed(where.checkout, NOW)
    assert [one.row_id for one in before[:2]] == ["not-green", older.task.slug]
    (tmp_path / "config" / "lem").mkdir(parents=True)
    (tmp_path / "config" / "lem" / "settings.toml").write_text(
        '[branch]\nland = "owner"\n'
    )
    _, after = looks.listed(where.checkout, NOW)
    assert [one.row_id for one in after[:2]] == [older.task.slug, "not-green"]
