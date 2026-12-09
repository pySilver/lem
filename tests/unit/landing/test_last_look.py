"""The owner's last look at a task's merge page while the landing prepares a new proposal
(criteria 3, 4 and 5 of `docs/plans/2026-12-09-second-look-opens-with-what-changed.md`): a look
is written once, with a copy of the page he got; `lem land explainer` gives the page's builder
the newest look of another tip, with its base, its page and the `git range-diff` command from it,
`--remerge-diff` when a range holds a merge commit; a page that no question carried is no look;
and a look whose commit is gone gives the one line that says so.

The repository is `ModelGit`: base B, his last look at A on B, the base moved to C, and the new
tip D on C, each commit stored by the case."""

from datetime import timedelta
from typing import TYPE_CHECKING

from fakes.git import ModelGit
from fakes.records import MOMENT
from lem.app.landing import (
    explainer_files,
    explainer_looks,
    explainer_round,
    explainer_said,
    explainer_since,
    explainer_told,
)
from lem.model.landing import explainer, last_look
from lem.records.landing.explainer import Look
from unit.landing.worlds import PREPARED, task

if TYPE_CHECKING:
    from pathlib import Path

    from lem.model.landing.last_look import Since

PAGE = "<html><body>the page of his first look</body></html>"


class Repository:
    """Base B, A on B (his last look), C on B (the moved base) and D on C (the new tip)."""

    def __init__(self, checkout: Path) -> None:
        self.git = ModelGit.init(checkout, {"README.md": b"one\n"})
        self.checkout = checkout
        first = self.git.branches["main"]
        self.base = self.git.store({"README.md": b"two\n"}, (first,), "the base")
        self.tip = self.git.store(
            {"README.md": b"two\n", "a.py": b"a\n"}, (self.base,), "the change"
        )
        self.moved = self.git.store(
            {"README.md": b"three\n"}, (self.base,), "a teammate's change"
        )
        self.new = self.git.store(
            {"README.md": b"three\n", "a.py": b"b\n"}, (self.moved,), "the repair"
        )

    def since(self, folder: Path, tip: str | None = None) -> Since | None:
        """His last look for the page of the new tip, or of `tip`, on the moved base."""
        found = tip or self.new
        repository = explainer_since.Repository(self.git, self.checkout)
        return explainer_since.since(repository, folder, found, self.moved)


def sent_page(folder: Path, tip: str) -> Path:
    """The page of `tip` in the task's folder, as its builder made it."""
    page = folder / explainer_files.named(tip, explainer.PAGE)
    page.parent.mkdir(parents=True, exist_ok=True)
    page.write_text(PAGE, encoding="utf-8")
    return page


def looked(folder: Path, tip: str, base: str, after: timedelta) -> Path:
    """His look at the page of `tip` on `base`, `after` the case's moment."""
    look = Look(tip=tip, base=base, at=MOMENT + after)
    path = explainer_looks.written(folder, look, sent_page(folder, tip))
    assert path is not None
    return path


def test_criterion_3_the_builder_gets_his_last_look_and_the_range_diff_from_it(
    tmp_path: Path,
) -> None:
    repo = Repository(tmp_path / "checkout")
    folder = tmp_path / "task"
    looked(folder, repo.tip, repo.base, timedelta(0))
    since = repo.since(folder)
    assert since is not None
    copy = explainer_looks.looks_folder(folder) / since.look / explainer.PAGE
    assert (since.tip, since.base, since.page) == (repo.tip, repo.base, str(copy))
    assert copy.read_text(encoding="utf-8") == PAGE
    assert since.range == (
        f"git range-diff {repo.base}..{repo.tip} {repo.moved}..{repo.new}"
    )
    assert since.gone is None


