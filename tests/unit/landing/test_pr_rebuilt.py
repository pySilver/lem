"""What the pull request says of a built file Lem rebuilt at a rebase of its landing
(`app/landing/pr_rebuilt.py`, `pr_head.py`, `pr_sync.summary`; criteria 5 and 6 of
`docs/plans/2026-11-30-built-file-conflict-runs-its-build.md`): the line of each rebuilt file
with the command that ran, on a plain landing and on a conflicting one, and the account of a
conflicting round that names what a builder resolved and what Lem rebuilt."""

from msgspec.structs import replace

from lem.app.landing import pr_rebuilt, propose_made
from lem.records.landing.start import Based, Rebuilt, Resolution, Started
from unit.landing.proposals import small, with_landing
from unit.landing.test_propose import SMALL_NOTES, text_of
from unit.landing.worlds import BASE, CHECKED, MOMENT, OTHER, PROPOSED, PULL, TIP

BUILD = "npm --prefix tools/board-kit run build"
APP = "skills/lem/assets/vendor/board-app.js"
MAP = f"{APP}.map"
CARD = "tools/board-kit/controllers/card.js"
LINE = f"- {APP}: a conflict with the base, rebuilt by `{BUILD}`; its diff is the build's output"
MAP_LINE = (
    f"- {MAP}: written by `{BUILD}` at the rebuild of a conflict with the base; its diff is "
    "the build's output"
)
REBUILT = (
    Rebuilt(path=APP, command=BUILD),
    Rebuilt(path=MAP, command=BUILD, beside=True),
)
ROUND = Started(
    round=2, branch="docs/fix-the-login", base_ref="main", conflicting=True, at=MOMENT
)


def test_a_plain_landing_names_each_file_lem_rebuilt_with_the_command_that_ran() -> (
    None
):
    # criterion 5: the line reads the landing's record, so the command is the one that ran
    record = with_landing(small(), rebuilt=REBUILT, checked=CHECKED)
    text = text_of(record, SMALL_NOTES)
    assert text.startswith("**Green.**")
    assert f"\n\n{LINE}\n{MAP_LINE}\n\n" in text
    assert "its diff is the build's output" not in text_of(small(), SMALL_NOTES)


def test_a_conflicting_pull_request_rebuilt_by_lem_says_so_and_names_no_builder() -> (
    None
):
    # criterion 6: the resolution of the round is the rebuild of the recorded move
    record = with_landing(
        small(),
        started=ROUND,
        based=Based(
            tip=TIP, base=BASE, before=OTHER, carried=False, at=MOMENT, rebuilt=REBUILT
        ),
        resolution=Resolution(files=(APP, MAP), before=OTHER, after=TIP, base=BASE),
        rebuilt=REBUILT,
        checked=CHECKED,
    )
    made = propose_made.given(record, PROPOSED, (PULL, "docs/fix-the-login"))
    account = (
        f"rebased on main after the forge called it conflicting; one conflict in {APP}, "
        "rebuilt by Lem with the command the settings name"
    )
    said = propose_made.said(made)
    assert account in said
    assert "builder" not in said
    text = text_of(record, SMALL_NOTES)
    assert f"{account[0].upper()}{account[1:]}" in text
    assert "the checks passed again" in text
    assert f"\n\n{LINE}\n{MAP_LINE}" in text


def test_a_conflicting_round_names_what_a_builder_resolved_and_what_lem_rebuilt() -> (
    None
):
    landing = with_landing(small(), rebuilt=REBUILT).landing
    assert landing is not None
    rebuild = Based(
        tip=TIP, base=BASE, before=OTHER, carried=False, at=MOMENT, rebuilt=REBUILT[:1]
    )
    both = Resolution(files=(CARD, APP), before=OTHER, after=TIP, base=BASE)
    assert pr_rebuilt.resolved(replace(landing, based=rebuild), both) == (
        f"one conflict in {CARD}, resolved by a builder, and one conflict in {APP}, "
        "rebuilt by Lem with the command the settings name"
    )
    # a builder's resolution of a later move: an earlier round's rebuild does not count
    builder = replace(rebuild, rebuilt=())
    assert pr_rebuilt.resolved(replace(landing, based=builder), both) == (
        f"conflicts in 2 files, {CARD}, {APP}, resolved by a builder"
    )
    older = replace(rebuild, tip=OTHER)
    assert pr_rebuilt.resolved(replace(landing, based=older), both).endswith(
        "resolved by a builder"
    )
