"""`branch.explainer` (criterion 9 of `docs/plans/2026-12-07-explainer-at-each-approval.md`): no
setting turns the explainer pages off. An old `branch.explainer = false` line in the developer's
own two files still loads for one release, and nothing reads it (a merge that is his still owes its
page)."""

from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from lem.app.landing import explainer_page, explainer_seen
from lem.kernel import clock
from lem.settings.places import LOCAL
from lem.store import places, tasks
from unit.landing.merges import opened
from unit.landing.worlds import READ, TIP
from unit.settings.given import committed, given, slug
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from pathlib import Path

LOCAL_NAME = ".lem/settings.local.toml"
HOME = "~/config/lem/settings.toml"
OFF = "[branch]\nexplainer = false\n"
SKILL = "plannotator-visual-explainer"


@pytest.mark.parametrize(
    ("place", "named_file"), [("local", LOCAL_NAME), ("home", HOME)], ids=slug
)
def test_criterion_9_an_old_line_still_loads(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, place: str, named_file: str
) -> None:
    committed(monkeypatch, {})
    found = given(tmp_path, team="[branch]\nbase = 'main'\n", **{place: OFF}).loaded()
    assert found.settings.branch.explainer is False
    assert found.sources["branch.explainer"] == named_file


def test_off_beside_his_land_keeps_both(tmp_path: Path) -> None:
    both = "[branch]\nland = 'owner'\nexplainer = false\n"
    found = given(tmp_path, team="[branch]\nland = 'agent'\n", local=both).loaded()
    assert (found.settings.branch.land, found.settings.branch.explainer) == (
        "owner",
        False,
    )


@pytest.mark.usefixtures("skill")
def test_criterion_9_the_old_line_does_nothing_a_merge_of_his_still_owes_its_page(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path / "shop")
    (where.checkout / LOCAL).write_text(OFF, encoding="utf-8")
    record = opened()
    landing = record.landing
    assert landing is not None and landing.proposed is not None
    call = replace(READ, verdict="call", why="A look of the owner's.", at=clock.now())
    tasks.create(where.state, replace(record, landing=replace(landing, reads=(call,))))
    task = record.task.slug
    seen = explainer_seen.seen_of(where.checkout, task)
    said = explainer_page.told(seen)
    assert (said.owed, said.why, said.tip) == (True, None, TIP)
    folder = places.task_folder(where.state, task)
    assert said.page == str(folder / "explainer" / TIP / "explainer.html")


@pytest.fixture
def skill(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A home whose Claude Code loads the explainer's skill."""
    home = tmp_path / "home"
    found = home / ".claude" / "skills" / SKILL / "SKILL.md"
    found.parent.mkdir(parents=True)
    found.write_text("# the skill\n", encoding="utf-8")
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.delenv("CLAUDE_CONFIG_DIR", raising=False)
    return home
