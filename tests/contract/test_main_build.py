"""Lem's own build of `main` on real git in a throwaway folder (the plan
fresh-lem-after-each-merge, task 3): a merge of Lem into `main` moves only Lem's own clone, never
the main checkout, whose branch, commit and edit not committed stay as they were, and a new
session's plugin reads the merge's files.

The case lays out Lem's home folder of the plan's "How it works" under `XDG_CONFIG_HOME` in its
own folder: a bare `origin` stands for Lem's repository on GitHub, `main/clone` is Lem's own clone
of it, and the `uv` that the move runs is a script of the case that ends with exit 0."""

import os
from dataclasses import dataclass
from typing import TYPE_CHECKING

from fakes.repo import RealRepo, run_git
from fixtures.board.ended import FOOTER
from lem.adapters import main_plugin
from lem.app.main_build import after_merge, clone
from lem.kernel import folders
from lem.store import places, tasks

if TYPE_CHECKING:
    from pathlib import Path

SKILL = "skills/lem/SKILL.md"
BEFORE = b"# Lem before the merge\n"
MERGED = b"# Lem of the merge abc1234\n"
EDITED = b"# the owner's edit on fix/x, not committed\n"
WORKS = "#!/bin/sh\nexit 0\n"


@dataclass(frozen=True)
class Mac:
    """Lem's repository, Lem's home folder, the `uv` the move runs, and the environment that
    names them."""

    repo: RealRepo
    home: Path
    uv: Path
    environ: dict[str, str]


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
