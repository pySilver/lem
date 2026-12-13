"""`lem uninstall` and the owner's files: rows C133 to C137 of area 8 of the merged list
(`docs/plans/2026-12-10-suite-owners-files.md`, task 3), and the git calls of the answer `all`
(`docs/plans/2026-12-13-uninstall-keeps-worktrees-outside-lem.md`, criteria 1 and 2).

Each case runs in `tmp_path`: Lem's home, Claude Code's folder and cronn's folder are named there
by the environment, git is a stub of the port, and the board server is never asked.
"""

import json
import shutil
import tempfile
from typing import TYPE_CHECKING
from unittest.mock import Mock, call

import click
import pytest

from fakes.records import record
from lem.adapters.git_cli import GitCli
from lem.cli.doctor.look import Look
from lem.cli.uninstall import command, computer, found, repos, rules
from lem.cli.uninstall.report import Report
from lem.kernel.errors import Refusal
from lem.store import places, tasks

if TYPE_CHECKING:
    from pathlib import Path

    from lem.cli.uninstall.found import Found

OPEN = "the-open-task"
LATE = "the-late-task"
ENDED = "the-ended-task"
ANSWER = "click.prompt"


@pytest.fixture
def home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Lem's home in `tmp_path`, with the user's home, Claude Code's and cronn's folders and the
    temporary folder there too, so that `found.gathered` reads nothing of this machine."""
    for variable, name in (("HOME", "home"), ("XDG_CONFIG_HOME", "config")):
        (tmp_path / name).mkdir()
        monkeypatch.setenv(variable, str(tmp_path / name))
    for variable in ("CLAUDE_CONFIG_DIR", "CRONN_CONFIG_DIR"):
        monkeypatch.delenv(variable, raising=False)
    (tmp_path / "tmp").mkdir()
    monkeypatch.setattr(tempfile, "tempdir", str(tmp_path / "tmp"))
    lem = tmp_path / "config" / "lem"
    lem.mkdir()
    return lem


def listed_repo(home: Path, root: Path, *opened: str) -> Path:
    """A repository on Lem's list in `home`, with a record of each task of `opened`."""
    root.mkdir()
    (home / "workspaces.json").write_text(json.dumps([str(root)]), encoding="utf-8")
    for slug in opened:
        tasks.create(root / places.STATE, record(slug))
    return root


def stub_git() -> Mock:
    """The git port, with every call of it recorded: no branch is known to it, and a worktree
    goes as `git worktree remove` takes it."""
    git = Mock(spec=dir(GitCli))
    git.commit_at.return_value = None
    git.worktree_remove.side_effect = lambda _root, tree: shutil.rmtree(tree)
    git.said.return_value = ""
    return git


def pruned(git: Mock) -> list[object]:
    """Each recorded call of the git port that prunes: a method named for it, or `prune` among
    its words, as `git.said(root, "worktree", "prune")` gives it."""
    return [one for one in git.mock_calls if "prune" in one[0] or "prune" in one.args]


def test_only_lems_exact_allow_rules_are_removed(tmp_path: Path) -> None:
    """C133: Lem's two rules go; his rules that look like them, his deny list and his key
    stay as they were."""
    look = Look(environ={"HOME": str(tmp_path)}, home=tmp_path, folder=tmp_path)
    shell, read = rules.own(look)
    near = read.replace("/**)", "/skills/**)")
    his = ["Bash(lem helper *)", near, "Bash(git status)", "Bash(lem)"]
    path = tmp_path / "settings.json"
    path.write_text(
        json.dumps(
            {
                "mine": {"theme": "dark"},
                "permissions": {
                    "allow": [his[0], shell, his[1], read, his[2], his[3]],
                    "deny": ["Bash(lem *)", "Bash(rm -rf *)"],
                },
            }
        ),
        encoding="utf-8",
    )
    rules.taken_out(path, (shell, read), Report())
    assert json.loads(path.read_text(encoding="utf-8")) == {
        "mine": {"theme": "dark"},
        "permissions": {"allow": his, "deny": ["Bash(lem *)", "Bash(rm -rf *)"]},
    }


