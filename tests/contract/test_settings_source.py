"""Where the team's file a landing reads comes from, in real git: the git port tells a name that
is not there from an object git cannot read (C119 at the port), the hook's reader and the app's
give the bytes of the same source (C121): the working file on the base or with no commit of the
file, else the commit of the base that origin's default names; and the files in the form of the
release before load (X027).

Each case makes a throwaway repository in `tmp_path`. A case whose base is not the checked-out
branch records origin's default branch, `main` (`with_origins_default`), as a clone does.
"""

import importlib.util
import re
import tomllib
from pathlib import Path
from typing import TYPE_CHECKING

import msgspec
import pytest

from fakes.repo import git_env, run_git, write
from lem.adapters.git_cli import GitCli
from lem.hooks import team_file
from lem.ports.faults import Unanswered
from lem.settings import base, load, places
from unit.store.before import BEFORE

if TYPE_CHECKING:
    from collections.abc import Callable

TEAM = ".lem/settings.toml"
# This repository, whose tag of the release before X027 reads.
ROOT = Path(__file__).resolve().parents[2]
TOML_BLOCK = re.compile(r"^```toml\n(.*?)^```", re.DOTALL | re.MULTILINE)


def team(*topics: str, base: str = "main", land: str = "agent") -> bytes:
    """A team's file that names `base`, who merges, and `topics`."""
    listed = msgspec.json.encode(topics).decode()
    return f"[branch]\nbase = '{base}'\nland = '{land}'\n[flow]\ntopics = {listed}\n".encode()


def repository(folder: Path, files: dict[str, bytes]) -> Path:
    """A main checkout on `main` in `folder`, with one commit of `files` and a README."""
    checkout = folder / "checkout"
    run_git(folder, "init", "--quiet", "--initial-branch=main", str(checkout))
    write(checkout, {"README.md": b"one\n", **files})
    run_git(checkout, "add", "--all")
    run_git(checkout, "commit", "--quiet", "--message", "the first commit")
    return checkout


def with_origins_default(checkout: Path) -> None:
    """Record origin's copy of `main` at `main`'s commit, and `main` as origin's default
    branch, as a clone of a repository whose default is `main` records them."""
    run_git(checkout, "update-ref", "refs/remotes/origin/main", "main")
    run_git(
        checkout, "symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/main"
    )


def lost(checkout: Path, rev: str) -> str:
    """Remove the loose object `rev` names from the repository, as a disk that lost it would,
    and give its id."""
    found = run_git(checkout, "rev-parse", rev)
    (checkout / ".git" / "objects" / found[:2] / found[2:]).unlink()
    return found


def off_the_base(folder: Path) -> Path:
    """A main checkout on the branch `other`, whose commit's file and working file hold a topic
    of their own, while `main`'s commit holds another."""
    checkout = repository(folder, {TEAM: team("money stays whole")})
    with_origins_default(checkout)
    run_git(checkout, "checkout", "--quiet", "-b", "other")
    write(checkout, {TEAM: team("the working file's own")})
    run_git(checkout, "commit", "--quiet", "--all", "--message", "a topic of its own")
    return checkout


def test_show_tells_a_name_that_is_not_there_from_an_object_git_cannot_read(
    tmp_path: Path,
) -> None:
    # C119 at the git port (decision 3): a missing ref or path is None, a lost blob or commit
    # raises
    checkout = off_the_base(tmp_path)
    git = GitCli(environ=git_env())
    assert git.show(checkout, "refs/heads/gone", TEAM) is None
    assert git.show(checkout, "refs/heads/main", "not-there.md") is None
    lost(checkout, f"refs/heads/main:{TEAM}")
    with pytest.raises(Unanswered):
        git.show(checkout, "refs/heads/main", TEAM)
    assert git.show(checkout, "refs/heads/main", "README.md") == b"one\n"
    commit = lost(checkout, "refs/heads/main")
    for rev in ("refs/heads/main", commit):
        with pytest.raises(Unanswered):
            git.show(checkout, rev, "README.md")
    assert git.show(checkout, "refs/heads/gone", TEAM) is None


