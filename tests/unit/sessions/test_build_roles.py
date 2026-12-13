"""The workers run on their own seats, with their own rules: the tester, the docs writer, a
builder whose seat names Codex (criterion 4.1), and an investigator and a scout on the builder's
seat; a worker's reply reaches its report file when it wrote none."""

from typing import TYPE_CHECKING

import pytest

from lem.adapters import seat_process, seat_profile, seat_reply
from lem.cli.seat import run as seat_cli
from lem.kernel.errors import Refusal
from unit.sessions.world import SLUG, here_of, made

if TYPE_CHECKING:
    from pathlib import Path

    from lem.adapters.seat_command import Access
    from lem.app.sessions.here import Here
    from lem.ports.harness import Seat


def world(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, seats: str, *, tree: bool = True
) -> tuple[Here, Path]:
    """A task whose settings name `seats`, its worktree when `tree`, and the brief in its
    folder; each worker's reach the worktree's, with no git."""
    here = here_of(tmp_path)
    made(here)
    (tmp_path / ".lem/settings.toml").write_text(f"[seats]\n{seats}\n")
    work = tmp_path / ".lem/worktrees" / SLUG
    if tree:
        work.mkdir(parents=True)
        (work / ".git").touch()
    brief = here.folder(SLUG) / "brief.md"
    brief.write_text("Complete the assigned step.")
    monkeypatch.setattr(seat_cli.here, "local", lambda _: here)

    def reach_of(at: Path, task: Path, _: object) -> seat_profile.Reach:
        return seat_profile.Reach(
            worktree=str(at),
            git_dir=str(tmp_path / ".git/worktrees" / SLUG),
            common=str(tmp_path / ".git"),
            ref=f"refs/heads/feat/{SLUG}",
            task=str(task),
        )

    monkeypatch.setattr(seat_profile, "reach_of", reach_of)
    return here, brief


@pytest.mark.parametrize(
    ("role", "agent", "model", "rules"),
    [
        ("tester", "codex", "tests-model", "tester"),
        ("writer", "claude", "docs-model", "writer"),
        ("builder", "codex", "build-model", "builder"),
        ("investigator", "codex", "build-model", "builder"),
    ],
)
def test_a_working_role_runs_its_own_model_and_rules_in_its_reach(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    role: seat_cli.Role,
    agent: str,
    model: str,
    rules: str,
) -> None:
    seat_key = "builder" if role == "investigator" else role
    other = "" if seat_key == "builder" else 'builder="claude/other:low"\n'
    here, brief = world(
        tmp_path, monkeypatch, f'{other}{seat_key}="{agent}/{model}:high"'
    )
    tree = tmp_path / ".lem/worktrees" / SLUG

    def start(
        seat: Seat, cwd: Path, prompt: str, *, access: Access, slug: str
    ) -> seat_reply.Reply:
        assert (seat.agent, seat.model, seat.effort) == (agent, model, "high")
        assert access.reach is not None
        assert (access.reach.worktree, cwd, slug) == (str(tree), tree, SLUG)
        assert access.reach.task == str(here.folder(SLUG))
        assert f"name: lem-{rules}\n" in prompt
        assert prompt.endswith(brief.read_text())
        return seat_reply.Reply(text="checked", session_id="role")

    monkeypatch.setattr(seat_process, "run", start)
    assert (
        seat_cli.run(seat_cli.Call(slug=SLUG, role=role, brief=str(brief))).text
        == "checked"
    )


def test_a_scout_reads_in_the_main_checkout_before_the_worktree_on_the_builders_seat(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _, brief = world(
        tmp_path, monkeypatch, 'builder="codex/build-model:high"', tree=False
    )

    def start(
        seat: Seat, cwd: Path, prompt: str, *, access: Access, slug: str
    ) -> seat_reply.Reply:
        assert (seat.agent, seat.model) == ("codex", "build-model")
        assert (cwd, access.reach, slug) == (tmp_path, None, SLUG)
        assert "name: lem-builder\n" in prompt
        return seat_reply.Reply(text="read", session_id="scout")

    monkeypatch.setattr(seat_process, "run", start)
    call = seat_cli.Call(slug=SLUG, role="scout", brief=str(brief))
    assert seat_cli.run(call).text == "read"


def test_the_reply_fills_a_report_the_worker_left_unwritten_in_its_run_and_no_other_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Task 3 of `docs/plans/2026-12-12-codex-seats-must-fix-left-open.md`: a run that writes
    no report gets its fresh reply in the report, also over a reply of a run before, so that
    the restart of a refused merge reply on the same BRIEF and ANSWER records the new reply and
    not the first; a report the agent wrote in its own run stays the agent's."""
    here, brief = world(tmp_path, monkeypatch, 'builder="codex/build-model:high"')
    report = here.folder(SLUG) / "reports/01-step.md"
    replies = iter(("the whole report", "a second reply", "a third reply"))
    writes = iter((None, None, "the report the agent wrote"))

    def start(*_: object, **__: object) -> seat_reply.Reply:
        written = next(writes)
        if written is not None:
            report.write_text(written)
        return seat_reply.Reply(text=next(replies), session_id="worker")

    monkeypatch.setattr(seat_process, "run", start)
    call = seat_cli.Call(
        slug=SLUG, role="builder", brief=str(brief), report=str(report)
    )
    seat_cli.run(call)
    assert report.read_text() == "the whole report"
    seat_cli.run(call)
    assert report.read_text() == "a second reply"
    seat_cli.run(call)
    assert report.read_text() == "the report the agent wrote"
    outside = seat_cli.Call(
        slug=SLUG, role="builder", brief=str(brief), report=str(tmp_path / "README.md")
    )
    with pytest.raises(Refusal) as refused:
        seat_cli.run(outside)
    assert refused.value.code == "seat-report"
    assert not (tmp_path / "README.md").exists()