def test_an_open_task_refuses_the_read_before_the_question_unless_force(
    home: Path, tmp_path: Path
) -> None:
    """C134: `found.gathered`, the read `lem uninstall` makes before its question, refuses
    `uninstall-open-tasks` while a task is open; with `force` it gives the repository and
    its open task."""
    root = listed_repo(home, tmp_path / "repo", OPEN)
    with pytest.raises(Refusal) as refused:
        found.gathered(stub_git(), Report(), force=False)
    assert refused.value.code == "uninstall-open-tasks"
    assert (OPEN in refused.value.why, str(root) in refused.value.why) == (True, True)
    report = Report()
    seen = found.gathered(stub_git(), report, force=True)
    assert [(one.root, one.open) for one in seen.repos] == [(root, (OPEN,))]
    assert report.failed == []


@pytest.mark.parametrize(
    ("terminal", "code"), [(False, "uninstall-unattended"), (True, "uninstall-no")]
)
def test_with_no_terminal_or_after_his_no_nothing_is_removed(
    home: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    *,
    terminal: bool,
    code: str,
) -> None:
    """C135: with no one at the terminal, and after the owner's `no`, the run refuses and the
    removal is never called."""
    listed_repo(home, tmp_path / "repo")
    asked = Mock(return_value=command.DECLINED)
    removal = Mock()
    monkeypatch.setattr(command.os, "isatty", lambda _fd: terminal)
    monkeypatch.setattr(ANSWER, asked)
    monkeypatch.setattr(command, "GitCli", lambda **_given: stub_git())
    monkeypatch.setattr(command, "removed", removal)
    with pytest.raises(Refusal) as refused:
        command.run(command.Call())
    assert refused.value.code == code
    assert asked.call_count == int(terminal)
    removal.assert_not_called()