def on_the_base(folder: Path) -> tuple[Path, bytes]:
    """HEAD on the base, with an edit of the working file: the working file counts."""
    checkout = repository(folder, {TEAM: team("the base's commit")})
    working = team("the working file")
    write(checkout, {TEAM: working})
    return checkout, working


def a_base_that_names_another(folder: Path) -> tuple[Path, bytes]:
    """`main`'s commit names `trunk` the base, and `trunk`'s commit holds a file of its own:
    `trunk`'s counts."""
    checkout = repository(folder, {TEAM: team("main's commit", base="trunk")})
    with_origins_default(checkout)
    run_git(checkout, "checkout", "--quiet", "-b", "trunk")
    held = team("trunk's commit", base="trunk")
    write(checkout, {TEAM: held})
    run_git(checkout, "commit", "--quiet", "--all", "--message", "trunk's own")
    run_git(checkout, "checkout", "--quiet", "-b", "feature")
    write(checkout, {TEAM: team("the working file")})
    return checkout, held


def no_commit_of_the_file(folder: Path) -> tuple[Path, bytes]:
    """No commit holds the file yet (an onboarding), HEAD on `feature`: the working file
    counts."""
    checkout = repository(folder, {})
    run_git(checkout, "checkout", "--quiet", "-b", "feature")
    working = team("the working file")
    write(checkout, {TEAM: working})
    return checkout, working


@pytest.mark.parametrize(
    "state", [on_the_base, a_base_that_names_another, no_commit_of_the_file]
)
def test_the_hooks_reader_and_the_apps_give_the_bytes_of_the_same_source(
    tmp_path: Path, state: Callable[[Path], tuple[Path, bytes]]
) -> None:
    # C121: in each state both readers give the bytes of the source the state names
    checkout, held = state(tmp_path)
    assert team_file.team_text(str(checkout)) == held
    assert base.team_text(checkout)[0] == held


def tagged(path: str) -> str:
    """The text of `path` at the tag of the release before; the test fails when the tag is
    not there."""
    return run_git(ROOT, "show", f"v{BEFORE}:{path}") + "\n"


def written_before(folder: Path) -> tuple[str, ...]:
    """The team's file `lem init` of the release before writes, for a machine with Codex and
    one without, made by that release's own template."""
    source = folder / "template_before.py"
    source.write_text(tagged("src/lem/app/init/template.py"), encoding="utf-8")
    spec = importlib.util.spec_from_file_location("template_before", source)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return tuple(module.written("main", codex) for codex in ("yes", "no"))


def texts_before(folder: Path) -> tuple[str, ...]:
    """Every settings text of the release before: its own team's file, each TOML block of its
    settings page, and the files its init writes."""
    blocks = TOML_BLOCK.findall(tagged("docs/settings.md"))
    return (tagged(TEAM), *blocks, *written_before(folder))


def loads_as(text: str, scope: places.Scope, folder: Path) -> None:
    """Load `text` as the file of `scope`, in a repository with no commit, and check that a
    value of it is in force from that file."""
    checkout = folder / "checkout"
    checkout.mkdir(parents=True)
    run_git(checkout, "init", "--quiet", "--initial-branch=main")
    home = folder / "config" / "lem"
    target = checkout / places.path_of(scope, home)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")
    environ = {"HOME": str(folder), "XDG_CONFIG_HOME": str(folder / "config")}
    found = load.settings_of(checkout, environ, home=home)
    assert places.named(scope, home, environ) in found.sources.values()


def test_the_settings_files_of_the_release_before_load_with_no_refusal(
    tmp_path: Path,
) -> None:
    # X027: each text of the tag vBEFORE loads with today's reader, as each file its tables
    # may stand in
    texts = texts_before(tmp_path)
    assert len(texts) >= len(("own", "block", "with codex", "without")), texts
    for number, text in enumerate(texts):
        tables = tomllib.loads(text)
        scopes = [
            scope
            for scope in places.Scope
            if all(scope in places.valid(table) for table in tables)
        ]
        assert scopes, f"text {number} has no file that takes all of {list(tables)}"
        for scope in scopes:
            loads_as(text, scope, tmp_path / f"{number}-{scope}")
