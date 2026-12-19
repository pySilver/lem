"""Lem takes the explainer page's picture at `--made` (`adapters/browser_picture.py`,
`app/landing/explainer_end.py`; `docs/plans/2026-12-18-page-builder-starts-its-browser.md`,
criteria 2 and 3).

Each row hands a builder's page in as `lem land explainer --made` does (`explainer_end.ended`),
with a stand-in browser under `LEM_APPS` that writes down its call and its process group.
Criterion 2, in every row: the browser runs with no window, a mock keychain and a profile inside
a throwaway folder; after the call no process of its group is left, and the folder is gone.
Criterion 3, in each row whose browser fails: Lem keeps no page and writes a give-up that names
the browser's own words and `lem doctor`; the first leaves the task as it was, so the page is
due again, and the second for the same tip and round holds the task blocked with that cause.
"""

import os
import signal
import tempfile
from functools import partial
from pathlib import Path
from typing import TYPE_CHECKING

import pytest
from PIL import Image

from lem.adapters import browser_picture, browser_programs
from lem.app.landing import (
    explainer_end,
    explainer_files,
    explainer_held,
    explainer_made,
    explainer_picture,
    explainer_round,
)
from lem.app.landing.explainer_page import Ended
from lem.kernel import clock
from lem.records.holds import Blocked
from lem.store import places, tasks
from unit.landing.worlds import PREPARED, TIP, task
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from lem.records.landing.explainer import Page

NOW = clock.now()
SLUG = "fix-the-login"
PROFILE = "--user-data-dir="
# What each stand-in does first: it writes down its process group (the group's leader, so its
# own id) and its call, one word a line.
CALLED = '#!/bin/sh\necho $$ > GROUP\nprintf "%s\\n" "$@" > CALL\n'
PICTURE = """for word in "$@"; do
  case "$word" in
    --screenshot=*) /bin/cp SHOT "${word#--screenshot=}" ;;
  esac
done
"""
# The last words of a real Google Chrome that could not start (the builder's run of task 1).
FAILED = "[1219/ERROR] Failed to create socket directory"
HELPER = f"/bin/sleep 60 &\necho '{FAILED}' >&2\nexit 21\n"
LOADING = "the page is still loading"
NO_END = f"echo '{LOADING}' >&2\n/bin/sleep 60\n"
ROWS = [
    pytest.param(
        PICTURE,
        None,
        None,
        id="an-exit-with-a-picture",
    ),
    pytest.param(
        HELPER,
        None,
        FAILED,
        id="an-exit-with-an-error-that-leaves-a-helper",
    ),
    pytest.param(
        NO_END,
        2.0,
        LOADING,
        id="no-end-within-the-limit",
    ),
]


def stand_in(apps: Path, script: str) -> tuple[Path, Path]:
    """Google Chrome in the folder of apps `apps` as a stand-in that runs `script` after it
    writes down its call; the files of its process group and of its call."""
    program = apps / browser_programs.CHROME
    program.parent.mkdir(parents=True)
    shot = apps / "shot.png"
    Image.new("RGB", (8, 4), "white").save(shot, "PNG")
    group, call = apps / "group", apps / "call"
    text = (CALLED + script).replace("GROUP", str(group)).replace("CALL", str(call))
    program.write_text(text.replace("SHOT", str(shot)), encoding="utf-8")
    program.chmod(0o755)
    return group, call


def handed_in(space: places.Workspace) -> Page:
    """`lem land explainer --made` of the builder's page of `TIP` and its Markdown version, each
    with the verdict and the checks line that `--made` holds, and no picture."""
    record = tasks.read(space.state, SLUG)
    folder = places.task_folder(space.state, SLUG)
    drafts = explainer_made.drafts_of(folder, TIP)
    drafts.page.parent.mkdir(parents=True, exist_ok=True)
    lines = "\n".join(explainer_held.held_lines(record, ()))
    drafts.page.write_text(
        f"<html><body><pre>{lines}</pre></body></html>\n", encoding="utf-8"
    )
    drafts.markdown.write_text(f"# The change\n\n{lines}\n", encoding="utf-8")
    seen = explainer_round.Seen(
        record=record,
        state=space.state,
        folder=folder,
        worktree=space.checkout / ".lem" / "worktrees" / SLUG,
        tip=TIP,
        skill=True,
        now=NOW,
    )
    return explainer_end.ended(seen, Ended(tip=TIP, drafts=drafts), 1, lambda: ())


def left(group: int) -> bool:
    """Whether a process of the group `group` is left; a left one is killed, so that no case
    leaves it running."""
    try:
        os.killpg(group, signal.SIGKILL)
    except ProcessLookupError:
        return False
    return True


def browser_left_nothing(group_file: Path, call_file: Path) -> None:
    """The stand-in's call had no window, a mock keychain and a profile inside a throwaway
    folder, which is gone, and no process of its group is left. The group comes first, so that
    a failed check leaves no process of it running."""
    assert not left(int(group_file.read_text(encoding="utf-8"))), "a process is left"
    call = call_file.read_text(encoding="utf-8").splitlines()
    assert "--headless=new" in call
    assert "--use-mock-keychain" in call
    (profile,) = (Path(word.removeprefix(PROFILE)) for word in call if PROFILE in word)
    temporary = Path(tempfile.gettempdir())
    assert profile.is_relative_to(temporary), profile
    throwaway = temporary / profile.relative_to(temporary).parts[0]
    assert throwaway != profile, "the profile is no folder inside a throwaway one"
    assert not throwaway.exists(), f"{throwaway} is left"


@pytest.mark.parametrize(("script", "limit", "words"), ROWS)
def test_lem_takes_the_picture_with_a_throwaway_profile_and_a_failed_one_is_a_give_up(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    script: str,
    limit: float | None,
    words: str | None,
) -> None:
    group, call = stand_in(tmp_path / "apps", script)
    monkeypatch.setenv(browser_programs.APPS_NAMED, str(tmp_path / "apps"))
    if limit is not None:
        taken = partial(browser_picture.picture_of, limit=limit)
        monkeypatch.setattr(browser_picture, "picture_of", taken)
    space = workspace(tmp_path / "shop")
    tasks.create(space.state, task(**PREPARED))
    folder = places.task_folder(space.state, SLUG)
    first = handed_in(space)
    browser_left_nothing(group, call)
    picture = explainer_picture.picture_path(folder, TIP)
    if words is None:
        assert first.made
        assert explainer_picture.picture_reads(picture)
        return
    assert not first.made
    assert not explainer_files.page_path(folder, TIP).exists(), "Lem kept the page"
    assert not picture.exists()
    assert words in (first.why or "")
    assert "lem doctor" in (first.why or "")
    assert tasks.read(space.state, SLUG).task.hold is None, "the first give-up blocks"
    handed_in(space)
    hold = tasks.read(space.state, SLUG).task.hold
    assert isinstance(hold, Blocked), "the second give-up leaves the task as it was"
    assert words in hold.why
