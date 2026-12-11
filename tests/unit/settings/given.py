"""A checkout and a home folder for the cases of the settings: the four files written as a case
names them, the environment that points at the home, and the git that holds each base's team
file (`Committed`)."""

import re
from dataclasses import dataclass
from typing import TYPE_CHECKING

from fakes.repo import run_git
from lem.kernel import folders
from lem.settings import base, load
from lem.settings.places import HOME, LOCAL, MACHINE, TEAM

if TYPE_CHECKING:
    from pathlib import Path

    import pytest

    from fakes.command import Ran
    from lem.settings.load import Loaded

HEADS = "refs/heads/"
# The commit each branch of `Committed` is on.
TIP = "c0ffee0123456789"


@dataclass(frozen=True, kw_only=True)
class Given:
    """A main checkout on `main`, a real repository with no commit, and Lem's home folder:
    the reader of the team's file asks git for the base's committed file, and only a
    repository git can open answers "not there", so that the working file counts."""

    root: Path

    @property
    def checkout(self) -> Path:
        return self.root / "checkout"

    @property
    def home(self) -> Path:
        return self.root / "config" / "lem"

    @property
    def environ(self) -> dict[str, str]:
        return {
            "HOME": str(self.root),
            "XDG_CONFIG_HOME": str(self.root / "config"),
            "PATH": str(self.root / "bin"),
        }

    def write(
        self,
        team: str | None = None,
        local: str | None = None,
        home: str | None = None,
        machine: str | None = None,
    ) -> Given:
        """Write each file the case names; `team` "" is an empty team's file."""
        if home is not None or machine is not None:
            folders.home_marked(self.home)
        if not (self.checkout / ".git").exists():
            self.checkout.mkdir(parents=True, exist_ok=True)
            run_git(self.checkout, "init", "--quiet", "--initial-branch=main")
        for path, text in (
            (self.checkout / TEAM, team),
            (self.checkout / LOCAL, local),
            (self.home / HOME, home),
            (self.home / MACHINE, machine),
        ):
            if text is not None:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text)
        return self

    def loaded(self) -> Loaded:
        """The settings in force for the checkout."""
        return load.settings_of(self.checkout, self.environ)


@dataclass(frozen=True, kw_only=True)
class Committed:
    """The git the reader of the team's file asks: the team's file each branch of `files`
    holds in its newest commit, TIP; no other branch and no other file."""

    files: dict[str, bytes]

    def show(self, where: Path, rev: str, path: str) -> bytes | None:
        """The bytes of `path` in the branch `rev` names, or None."""
        if path != TEAM.as_posix():
            return None
        return self.files.get(rev.removeprefix(HEADS))

    def tip(self, where: Path, ref: str) -> str | None:
        """The commit of the branch `ref` names, or None."""
        return TIP if ref.removeprefix(HEADS) in self.files else None


def committed(monkeypatch: pytest.MonkeyPatch, files: dict[str, bytes]) -> None:
    """Put `Committed` with `files` in the place of the git the reader of the team's file
    makes when it gets none (`base.team_text`), which `load.team_of` and
    `landing.landing_of` never give it."""
    fake = Committed(files=files)
    monkeypatch.setattr(base, "GitCli", lambda **_: fake)


def given(root: Path, **files: str) -> Given:
    """A checkout with a team's file (empty unless named) and the other files named."""
    return Given(root=root).write(**({"team": ""} | files))


def slug(value: object) -> str:
    """A case's id of one parameter: its words in lower case, joined by hyphens."""
    words = re.findall(r"[a-z0-9]+", str(value).lower())
    return "-".join(words)[:40]


def refusal_of(ran: Ran) -> dict[str, str]:
    """The refusal a command printed; a case fails when it printed none."""
    found = ran.envelope().get("refusal")
    assert isinstance(found, dict), ran.stdout
    return found
