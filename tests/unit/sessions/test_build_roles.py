"""The tester and the docs writer run on their own seats, with their own rules."""

from typing import TYPE_CHECKING

import pytest

from lem.adapters import seat_process, seat_reply
from lem.cli.seat import run as seat_cli
from unit.sessions.world import SLUG, here_of, made

if TYPE_CHECKING:
    from pathlib import Path

    from lem.adapters.seat_command import Access
    from lem.ports.harness import Seat


@pytest.mark.parametrize(
    ("role", "agent", "model"),
    [("tester", "codex", "tests-model"), ("writer", "claude", "docs-model")],
)
def test_a_working_role_runs_its_own_model_and_rules(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    role: seat_cli.Role,
    agent: str,
    model: str,
) -> None:
    here = here_of(tmp_path)
    made(here)
    (tmp_path / ".lem/settings.toml").write_text(
        f'[seats]\nbuilder="claude/other:low"\n{role}="{agent}/{model}:high"\n'
    )
    tree = tmp_path / ".lem/worktrees" / SLUG
    tree.mkdir(parents=True)
    (tree / ".git").touch()
    brief = tree / "brief.md"
    brief.write_text("Complete the assigned step.")
    monkeypatch.setattr(seat_cli.here, "local", lambda _: here)

    def start(
        seat: Seat, cwd: Path, prompt: str, *, access: Access
    ) -> seat_reply.Reply:
        assert (seat.agent, seat.model, seat.effort) == (agent, model, "high")
        assert access.write and cwd == tree
        assert f"name: lem-{role}\n" in prompt
        assert prompt.endswith(brief.read_text())
        return seat_reply.Reply(text="checked", session_id="role")

    monkeypatch.setattr(seat_process, "run", start)
    assert (
        seat_cli.run(seat_cli.Call(slug=SLUG, role=role, brief=str(brief))).text
        == "checked"
    )
