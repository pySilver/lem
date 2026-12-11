"""Lem's own build of `main` on real git in a throwaway folder (the plan
fresh-lem-after-each-merge, tasks 1 and 3): the move links the link `current` only to a whole
build, and a move whose `uv sync` fails leaves `current` where it was and says why in
`main/moved`; a merge of Lem into `main` moves only Lem's own clone, never the main checkout, and a
new session's plugin reads the merge's files; `lem use main` names `main` in the switch only after
a whole move, and `lem use release` takes the Mac back whatever its build of `main` is.

Each case lays out Lem's home folder of the plan's "How it works" under `XDG_CONFIG_HOME` in the
case's own folder: a bare `origin` stands for Lem's repository on GitHub, `main/clone` is Lem's own
clone of it, and the `uv` that the move runs is a script of the case that ends with exit 0, or with
exit 1 and uv's words when the case breaks the build. The removal of old builds is a unit case
(`tests/unit/main_build/test_old_builds.py`)."""

import os
from dataclasses import dataclass
from typing import TYPE_CHECKING

import pytest

from fakes.repo import RealRepo, run_git
from fixtures.board.ended import FOOTER
from lem.adapters import main_plugin
from lem.app.main_build import after_merge, clone, ended, move, use
from lem.hooks import switch
from lem.kernel import folders
from lem.kernel.errors import Refusal
from lem.store import places, tasks

if TYPE_CHECKING:
    from pathlib import Path

SKILL = "skills/lem/SKILL.md"
BEFORE = b"# Lem before the merge\n"
MERGED = b"# Lem of the merge abc1234\n"
EDITED = b"# the owner's edit on fix/x, not committed\n"
WORKS = "#!/bin/sh\nexit 0\n"
BREAKS = "#!/bin/sh\necho 'error: the lockfile needs to be updated' >&2\nexit 1\n"


@dataclass(frozen=True)
class Mac:
    """Lem's repository, Lem's home folder, the `uv` the move runs, and the environment that
    names them."""

    repo: RealRepo
    home: Path
    uv: Path
    environ: dict[str, str]

    def build_of_current(self) -> tuple[str, bool]:
        """The commit of the build the link `current` names, and whether its mark is there."""
        named = (self.home / "main" / "current").resolve()
        return named.name, (named / "built").is_file()


def mac_of(tmp_path: Path, uv: str = WORKS) -> Mac:
    """Lem's repository with one commit of `SKILL.md`, and Lem's own clone of it in Lem's home
    folder, marked as every write of Lem marks it, whose `uv` on the `PATH` is the script
    `uv`."""
    folder = tmp_path.resolve()
    repo = RealRepo.init(folder / "lem", {SKILL: BEFORE})
    config, tools = folder / "config", folder / "tools"
    environ = {
        **os.environ,
        "XDG_CONFIG_HOME": str(config),
        "PATH": f"{tools}:{os.environ.get('PATH', '/usr/bin:/bin')}",
    }
    home = folders.home_for_writing(environ)
    (home / "main").mkdir()
    run_git(
        folder,
        "clone",
        "--quiet",
        "--no-checkout",
        str(repo.origin),
        str(home / "main" / "clone"),
    )
    tools.mkdir()
    command = tools / "uv"
    command.write_text(uv, encoding="utf-8")
    command.chmod(0o755)
    return Mac(repo=repo, home=home, uv=command, environ=environ)


def running_main(mac: Mac) -> None:
    """The Mac as `lem use main` leaves it: its `uv` kept, and the switch at `main`."""
    clone.kept_uv(mac.home, mac.environ)
    (mac.home / "runs").write_text("main\n", encoding="utf-8")


def test_a_move_links_only_a_whole_build_and_a_failed_one_leaves_current_where_it_was(
    tmp_path: Path,
) -> None:
    mac = mac_of(tmp_path)
    running_main(mac)
    first = run_git(mac.repo.checkout, "rev-parse", "HEAD")
    move.moved(mac.home, mac.environ)
    assert mac.build_of_current() == (first, True)
    merged = mac.repo.outside_commit("main", {SKILL: MERGED})
    mac.uv.write_text(BREAKS, encoding="utf-8")
    with pytest.raises(Refusal) as refused:
        move.moved(mac.home, mac.environ)
    assert refused.value.code == "main-move"
    assert mac.build_of_current() == (first, True)
    failed = ended.read(mac.home)
    assert failed is not None
    assert (failed.done, failed.commit) == (False, merged)
    mac.uv.write_text(WORKS, encoding="utf-8")
    move.moved(mac.home, mac.environ)
    assert mac.build_of_current() == (merged, True)
    assert (mac.home / "main" / "current" / SKILL).read_bytes() == MERGED
    done = ended.read(mac.home)
    assert done is not None
    assert (done.done, done.commit) == (True, merged)


def test_a_merge_of_lem_moves_only_its_own_clone_and_the_main_checkout_reaches_no_session(
    tmp_path: Path,
) -> None:
    mac = mac_of(tmp_path)
    running_main(mac)
    checkout = mac.repo.checkout
    run_git(checkout, "checkout", "--quiet", "-b", "fix/x")
    (checkout / SKILL).write_bytes(EDITED)
    head = run_git(checkout, "rev-parse", "HEAD")
    (checkout / ".lem").mkdir()
    tasks.create(places.state_of(checkout), FOOTER)
    merged = mac.repo.outside_commit("main", {SKILL: MERGED})
    end = after_merge.followed(
        places.workspace(checkout), FOOTER.task.slug, mac.environ
    )
    assert end is not None
    assert (end.done, end.commit) == (True, merged), end.why
    plugin = main_plugin.of_main(mac.home)
    assert plugin is not None
    assert (plugin.folder / SKILL).read_bytes() == MERGED
    assert run_git(checkout, "rev-parse", "--abbrev-ref", "HEAD") == "fix/x"
    assert run_git(checkout, "rev-parse", "HEAD") == head
    assert (checkout / SKILL).read_bytes() == EDITED


def test_lem_use_names_main_only_after_a_whole_move_and_goes_back_whatever_main_is(
    tmp_path: Path,
) -> None:
    mac = mac_of(tmp_path, BREAKS)
    with pytest.raises(Refusal) as refused:
        use.to_main(mac.environ)
    assert refused.value.code == "main-move"
    assert switch.runs(str(mac.home)) == switch.RELEASE
    mac.uv.write_text(WORKS, encoding="utf-8")
    used = use.to_main(mac.environ)
    first = run_git(mac.repo.checkout, "rev-parse", "HEAD")
    assert (used.runs, used.commit) == (switch.MAIN, first)
    assert switch.runs(str(mac.home)) == switch.MAIN
    (mac.home / "main" / "current").unlink()
    use.to_release(mac.environ)
    assert switch.runs(str(mac.home)) == switch.RELEASE
