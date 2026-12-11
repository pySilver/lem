"""The plugin a task's session loads: `lem session open` gives the harness the app's own folder
of the plugin's files (`paths.root`), which Claude Code's launch line names in `--plugin-dir`
where the project loads no installed plugin. The choice between that folder and an installed
plugin is the adapter's, held by the contract cases of `tests/contract/test_harness.py`."""

from typing import TYPE_CHECKING

from fakes.harness import FakeHarness
from fakes.records import MOMENT
from lem.app.sessions import opening
from lem.kernel import paths
from unit.sessions.world import SLUG, here_of, made

if TYPE_CHECKING:
    from pathlib import Path


def test_a_tasks_session_names_the_apps_own_plugin_folder(tmp_path: Path) -> None:
    harness = FakeHarness()
    here = here_of(tmp_path / "shop", harness=harness)
    made(here, status="shaping")
    opening.open_session(here, SLUG, "new", None, MOMENT)
    [(_, _, checkout, plugin_dir)] = harness.launches
    assert checkout == here.where.checkout
    assert plugin_dir == paths.root()
