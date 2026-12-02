"""The public card addresses, which the board serves to read, and what `lem ask` says of the
board's view of its card."""

import json
import sys
from base64 import b64encode
from hashlib import sha256
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from fakes import records
from lem.adapters import agterm_ctl
from lem.app.asking import form, keys, saved
from lem.app.asking.scripts import META, hashed
from lem.app.owner import cards
from lem.app.sessions import acts, log
from lem.board.ask import runtime as runtime_module
from lem.cli import lazy
from lem.cli.ask import waiting
from lem.kernel import paths
from lem.kernel.errors import Refusal
from lem.model.owner import held
from lem.model.owner.looks import Look, Session
from lem.store import tasks
from unit.ask.conftest import PAGE, SESSION, SLUG

if TYPE_CHECKING:
    from subprocess import CompletedProcess

    from lem.cli.ask.context import Context
    from unit.ask.conftest import Agterm
    from unit.board.service.given import Board

ROUTE = f"/studio/shop/tasks/{SLUG}/cards/{PAGE}"
# The page of a card as Lem 0.4.6 saved it, built by the sources of the tag v0.4.6.
OLD_CARD = Path(__file__).parents[2] / "fixtures" / "board" / "card-of-lem-0.4.6.html"
REAL_CTL = agterm_ctl.ctl


def show(terminal: Agterm, capsys: pytest.CaptureFixture[str]) -> dict:
    assert (
        lazy.main(
            ["ask", "q", "Keep the empty cell?", "Keep", "Write a dash", "--no-wait"]
        )
        == 0
    )
    opened = json.loads(capsys.readouterr().out)["result"]
    assert opened["outcome"] == "open"
    assert opened["file"] == terminal.shown
    return opened


def test_page_routes_return_the_exact_overlay_and_only_trusted_scripts(
    board: Board, terminal: Agterm, capsys: pytest.CaptureFixture[str]
) -> None:
    opened = show(terminal, capsys)
    assert "board" not in opened
    folder = board.state / "tasks" / SLUG
    asked = saved.question(folder, PAGE)
    assert asked and asked.digest and asked.id == f"card:{PAGE}"
    assert held.card_rows(Look(record=tasks.read(board.state, SLUG))) == ()
    record = tasks.read(board.state, SLUG)
    session = Session(live=True, since=records.MOMENT, id=SESSION.lower())
    eyes = Look(record=record, session=cards.in_session(folder, record, session))
    assert [(row.card, row.prompt) for row in held.card_rows(eyes)] == [
        (asked.id, "Keep the empty cell?")
    ]
    card = saved.metadata(folder, PAGE)
    assert card.session == SESSION
    assert card.prompts[0].id == "answer"
    skills = paths.root() / "skills"
    trusted = (
        skills / "lem" / "assets" / "lem.js",
        skills / "lem-ask" / "runtime" / "ask.js",
    )
    digests = [
        b64encode(sha256(script.read_bytes()).digest()).decode("ascii")
        for script in trusted
    ]
    for route in (ROUTE, ROUTE + "/"):
        with board.main() as client:
            page = client.get(route)
            head = client.head(route)
        assert page.status_code == head.status_code == 200
        assert page.content == saved.html(folder, PAGE, asked.digest)
        assert page.content.decode() == Path(opened["file"]).read_text(encoding="utf-8")
        assert head.headers["etag"] == f'"{asked.digest}"'
        assert head.headers["content-length"] == str(len(page.content))
        assert head.content == b""
        policy = head.headers["content-security-policy"]
        assert page.headers["content-security-policy"] == policy
        directives = [rule.split() for rule in policy.split(";")]
        script_rules = [rule for rule in directives if rule[:1] == ["script-src"]]
        # lem.js, Lem's palette in the head, and the runtime
        assert script_rules == [
            ["script-src", *(f"'sha256-{digest}'" for digest in digests)]
        ]
        for rule in ("form-action 'none'", "base-uri 'none'", "frame-ancestors 'self'"):
            assert rule in policy
        assert "unsafe-eval" not in policy

    with board.main() as client:
        for method in ("GET", "HEAD"):
            redirect = client.request(
                method, ROUTE + "?in=waits", follow_redirects=False
            )
            assert redirect.status_code == 302
            assert redirect.headers["location"] == ROUTE + "/?in=waits"