def test_criterion_3_lem_land_explainer_names_the_last_look_to_the_builder(
    tmp_path: Path,
) -> None:
    repo = Repository(tmp_path / "checkout")
    folder = tmp_path / "task"
    looked(folder, repo.tip, repo.base, timedelta(0))
    since = repo.since(folder)
    seen = explainer_round.Seen(
        record=task("landing", **PREPARED),
        state=tmp_path,
        folder=folder,
        worktree=repo.checkout,
        tip=repo.new,
        skill=True,
        now=MOMENT,
        since=since,
    )
    said = explainer_round.told(seen)
    assert said.since == since
    assert since is not None
    following = explainer_said.owed_envelope(said, explainer_told.round_builder(said))
    assert following.following is not None
    assert since.page in following.following.paths
    assert f"as {since.range} shows it" in (following.following.why or "")


def test_criterion_3_a_merge_commit_in_a_range_adds_remerge_diff(
    tmp_path: Path,
) -> None:
    repo = Repository(tmp_path / "checkout")
    folder = tmp_path / "task"
    looked(folder, repo.tip, repo.base, timedelta(0))
    merged = repo.git.store(
        {"README.md": b"three\n", "a.py": b"c\n"},
        (repo.new, repo.moved),
        "Merge main into the task",
    )
    since = repo.since(folder, merged)
    assert since is not None
    assert since.range == (
        f"git range-diff --remerge-diff {repo.base}..{repo.tip} {repo.moved}..{merged}"
    )


def test_criterion_3_a_look_is_written_once_and_a_new_page_of_its_tip_leaves_it(
    tmp_path: Path,
) -> None:
    repo = Repository(tmp_path / "checkout")
    folder = tmp_path / "task"
    path = looked(folder, repo.tip, repo.base, timedelta(0))
    again = Look(tip=repo.tip, base=repo.moved, at=MOMENT)
    page = folder / explainer_files.named(repo.tip, explainer.PAGE)
    page.write_text("<html>a later round of the same tip</html>", encoding="utf-8")
    assert explainer_looks.written(folder, again, page) is None
    (kept,) = explainer_looks.kept(folder)
    assert kept.look == Look(tip=repo.tip, base=repo.base, at=MOMENT)
    assert (path.parent / explainer.PAGE).read_text(encoding="utf-8") == PAGE


def test_criterion_4_a_page_no_question_carried_is_a_first_look(
    tmp_path: Path,
) -> None:
    repo = Repository(tmp_path / "checkout")
    folder = tmp_path / "task"
    sent_page(folder, repo.tip)
    assert repo.since(folder) is None


def test_criterion_4_the_last_look_is_the_newest_look_of_another_tip(
    tmp_path: Path,
) -> None:
    repo = Repository(tmp_path / "checkout")
    folder = tmp_path / "task"
    later = repo.git.store(
        {"README.md": b"two\n", "a.py": b"later\n"}, (repo.tip,), "a gap closed"
    )
    looked(folder, repo.tip, repo.base, timedelta(0))
    looked(folder, later, repo.base, timedelta(minutes=5))
    looked(folder, repo.new, repo.moved, timedelta(minutes=9))
    since = repo.since(folder)
    assert since is not None
    assert (since.tip, since.base) == (later, repo.base)


def test_criterion_5_a_last_look_whose_commit_is_gone_gives_its_one_line(
    tmp_path: Path,
) -> None:
    repo = Repository(tmp_path / "checkout")
    folder = tmp_path / "task"
    looked(folder, repo.tip, repo.base, timedelta(0))
    del repo.git.objects[repo.tip]
    since = repo.since(folder)
    assert since is not None
    assert since.range is None
    assert since.gone == (
        f"Lem cannot show what changed since your last look at {repo.tip[:7]}: that "
        "commit is no longer in the repository"
    )
    said = explainer_said.Owed(task="report-dates", tip=repo.new, since=since)
    why = explainer_told.round_builder(said).why or ""
    assert f"the page opens with this line: {since.gone}." in why


def test_a_look_folder_is_named_by_its_moment_so_names_sort_as_moments() -> None:
    first = last_look.name_of(MOMENT)
    second = last_look.name_of(MOMENT + timedelta(microseconds=1))
    assert first < second
