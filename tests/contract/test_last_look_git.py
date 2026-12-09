"""The owner's last look on real git (criteria 3 and 5 of
`docs/plans/2026-12-09-second-look-opens-with-what-changed.md`): after a force push and git's
clean-up the commit of his last look is no longer in the repository, and the page's builder gets
the one line that says so; a teammate's merge of the base into the task's branch makes the
command `git range-diff --remerge-diff`, and the range is one git runs.

Git runs with the test's own environment (`fakes/repo.py`), in a throwaway repository."""

from typing import TYPE_CHECKING

from fakes.records import MOMENT
from fakes.repo import git_env, run_git, write
from lem.adapters.git_cli import GitCli
from lem.app.landing import explainer_files, explainer_looks, explainer_since
from lem.model.landing import explainer
from lem.records.landing.explainer import Look

if TYPE_CHECKING:
    from pathlib import Path


def committed(where: Path, name: str, body: bytes) -> str:
    """Commit the file `name` with `body` in `where`, and give the commit."""
    write(where, {name: body})
    run_git(where, "add", "--", name)
    run_git(where, "commit", "-q", "-m", f"change {name}")
    return run_git(where, "rev-parse", "HEAD")


def repository(tmp_path: Path) -> tuple[Path, str]:
    """A repository on `main` with one commit, and that commit."""
    where = tmp_path / "repo"
    where.mkdir()
    run_git(where, "init", "-q", "-b", "main")
    return where, committed(where, "README.md", b"one\n")


def looked(folder: Path, tip: str, base: str) -> None:
    """His look at the page of `tip` on `base`."""
    page = folder / explainer_files.named(tip, explainer.PAGE)
    page.parent.mkdir(parents=True)
    page.write_text("<html>his page</html>", encoding="utf-8")
    assert explainer_looks.written(folder, Look(tip=tip, base=base, at=MOMENT), page)


def test_criterion_5_a_commit_a_force_push_removed_gives_its_one_line(
    tmp_path: Path,
) -> None:
    where, base = repository(tmp_path)
    run_git(where, "switch", "-q", "-c", "report-dates")
    old = committed(where, "dates.py", b"first\n")
    run_git(where, "reset", "-q", "--hard", base)
    new = committed(where, "dates.py", b"second\n")
    run_git(where, "reflog", "expire", "--expire=now", "--all")
    run_git(where, "gc", "-q", "--prune=now")
    folder = tmp_path / "task"
    looked(folder, old, base)
    git = GitCli(environ=git_env())
    since = explainer_since.since(
        explainer_since.Repository(git, where), folder, new, base
    )
    assert since is not None
    assert since.range is None
    assert since.gone == (
        f"Lem cannot show what changed since your last look at {old[:7]}: that commit "
        "is no longer in the repository"
    )


def test_criterion_3_a_teammates_merge_of_the_base_adds_remerge_diff(
    tmp_path: Path,
) -> None:
    where, base = repository(tmp_path)
    run_git(where, "switch", "-q", "-c", "report-dates")
    old = committed(where, "dates.py", b"first\n")
    run_git(where, "switch", "-q", "main")
    moved = committed(where, "README.md", b"two\n")
    run_git(where, "switch", "-q", "report-dates")
    run_git(where, "merge", "-q", "--no-ff", "--no-edit", "main")
    new = committed(where, "dates.py", b"second\n")
    folder = tmp_path / "task"
    looked(folder, old, base)
    git = GitCli(environ=git_env())
    since = explainer_since.since(
        explainer_since.Repository(git, where), folder, new, moved
    )
    assert since is not None
    assert since.range == (
        f"git range-diff --remerge-diff {base}..{old} {moved}..{new}"
    )
    shown = run_git(where, *(since.range.split()[1:]))
    assert "change dates.py" in shown
