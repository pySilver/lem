"""The form of `handoff.md`: its own line, its five parts, and what a refusal names."""

from datetime import UTC, datetime

import pytest

from lem.app.sessions import handoff
from lem.app.sessions.handoff_parts import Changed
from lem.kernel.errors import Refusal

WHOLE = """task: gift-note · from build · written: 2026-11-25T10:07Z

## Settled

- the plan, docs/plans/x.md

## Open

none

## Next step

Land it.

## Failed

none

## Changed files

- `src/export.py`: committed in abc1234
"""


def test_a_handoff_in_its_form_says_its_phase_time_and_changed_files() -> None:
    assert handoff.form(WHOLE, "gift-note") == handoff.Form(
        task="gift-note",
        phase="build",
        written=datetime(2026, 11, 25, 10, 7, tzinfo=UTC),
        changed=(Changed(path="src/export.py", status="committed in abc1234"),),
    )
    commented = f"<!-- lem: old form -->\n{WHOLE}".replace(
        "## Open\n", "## Open\n<!-- what is open -->\n"
    )
    assert handoff.form(commented, "gift-note").phase == "build"


@pytest.mark.parametrize(
    ("text", "lacks"),
    [
        (WHOLE.replace("## Next step\n\nLand it.", "## Next step\n"), "## Next step"),
        (WHOLE.replace("## Failed", "## Failures"), "## Failed"),
        (WHOLE.replace("gift-note", "other-task"), "a first line"),
        (WHOLE.replace("from build", "from lunch"), "a first line"),
        (WHOLE.replace("## Failed", "```\n## Failed\n```"), "## Failed"),
        (WHOLE.replace("10:07Z", "10:07Z").replace("11-25", "02-31"), "a first line"),
        ("", "a first line"),
    ],
)
def test_what_a_handoff_lacks_is_named(text: str, lacks: str) -> None:
    with pytest.raises(Refusal) as refused:
        handoff.form(text, "gift-note")
    assert refused.value.code == "handoff-form"
    assert lacks in refused.value.why


def test_a_code_block_is_words_of_its_part_and_never_a_heading() -> None:
    fenced = WHOLE.replace("Land it.", "```\n## Not a heading\n```")
    assert handoff.form(fenced, "gift-note").phase == "build"
    longer = WHOLE.replace("Land it.", "````\n```\n## Not a heading\n```\n````")
    assert handoff.form(longer, "gift-note").phase == "build"


def test_a_code_block_that_never_closes_is_refused() -> None:
    with pytest.raises(Refusal) as refused:
        handoff.form(WHOLE.replace("Land it.", "```\nLand it."), "gift-note")
    assert refused.value.code == "handoff-form"
    assert "never closes" in refused.value.why


@pytest.mark.parametrize(
    ("changed", "found"),
    [
        ("none", ()),
        ("- none.", ()),
        (
            "- src/a.py: new\n* `b c.py`: changed",
            (("src/a.py", "new"), ("b c.py", "changed")),
        ),
    ],
)
def test_the_changed_files_are_a_path_and_a_status_a_line_or_none(
    changed: str, found: tuple[tuple[str, str], ...]
) -> None:
    text = WHOLE.replace("- `src/export.py`: committed in abc1234", changed)
    form = handoff.form(text, "gift-note")
    assert tuple((one.path, one.status) for one in form.changed) == found


@pytest.mark.parametrize(
    ("changed", "found"),
    [
        (
            (
                "- `src/lem/app/sessions/handoff_parts.py`, "
                "`tests/unit/sessions/test_handoff.py`: not committed"
            ),
            (
                ("src/lem/app/sessions/handoff_parts.py", "not committed"),
                ("tests/unit/sessions/test_handoff.py", "not committed"),
            ),
        ),
        (
            (
                "- `a.py` and `b.py` (in the worktree): added\n"
                "- the committed work: 1a2b3c4 and 5d6e7f8"
            ),
            (("a.py", "added"), ("b.py", "added")),
        ),
        ("- the committed work: 1a2b3c4 and 5d6e7f8", ()),
        ("none: every change is committed in 1a2b3c4", ()),
        ("- none (every file of this phase is in the task directory)", ()),
    ],
)
def test_the_changed_files_take_the_lines_sessions_write(
    changed: str, found: tuple[tuple[str, str], ...]
) -> None:
    """Several paths with one status, the committed work by its commits, and `none` with a
    reason (handoff-list-of-changed-files-one-rule)."""
    text = WHOLE.replace("- `src/export.py`: committed in abc1234", changed)
    form = handoff.form(text, "gift-note")
    assert tuple((one.path, one.status) for one in form.changed) == found


@pytest.mark.parametrize(
    "wrong", ["- src/a.py", "- some files", "- some files: changed"]
)
def test_a_line_with_no_path_no_commit_and_no_none_is_named_in_the_refusal(
    wrong: str,
) -> None:
    text = WHOLE.replace(
        "- `src/export.py`: committed in abc1234", f"{wrong}\n- b.py: new"
    )
    with pytest.raises(Refusal) as refused:
        handoff.form(text, "gift-note")
    assert refused.value.code == "handoff-form"
    assert f"these lines name none of them: {wrong!r}" in refused.value.why


def test_every_part_it_lacks_is_named_in_one_refusal() -> None:
    first = "task: gift-note · from build · written: 2026-11-25T10:07Z\n"
    with pytest.raises(Refusal) as refused:
        handoff.form(first, "gift-note")
    for part in ("Settled", "Open", "Next step", "Failed", "Changed files"):
        assert f"## {part}" in refused.value.why