def test_a_task_opened_before_the_answer_refuses_the_run(
    home: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """C136, the first window: a task opens while the question is open; the run refuses
    `uninstall-changed` and removes nothing."""
    root = listed_repo(home, tmp_path / "repo")

    def answered(*_words: object, **_given: object) -> str:
        tasks.create(root / places.STATE, record(LATE))
        return command.ALL

    removal = Mock()
    monkeypatch.setattr(command.os, "isatty", lambda _fd: True)
    monkeypatch.setattr(ANSWER, answered)
    monkeypatch.setattr(command, "GitCli", lambda **_given: stub_git())
    monkeypatch.setattr(command, "removed", removal)
    with pytest.raises(Refusal) as refused:
        command.run(command.Call())
    assert refused.value.code == "uninstall-changed"
    removal.assert_not_called()
    assert (places.task_folder(root / places.STATE, LATE) / tasks.RECORD).is_file()


def test_a_task_opened_after_the_recheck_keeps_its_state_and_lems_home(
    home: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """C136, the second window: a task opens after the recheck, while the board, the plugin
    and the allow rules go, and the owner said `all`. Its repository's state stays with a
    failed step `uninstall-changed`, so Lem's home and its list stay and the run ends
    `uninstall-incomplete`."""
    root = listed_repo(home, tmp_path / "repo")
    late = places.task_folder(root / places.STATE, LATE) / tasks.RECORD
    rechecked = command.unchanged

    def unchanged(git: GitCli, before: Found) -> bool:
        same = rechecked(git, before)
        tasks.create(root / places.STATE, record(LATE))
        return same

    monkeypatch.setattr(command.os, "isatty", lambda _fd: True)
    monkeypatch.setattr(ANSWER, lambda *_words, **_given: command.ALL)
    monkeypatch.setattr(command, "GitCli", lambda **_given: stub_git())
    monkeypatch.setattr(command, "unchanged", unchanged)
    monkeypatch.setattr(computer, "stopped", lambda _report: True)
    with pytest.raises(click.exceptions.Exit):
        command.run(command.Call())
    said = json.loads(capsys.readouterr().out)
    assert said["refusal"]["code"] == "uninstall-incomplete"
    assert [one["code"] for one in said["result"]["failed"]] == ["uninstall-changed"]
    assert late.is_file()
    assert json.loads((home / "workspaces.json").read_text(encoding="utf-8")) == [
        str(root)
    ]


@pytest.mark.parametrize("case", ["no removal", "refused", "his file"])
def test_the_state_stays_when_its_task_data_is_kept_or_a_removal_failed(
    tmp_path: Path, case: str
) -> None:
    """C137: `repos.cleaned` keeps the task's state and its worktree when no removal was asked,
    and the state when git refuses its worktree's removal and when a file of his is in the
    worktrees folder as it is emptied; no branch is deleted in any case. The branch of an open
    task is no row: two steps of `repos.cleaned` keep it, and no break of one of them removes
    the state."""
    slug = OPEN if case == "open" else ENDED
    state = tmp_path / "repo" / places.STATE
    status = "queued" if case == "open" else "dropped"
    kept = tasks.create(state, record(slug, status=status, branch=f"lem/{slug}"))
    path = places.task_folder(state, kept.task.slug) / tasks.RECORD
    before = path.read_bytes()
    trees = tmp_path / "repo" / ".lem" / "worktrees"
    tree = trees / slug
    tree.mkdir(parents=True)
    git = stub_git()
    if case == "refused":
        git.worktree_remove.side_effect = OSError(
            "git refused: the worktree has changes"
        )
    if case == "his file":
        (trees / "notes.md").write_text("mine\n", encoding="utf-8")
    repo = repos.Repo(
        root=tmp_path / "repo",
        open=(OPEN,) if case == "open" else (),
        trees=(tree,),
        branches=(f"lem/{slug}",),
    )
    report = Report()
    repos.cleaned(git, repo, report, remove=case != "no removal")
    assert path.read_bytes() == before
    assert str(state) in report.kept
    branch = f"lem/{slug}"
    assert any(branch in one and str(repo.root) in one for one in report.kept)
    git.branch_delete.assert_not_called()
    assert all("branch" not in call.args for call in git.said.call_args_list)
    assert tree.is_dir() == (case != "his file")
    assert trees.is_dir()


def test_all_removes_each_ended_worktree_by_itself_and_keeps_its_branch(
    tmp_path: Path,
) -> None:
    """Criterion 1: with `all`, the folder of the ended task goes by one `git worktree remove`,
    its branch stays, and no prune runs over the repository's other worktrees."""
    root = tmp_path / "repo"
    branch = f"fix/{ENDED}"
    tasks.create(root / places.STATE, record(ENDED, status="dropped", branch=branch))
    tree = root / ".lem" / "worktrees" / ENDED
    tree.mkdir(parents=True)
    git = stub_git()
    repo = repos.Repo(root=root, open=(), trees=(tree,), branches=(branch,))
    report = Report()
    repos.cleaned(git, repo, report, remove=True)
    assert git.worktree_remove.call_args_list == [call(root, tree)]
    assert pruned(git) == []
    git.branch_delete.assert_not_called()
    assert all("branch" not in one.args for one in git.said.call_args_list)
    assert any(branch in one for one in report.kept)


@pytest.mark.parametrize("held", [(), (OPEN,)], ids=["empty", "open only"])
def test_all_runs_no_git_worktree_step_when_no_lem_worktree_may_go(
    tmp_path: Path, held: tuple[str, ...]
) -> None:
    """Criterion 2: with `all`, an empty `.lem/worktrees/`, or under `--force` one that holds
    only the folder of an open task, gets neither `git worktree remove` nor a prune."""
    root = tmp_path / "repo"
    for slug in held:
        tasks.create(root / places.STATE, record(slug))
    trees = root / ".lem" / "worktrees"
    trees.mkdir(parents=True)
    for slug in held:
        (trees / slug).mkdir()
    git = stub_git()
    repo = repos.Repo(
        root=root,
        open=held,
        trees=tuple(trees / slug for slug in held),
        branches=(),
    )
    repos.cleaned(git, repo, Report(), remove=True)
    git.worktree_remove.assert_not_called()
    assert pruned(git) == []
