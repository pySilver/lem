"""A phase never ends with a probe of the task still there (`docs/plans/2026-12-12-no-clone-in-a-
task-folder.md`, criterion 4): `lem session next` refuses while one stands, with the fix
`lem probe remove SLUG`; and after an update of Lem the version guard lets `lem probe remove` of
the session's own task answer, only in the pane that still carries the task.

A probe is a folder `SLUG.probe-N` under `.lem/worktrees/`, which is all the hand-over reads; the
removal on real git is a contract case (`tests/contract/test_probes.py`).
"""

import json
from datetime import timedelta
from typing import TYPE_CHECKING

import pytest

from fakes.records import MOMENT
from lem import __main__ as entry
from lem.app.sessions import handing, log
from lem.app.sessions.acts import Open
from lem.app.sessions.handoff import HANDOFF
from lem.app.tasks.where import WORKTREES
from lem.kernel.errors import Refusal
from unit.sessions.terminal import CALLER
from unit.sessions.world import SLUG, here_of, made

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.sessions.here import Here

LATER = MOMENT + timedelta(hours=2)
PROBE = f"{SLUG}.probe-1"
HANDED_OFF = f"""task: {SLUG} · from build · written: 2026-11-25T11:00Z

## Settled
- the build is done

## Open
- none

## Next step
- land it

## Failed
- none

## Changed files
- none
"""


def opened(here: Here, session: str, at: timedelta = timedelta(0)) -> None:
    """An open of the task's session `session` in the build, `at` after the moment."""
    gone = Open(
        at=MOMENT + at,
        session=session,
        name=SLUG,
        phase="build",
        why="owner",
        workspace="W-1",
    )
    log.append(here.folder(SLUG), gone)


def test_session_next_refuses_while_a_probe_of_the_task_stands(tmp_path: Path) -> None:
    """The build ended on the record and its handoff is written, so the hand-over would open
    the landing; a probe of the task stands, so it refuses and opens nothing."""
    here = here_of(tmp_path / "shop")
    made(here, status="ready")
    opened(here, CALLER.id)
    (here.folder(SLUG) / HANDOFF).write_text(HANDED_OFF, encoding="utf-8")
    (here.where.lem / WORKTREES / PROBE).mkdir(parents=True)
    with pytest.raises(Refusal) as refused:
        handing.hand_on(here, SLUG, same=False, now=LATER)
    assert refused.value.code == "probe"
    assert PROBE in refused.value.why
    assert refused.value.fix == f"lem probe remove {SLUG}"
    assert len(log.read(here.folder(SLUG))) == 1
    (here.where.lem / WORKTREES / PROBE).rmdir()
    handed = handing.hand_on(here, SLUG, same=False, now=LATER)
    assert (handed.ended, handed.phase) == ("build", "land")


def test_after_an_update_probe_remove_answers_only_in_the_pane_that_carries_the_task(
    tmp_path: Path,
) -> None:
    """The session's plugin is of another release: its own `lem probe remove` answers, and
    once a fresh pane took the task over, the old pane's is refused as any other command."""
    here = here_of(tmp_path / "shop")
    made(here)
    opened(here, CALLER.id)
    plugin = tmp_path / "plugin"
    manifest = plugin / ".claude-plugin" / "plugin.json"
    manifest.parent.mkdir(parents=True)
    manifest.write_text(json.dumps({"name": "lem", "version": "0.0.1"}))
    environ = {
        "LEM_PLUGIN_ROOT": str(plugin),
        "LEM_TASK": SLUG,
        "AGTERM_SESSION_ID": CALLER.id,
    }
    argv = ["--repo", str(here.where.checkout), "probe", "remove", SLUG]
    assert entry.refusal(argv, environ) is None
    opened(here, "S-FRESH", timedelta(hours=1))
    refused = entry.refusal(argv, environ)
    assert refused is not None
    assert refused.refusal is not None
    assert refused.refusal.code == "version"
