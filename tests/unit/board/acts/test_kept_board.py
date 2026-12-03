"""The board the server keeps of each workspace: a task frame runs git for its own task alone and
asks no terminal, settings or peer; a whole page draws from the kept board; the panel draws the
branch at the tip read at the request; and the kept settings follow a commit on the base branch
at the watch's next tick, with the main checkout on another branch. A task a terminal opened
draws before the next tick, and a task with no record is not found."""

import os
from collections import Counter
from typing import TYPE_CHECKING, cast
from unittest.mock import Mock

from msgspec.structs import replace

from fakes.records import MOMENT
from lem.app.sessions.here import bound
from lem.board import workspaces
from lem.board.pages import place
from lem.records.landing.propose import Proposed
from lem.records.landing.record import Landing, Pull
from lem.settings import places, reading
from lem.store import tasks
from unit.board.acts.acts import SLUG, made, opened, read

if TYPE_CHECKING:
    from collections.abc import Callable

    import pytest
    from starlette.applications import Starlette
    from starlette.requests import Request

    from fakes.git import ModelGit
    from lem.board.counts import Rows
    from lem.board.pages.kept import Kept
    from lem.board.pages.observations import Observations
    from lem.store.places import Workspace
    from unit.board.acts.conftest import Board

BRANCH = "feat/gift-note"
OTHERS = {"add-a-flag": "feat/add-a-flag", "drop-a-col": "fix/drop-a-col"}
SETTINGS = '[branch]\nbase = "main"\nland = "{land}"\n'
PULL = Pull(
    number=44, url="https://github.com/o/r/pull/44", title="feat: the gift note"
)
# The `Git` port's reads that a task's page may make, as `ModelGit` names them.
READS = (
    "heads",
    "tip",
    "merge_base",
    "commits",
    "changed_paths",
    "show",
    "remote_head",
    "tree",
)

type Calls = list[tuple[str, tuple[object, ...]]]


def model_git(board: Board) -> ModelGit:
    return cast("ModelGit", bound(board.checkout).ports.git)


def app_of(board: Board) -> Starlette:
    return cast("Starlette", board.client.app)


def boards_of(board: Board) -> Observations:
    return app_of(board).state.boards


def committed(git: ModelGit, branch: str, files: dict[str, bytes]) -> str:
    """A commit of `files` over the branch's tip, or over `main` for a new branch."""
    parent = git.branches.get(branch) or git.branches["main"]
    tree = {**git.objects[parent].tree, **files}
    git.branches[branch] = git.store(tree, (parent,), f"change {', '.join(files)}")
    return git.branches[branch]


def space_of(board: Board) -> Workspace:
    """The case's workspace, as a request's address names it."""
    request = cast("Request", Mock(app=board.client.app, path_params=path(board)))
    return place.workspace(request)


def workspace_of(board: Board) -> Kept:
    """The board the server keeps of the case's workspace now."""
    return boards_of(board).of(space_of(board))


def path(board: Board) -> dict[str, str]:
    return {"host": board.base.split("/")[1], "workspace": "shop"}


def a_workspace(board: Board) -> ModelGit:
    """Settings that name `main`, a commit on it, and three tasks with a commit each on their
    branches."""
    (board.checkout / ".lem" / "settings.toml").write_text(
        SETTINGS.format(land="agent")
    )
    git = model_git(board)
    git.branches["main"] = git.store({"README.md": b"one\n"}, (), "the first commit")
    made(board, status="building", branch=BRANCH)
    committed(git, BRANCH, {"gift.py": b"note\n"})
    for slug, branch in OTHERS.items():
        made(board, slug, status="building", branch=branch)
        committed(git, branch, {f"{slug}.py": b"x\n"})
    return git


def recorded(monkeypatch: pytest.MonkeyPatch, git: ModelGit) -> Calls:
    """Each read of the git port from now on, with its arguments."""
    calls: Calls = []

    def wrap(name: str, real: Callable[..., object]) -> Callable[..., object]:
        def call(*args: object) -> object:
            calls.append((name, args))
            return real(*args)

        return call

    for name in READS:
        monkeypatch.setattr(git, name, wrap(name, getattr(git, name)))
    return calls


def asked(monkeypatch: pytest.MonkeyPatch, board: Board) -> Counter[str]:
    """How often the terminal, the load of the project's settings and the peers are asked from
    now on; the peers' routes read the machine's own file for their table, which is no load of
    the project's settings."""
    count: Counter[str] = Counter()
    sessions = board.terminal.sessions

    def listed(*args: object, **fields: object) -> object:
        count["terminal"] += 1
        return sessions(*args, **fields)

    load = reading.read

    def settings(
        where: reading.Where, wanted: places.Scopes = places.NEAREST
    ) -> list[reading.Named]:
        if where.checkout is not None:
            count["settings"] += 1
        return load(where, wanted)

    def peers(request: Request, own: Rows) -> Rows:
        count["peers"] += 1
        return own

    monkeypatch.setattr(board.terminal, "sessions", listed)
    monkeypatch.setattr(reading, "read", settings)
    monkeypatch.setattr(app_of(board).state, "peer_spaces", peers)
    return count


def test_a_task_frame_reads_git_for_its_own_task_alone_and_asks_no_terminal_settings_or_peer(
    board: Board, monkeypatch: pytest.MonkeyPatch
) -> None:
    git = a_workspace(board)
    opened(board)
    boards_of(board).tick()
    calls = recorded(monkeypatch, git)
    count = asked(monkeypatch, board)
    answer = board.client.get(
        f"{board.base}/tasks/{SLUG}", headers={"Turbo-Frame": "task"}
    )
    assert answer.status_code == 200
    assert f'data-task="{SLUG}"' in answer.text
    assert "<main" not in answer.text
    tip = git.branches[BRANCH]
    assert [args[1:] for name, args in calls if name == "tip"] == [(BRANCH,)]
    assert {name for name, _ in calls} <= {
        "tip",
        "merge_base",
        "commits",
        "changed_paths",
        "show",
    }
    others = {*OTHERS.values(), *(git.branches[name] for name in OTHERS.values())}
    named = {str(word) for _, args in calls for word in args[1:]}
    assert tip in named
    assert not named & others
    assert count == Counter()


