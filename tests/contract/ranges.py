"""One repository for a story of a range's commits, on real git through Lem's CLI adapter and on
git's model (`tests/fakes/git.py`), so that the same case holds both: a commit of `FILES` on
`main`, the port that reads it, and a commit of more files on that branch
(`test_commit_bodies.py`, `test_removed_lines.py`)."""

from typing import TYPE_CHECKING, Protocol

from fakes.git import ModelGit
from fakes.repo import RealRepo, git_env, run_git, write
from lem.adapters import git_cli
from lem.ports.place import Place

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.git_changes import GitChanges

FILES = {"README.md": b"The login.\n", "login.py": b"enabled = True\n"}
# The two places a story runs on, as a case's parameter names them.
KINDS = ("git", "model")


class Repository(Protocol):
    """A repository with one commit of `FILES` on `main`, the port that reads it, and a
    commit of files on its branch."""

    @property
    def where(self) -> Path: ...
    @property
    def port(self) -> GitChanges: ...

    def commit(self, files: dict[str, bytes | None], message: str) -> str: ...


class Real:
    """Real git, read through Lem's CLI adapter."""

    def __init__(self, folder: Path) -> None:
        self.repo = RealRepo.init(folder, FILES)
        self.where = self.repo.checkout
        self.port: GitChanges = git_cli.bind(
            Place(checkout=self.where, home=folder, environ=git_env())
        )

    def commit(self, files: dict[str, bytes | None], message: str) -> str:
        """A commit of `files` (None removes one) with `message`, and its sha."""
        write(self.where, files)
        run_git(self.where, "add", "--all")
        run_git(self.where, "commit", "--quiet", "--message", message)
        return run_git(self.where, "rev-parse", "HEAD")


class Model:
    """Git's model of `tests/fakes/git.py`."""

    def __init__(self, folder: Path) -> None:
        self.where = folder / "checkout"
        self.git = ModelGit.init(self.where, dict(FILES))
        self.port: GitChanges = self.git

    def commit(self, files: dict[str, bytes | None], message: str) -> str:
        """A commit of `files` (None removes one) with `message`, and its sha."""
        write(self.where, files)
        made = self.git.commit(self.where, message, tuple(files))
        assert isinstance(made, str), made
        return made


def made(kind: str, folder: Path) -> Repository:
    """The story's repository in `folder`, on real git or on git's model."""
    return Real(folder) if kind == "git" else Model(folder)


def tip_of(repository: Repository) -> str:
    """The commit `main` is at now."""
    return repository.port.heads(repository.where)["main"]