@pytest.mark.parametrize("other_session", [False, True])
@pytest.mark.parametrize("no_wait", [False, True])
def test_ask_names_why_a_saved_card_stays_off_the_board(
    board: Board,
    terminal: Agterm,
    capsys: pytest.CaptureFixture[str],
    *,
    other_session: bool,
    no_wait: bool,
) -> None:
    folder = board.state / "tasks" / SLUG
    if other_session:
        log.append(
            folder,
            acts.Open(
                at=records.MOMENT, session="S2", name=SLUG, phase="shape", why="open"
            ),
        )
    else:
        terminal.grounds[SESSION] = ("zsh",)
    words = ["--no-wait"] if no_wait else ["--timeout", "0"]
    assert lazy.main(["ask", "q", "Keep the empty cell?", "Keep", *words]) == 0
    opened = json.loads(capsys.readouterr().out)["result"]
    assert opened["outcome"] == ("open" if no_wait else "pending")
    assert opened["board"] == (
        "The board will not show the owner's card. The task has no live session."
    )
    assert saved.question(folder, PAGE) is not None


def test_ask_warns_that_a_card_from_an_older_pane_stays_off_the_board(
    board: Board,
    terminal: Agterm,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    folder = board.state / "tasks" / SLUG
    log.append(
        folder,
        acts.Open(
            at=records.MOMENT, session="S2", name=SLUG, phase="shape", why="open"
        ),
    )
    terminal.grounds[SESSION] = ("zsh",)
    terminal.grounds["S2"] = ("claude",)
    monkeypatch.setenv("AGTERM_WINDOW_ID", SESSION)
    opened = show(terminal, capsys)
    assert saved.metadata(folder, PAGE).session == SESSION
    assert opened["board"] == "The board will not show the owner's card for this task."
    with board.main() as client:
        workspace = client.get("/studio/shop/")
    assert workspace.status_code == 200
    assert "Keep the empty cell?" not in workspace.text


def test_ask_reads_the_board_after_the_pane_starts_an_agent_during_the_wait(
    board: Board,
    terminal: Agterm,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    terminal.grounds[SESSION] = ("zsh",)
    poll = waiting.poll

    def changed(
        here: Context, page: str, watch: object = None
    ) -> waiting.answer.Words | None:
        terminal.grounds[SESSION] = ("claude",)
        return poll(here, page)

    monkeypatch.setattr(waiting, "poll", changed)
    assert (
        lazy.main(
            [
                "ask",
                "q",
                "Keep the empty cell?",
                "Keep",
                "Write a dash",
                "--timeout",
                "0",
            ]
        )
        == 0
    )
    picked = json.loads(capsys.readouterr().out)["result"]
    assert picked["outcome"] == "pending"
    assert "board" not in picked


@pytest.mark.parametrize("has_override", [False, True])
def test_ask_uses_the_overlay_executable_for_the_board_notice(
    board: Board,
    terminal: Agterm,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
    *,
    has_override: bool,
) -> None:
    cli = tmp_path / "bin" / "agtermctl"
    cli.parent.mkdir()
    tree = terminal.other(("tree", "--json"), None).stdout
    cli.write_text(f"#!{sys.executable}\nprint({tree!r})\n")
    cli.chmod(0o700)
    monkeypatch.setenv("PATH", str(tmp_path / "empty"))
    monkeypatch.delenv("AGTERMCTL", raising=False)
    if has_override:
        monkeypatch.setenv("AGTERMCTL", str(cli))

    def ctl(env: dict, *words: str, **flags: object) -> CompletedProcess[str]:
        return (
            REAL_CTL(env, *words)
            if words[0] == "tree"
            else terminal.ctl(env, *words, **flags)
        )

    # Use the real executable search for tree reads and the stand-in for overlays.
    monkeypatch.setattr(agterm_ctl, "ctl", ctl)
    opened = show(terminal, capsys)
    if has_override:
        assert "board" not in opened
    else:
        assert opened["board"].startswith(
            "Lem could not check if the board will show the owner's card."
        )
        assert "not on the PATH" in opened["board"]
        assert "no live session" not in opened["board"]


def test_the_live_session_lists_its_card_and_leaves_out_the_ended_sessions_card(
    board: Board, terminal: Agterm, capsys: pytest.CaptureFixture[str]
) -> None:
    show(terminal, capsys)
    folder = board.state / "tasks" / SLUG
    old = saved.metadata(folder, PAGE)
    current = form.metadata({"prompt": "The new session asks"}, "P2", "S2")
    saved.keep(folder, current, b"new card")
    record = tasks.read(board.state, SLUG)
    for session_id, expected in (
        (old.session, old.page),
        (current.session, current.page),
    ):
        session = Session(live=True, since=records.MOMENT, id=session_id)
        found = Look(record=record, session=cards.in_session(folder, record, session))
        assert [row.card for row in held.card_rows(found)] == [
            keys.question_id(expected)
        ]


def test_a_card_that_lem_0_4_6_saved_runs_this_lems_runtime_on_the_board(
    board: Board,
) -> None:
    """The page of a card as Lem 0.4.6 saved it (its bytes from the sources of `v0.4.6`), whose
    runtime posts its Submit to the board: the board serves it with this Lem's runtime, which
    takes no answer there, and trusts that runtime's hash in the place of the old one's."""
    old = OLD_CARD.read_bytes()
    folder = board.state / "tasks" / SLUG
    asked: dict[str, object] = {
        "prompt": "Keep the empty cell?",
        "options": ["Keep", "Write a dash"],
    }
    saved.keep(folder, form.metadata(asked, "p-046", SESSION), old)
    runtime = (paths.root() / "skills/lem-ask/runtime/ask.js").read_bytes()
    before = old[
        old.rindex(b"<script>") + len(b"<script>") : -len(b"</script></body></html>")
    ]
    assert hashed(before) in runtime_module.RUNTIMES
    with board.main() as client:
        served = client.get(f"/studio/shop/tasks/{SLUG}/cards/p-046/")
    assert served.status_code == 200
    assert served.content.endswith(runtime + b"</script></body></html>")
    assert before not in served.content
    policy = served.headers["content-security-policy"]
    assert hashed(runtime) in policy
    assert hashed(before) not in policy
    for rule in ("connect-src 'none'", "form-action 'none'"):
        assert rule in policy
    assert served.headers["etag"] == f'"{sha256(served.content).hexdigest()}"'


def test_a_card_whose_last_script_is_no_runtime_of_lem_is_served_as_saved(
    board: Board,
) -> None:
    script = b"document.title = 'mine'"
    page = (
        b"<!doctype html><html><head><"
        + META.encode()
        + b'"'
        + hashed(script).encode()
        + b'"></head><body><script>'
        + script
        + b"</script></body></html>"
    )
    folder = board.state / "tasks" / SLUG
    asked: dict[str, object] = {"prompt": "Keep the empty cell?", "options": ["Keep"]}
    saved.keep(folder, form.metadata(asked, "p-other", SESSION), page)
    with board.main() as client:
        served = client.get(f"/studio/shop/tasks/{SLUG}/cards/p-other/")
    assert served.content == page


def test_a_page_id_is_never_a_path(board: Board) -> None:
    folder = board.state / "tasks" / SLUG
    with pytest.raises(Refusal, match="no page id"):
        keys.copies(folder, "../another-card")
    with board.main() as client:
        assert client.get(ROUTE + "-missing/").status_code == 404
