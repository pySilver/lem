"""The merge page gets its verdict and its checks from Lem (task 3 of
`docs/plans/2026-12-12-explainers-for-criteria-and-merge-only.md`, criterion 9): the lines Lem
gives the page's builder open with the verdict, `Not green:` and each reason on a line of its
own, and one line of the checks on record that names a failed command's exit and holds no
command and no output line; `lem land explainer --made` keeps no page whose drafts leave out the
verdict, a reason or the checks line (`explainer-verdict`), and keeps the page whose drafts copy
them all.

The command's end runs as `lem land explainer SLUG --tip TIP --made` runs it
(`explainer_end.run`), with what it reads of git (the worktree's tip) and the reasons that keep
the request from green given, as the landing's world would give them."""

import html
import io
from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace
from PIL import Image

from lem.app.landing import (
    explainer_end,
    explainer_files,
    explainer_given,
    explainer_inputs,
    explainer_made,
    explainer_open,
    explainer_round,
)
from lem.app.landing.explainer_page import Ended
from lem.kernel.errors import Refusal
from lem.records.landing.checks import Outcome
from lem.store import places, tasks
from unit.landing.worlds import CHECKED, MOMENT, PREPARED, TIP, task
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.record import Record

# What keeps the request from green, as the landing's world gives it.
REASONS = ("the criteria changed after the personas' read", "a check failed")
# The second of two commands failed, with an exit no other line holds.
EXIT = 7
COMMAND = "/Users/someone/shop/.venv/bin/python -I -B tests --level unit"
LAST = "FAILED /Users/someone/shop/tests/unit/test_export.py::test_gift_note"
OUTCOMES = (
    Outcome(
        command="ruff check",
        exit=0,
        last="All checks passed!",
        output="1.txt",
        passed=True,
    ),
    Outcome(command=COMMAND, exit=EXIT, last=LAST, output="2.txt", passed=False),
)
PAGE = "<!DOCTYPE html>\n<html><body><main><pre>{0}</pre></main></body></html>\n"


def landed(space: places.Workspace) -> Record:
    """A task in its landing, its checks on record with the second command failed."""
    checked = replace(CHECKED, outcome="red", outcomes=OUTCOMES)
    return tasks.create(
        space.state, task("landing", **{**PREPARED, "checked": checked})
    )


def seen_of(
    space: places.Workspace, record: Record, worktree: Path
) -> explainer_round.Seen:
    """What `lem land explainer` reads for the task of `record`, with the worktree's tip
    `TIP`, as git would give it, and the skill of the explainer where Claude Code reads it."""
    return explainer_round.Seen(
        record=record,
        state=space.state,
        folder=places.task_folder(space.state, record.task.slug),
        worktree=worktree,
        tip=TIP,
        skill=True,
        now=MOMENT,
    )


def drafted(folder: Path, text: str) -> explainer_made.Drafts:
    """The builder's drafts of the page of `TIP` with `text` copied in: the page, its Markdown
    version and its picture."""
    drafts = explainer_made.drafts_of(folder, TIP)
    drafts.page.parent.mkdir(parents=True, exist_ok=True)
    drafts.page.write_text(PAGE.format(html.escape(text)), encoding="utf-8")
    drafts.markdown.write_text(f"# The merge page\n\n{text}", encoding="utf-8")
    picture = io.BytesIO()
    Image.new("RGB", (8, 4), "white").save(picture, "PNG")
    assert drafts.picture is not None
    drafts.picture.write_bytes(picture.getvalue())
    return drafts


def test_criterion_9_the_merge_page_holds_the_verdict_and_the_checks_lem_gives_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    space = workspace(tmp_path / "shop")
    record = landed(space)
    seen = seen_of(space, record, tmp_path / "worktree")
    monkeypatch.setattr(explainer_round, "seen_of", lambda _space, _record: seen)
    monkeypatch.setattr(
        explainer_open, "reasons", lambda _space, _record, _now: REASONS
    )
    given = explainer_given.text_of(record, "agent", REASONS)
    lines = given.splitlines()
    assert "Not green:" in lines
    verdict = lines.index("Not green:")
    assert lines[verdict + 1 : verdict + 1 + len(REASONS)] == list(REASONS)
    (checks,) = (line for line in lines if f"exit {EXIT}" in line)
    assert all(COMMAND not in line and LAST not in line for line in lines)
    landing_round = explainer_inputs.landing_round(record)
    page = explainer_files.page_path(seen.folder, TIP)
    for left in ("Not green:", *REASONS, checks):
        drafts = drafted(seen.folder, given.replace(left, ""))
        with pytest.raises(Refusal) as refused:
            explainer_end.run(
                space, record, Ended(tip=TIP, drafts=drafts), landing_round
            )
        assert refused.value.code == "explainer-verdict", left
        assert not page.exists()
    drafts = drafted(seen.folder, given)
    explainer_end.run(space, record, Ended(tip=TIP, drafts=drafts), landing_round)
    assert page.is_file()