def test_a_whole_page_draws_from_the_kept_board_with_no_git_and_no_terminal(
    board: Board, monkeypatch: pytest.MonkeyPatch
) -> None:
    git = a_workspace(board)
    opened(board)
    boards_of(board).tick()
    calls = recorded(monkeypatch, git)
    count = asked(monkeypatch, board)
    page = board.client.get(f"{board.base}/")
    assert page.status_code == 200
    assert 'id="card-add-a-flag"' in page.text
    assert calls == []
    assert count["terminal"] == count["settings"] == 0


def open_proposal(board: Board, git: ModelGit) -> str:
    """The case's task open, its pull request proposed and pushed at its branch's tip."""
    tip = git.branches[BRANCH]
    proposed = Proposed(
        tip=tip, base=git.branches["main"], green=True, who_acts="owner", at=MOMENT
    )
    landing = Landing(phase="open", pull=PULL, proposed=proposed, pushed=tip)
    before = read(board)
    tasks.update(
        board.state,
        SLUG,
        lambda found: replace(
            found, task=replace(found.task, status="open"), landing=landing
        ),
        before.revision,
    )
    return tip


def frame(board: Board) -> str:
    answer = board.client.get(
        f"{board.base}/tasks/{SLUG}", headers={"Turbo-Frame": "task"}
    )
    assert answer.status_code == 200
    return answer.text


def test_the_panel_draws_the_branch_at_the_tip_read_at_the_click_not_the_kept_one(
    board: Board,
) -> None:
    git = a_workspace(board)
    proposed = open_proposal(board, git)
    boards_of(board).tick()
    assert proposed[:7] in frame(board)
    moved = committed(git, BRANCH, {"later.py": b"later\n"})
    assert workspace_of(board).tips[BRANCH] == proposed
    assert moved[:7] in frame(board)


def test_a_commit_on_the_base_changes_the_kept_settings_at_the_next_tick_on_another_branch(
    board: Board, monkeypatch: pytest.MonkeyPatch
) -> None:
    git = a_workspace(board)
    team = ".lem/settings.toml"
    committed(git, "main", {team: SETTINGS.format(land="agent").encode()})
    git.branches["other"] = git.branches["main"]
    (board.checkout / ".git" / "HEAD").write_text("ref: refs/heads/other\n")
    boards = boards_of(board)
    boards.tick()
    before = workspace_of(board)
    assert before.found.settings.branch.land == "agent"
    count = asked(monkeypatch, board)
    boards.tick()
    assert count["settings"] == 0
    committed(git, "main", {team: SETTINGS.format(land="owner").encode()})
    assert workspace_of(board).found.settings.branch.land == "agent"
    boards.tick()
    after = workspace_of(board)
    assert after.found.settings.branch.land == "owner"
    assert after.version != before.version
    assert count["settings"] == 1


def test_the_developers_own_home_file_reaches_the_kept_merge_bases_at_the_next_tick(
    board: Board,
) -> None:
    a_workspace(board)
    boards = boards_of(board)
    boards.tick()
    before = workspace_of(board).found
    assert (before.settings.branch.land, before.bases.own_land) == ("agent", False)
    (board.home / "settings.toml").write_text('[branch]\nland = "owner"\n')
    boards.tick()
    after = workspace_of(board).found
    assert (after.settings.branch.land, after.bases.own_land) == ("owner", True)
    home = places.shown(board.home / "settings.toml", os.environ)
    assert after.loaded.sources["branch.land"] == home


def test_a_workspace_taken_off_the_list_is_forgotten_and_read_again_at_its_next_request(
    board: Board,
) -> None:
    a_workspace(board)
    boards = boards_of(board)
    boards.tick()
    space = space_of(board)
    workspaces.changed(board.home, str(board.checkout), add=False)
    made(board, "after-the-removal", status="building")
    assert "after-the-removal" not in slugs(boards.of(space))
    boards.tick()
    assert "after-the-removal" in slugs(boards.of(space))


def slugs(found: Kept) -> set[str]:
    return {record.task.slug for record in found.found.read.readable}


def watched(board: Board) -> None:
    """A task of the workspace, and the watch's first tick: from now on a request takes the
    board as the watch keeps it."""
    made(board, "earlier-task", status="building")
    boards_of(board).tick()
    assert boards_of(board).running


def drawn(board: Board, address: str, *, frame: bool) -> str:
    """The task's page, or its frame, which must answer 200."""
    headers = {"Turbo-Frame": "task"} if frame else {}
    answer = board.client.get(address, headers=headers)
    assert answer.status_code == 200, answer.text
    return answer.text


def test_a_task_a_terminal_opened_draws_on_its_page_and_its_frame_before_the_next_tick(
    board: Board,
) -> None:
    watched(board)
    made(board, "opened-in-a-terminal", status="shaping")
    address = f"{board.base}/tasks/opened-in-a-terminal"
    for framed in (False, True):
        assert 'data-task="opened-in-a-terminal"' in drawn(board, address, frame=framed)


def test_a_task_with_no_record_is_not_found_with_the_watch_running(
    board: Board,
) -> None:
    watched(board)
    for headers in ({}, {"Turbo-Frame": "task"}):
        answer = board.client.get(f"{board.base}/tasks/no-such-task", headers=headers)
        assert answer.status_code == 404
