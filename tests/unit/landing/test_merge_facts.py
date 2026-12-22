"""What the merge agent's brief gives in place of a `lem` command (`app/landing/merge_facts.py`,
`facts_of`): each review's own file, each decision with its story as `lem decisions list`
prints it, the path of each explainer page the pull request's text names, what must never go
wrong, and the bar file by its path, so that an agent whose shell runs in a sandbox, where
`lem decisions list` fails, runs no `lem` command for its read (criterion 2 of
`docs/plans/2026-12-14-merge-agent-reads-the-task-folder.md`).

The case runs on a workspace in the case's folder, `ModelGit` and `LocalForge`, with the record
of export-notes written over the shas the fake git made (`test_merge_authority.shop_of`), and
reads the facts as the brief writes them, as JSON."""

from typing import TYPE_CHECKING, Any

import msgspec
import pytest
from msgspec.structs import replace

from fakes.ports import fake_ports
from fakes.records import MOMENT
from lem.app.landing import frame, merge_facts, review_files
from lem.app.landing.world import gather
from lem.app.tasks import where
from lem.kernel import paths
from lem.model.landing import alike, filing_place, propose_jev
from lem.model.landing.explainer import FOLDER, PAGE
from lem.model.landing.item_names import Written, body
from lem.model.task import ending
from lem.records.landing.review import Filed, Finding, JevRead
from lem.store import places, tasks
from unit.landing.export_notes import SLUG
from unit.landing.proposals import picked
from unit.landing.test_merge_authority import TEAM, Shop, shop_of
from unit.landing.worlds import REVIEWED

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.record import Record

TOPIC = "The landing lets through a change that should not land."
SETTINGS = TEAM.format(land="agent") + f'\n[flow]\ntopics = ["{TOPIC}"]\n'
# The accepted answer of round 1, and its review file with one must-fix.
ANSWER = b'{"findings": [{"id": "r1.1", "severity": "must-fix"}]}\n'
MUST_FIX = "- r1.1 must-fix: `notes.md` drops the last note of the export.\n"
OWN_BAR = ".claude/agents/lem-builder.md"
# The owner's picks of his interview, whose line names the approved mockup (criterion 8 of
# `docs/plans/2026-12-14-clickable-mockup-before-the-yes.md`).
DIRECTIONS = "directions.md"
APPROVED = '- The approved mockup: `mockup-2.html` (his "it is right")\n'
# Round 1 calls r1.1 and r1.2 too small to file; Jev raises r1.1 to a `worth: later` item.
RAISED = Finding(
    id="r1.1",
    level="should",
    where="notes.py",
    title="The export keeps an empty note",
    what="An empty note is written as a blank line.",
    against="under",
    why="small",
)
OTHER = replace(
    RAISED, id="r1.2", where="export.py", title="A long name", what="It is long."
)
# The same defect with the record of a real use that its run cites as its last line.
CITATION = "task/scout-names-nearest-code-and-history#q1-20261207T215634Z"
CITED = replace(RAISED, what=f"{RAISED.what}\n\nReal use: {CITATION}")
ITEM = "docs/backlog/the-export-keeps-an-empty-note.md"
SIMILAR = "docs/backlog/a-kept-finding-comes-back.md"
# The finding a new landing numbers r1.1 again: another defect, which no item holds.
RENUMBERED = replace(OTHER, id="r1.1")


def key(finding: Finding) -> str:
    """The key Jev's reads of `finding` are kept by."""
    return alike.key_of(filing_place.defect_of(finding))


def raised_on(
    shop: Shop, raised: Finding, reads: tuple[JevRead, ...], *, over_again: bool
) -> None:
    """Export-notes whose tip adds the item of `raised`, r1.1, which a place of the record files
    as `worth: later`, with round 1's two findings under the bar and Jev's reads `reads`; with
    `over_again` the landing then started over, and its new round 1 saw RENUMBERED alone."""
    worktree = where.worktree(shop.space, SLUG)
    (worktree / ITEM).parent.mkdir(parents=True)
    written = Written(worth="later", added="2026-12-21", seen="Seen by round 1.")
    text = body(filing_place.defect_of(raised), written)
    (worktree / ITEM).write_text(text, encoding="utf-8")
    tip = shop.git.commit(worktree, "docs(backlog): an empty note", (ITEM,))
    assert isinstance(tip, str)
    record = shop.record
    landing = record.landing
    assert landing is not None and landing.proposed is not None
    reviewed = replace(REVIEWED, tip=tip, findings=(raised, OTHER), to_file=())
    filed = Filed(finding=raised.id, disposition="item", path=ITEM, worth="later")
    made = replace(
        landing,
        reviews=(reviewed,),
        filed=(filed,),
        jev=reads,
        pushed=tip,
        proposed=replace(landing.proposed, tip=tip),
    )
    found = replace(record, landing=made)
    if over_again:
        found = ending.started_over(found, "the base moved")
        assert found.landing is not None and found.landing.filed == ()
        fresh = replace(reviewed, findings=(RENUMBERED,))
        landed = replace(found.landing, phase=landing.phase, reviews=(fresh,))
        found = replace(found, landing=landed)
    tasks.update(shop.space.state, SLUG, lambda _: found, record.revision)


def laid_out(shop: Shop) -> Record:
    """Export-notes with round 1's review file beside its accepted answer, two decisions with
    their stories, the criteria's page and the merge page of its tip, and the directions whose
    line names the approved mockup, in its folder."""
    record = shop.record
    landing = record.landing
    assert landing is not None and landing.proposed is not None
    tip = landing.proposed.tip
    folder = places.task_folder(shop.space.state, SLUG)
    (folder / DIRECTIONS).write_text(APPROVED, encoding="utf-8")
    (folder / "reviews").mkdir(parents=True, exist_ok=True)
    (folder / "reviews" / "review-1.json").write_bytes(ANSWER)
    (folder / "reviews" / "review-1.md").write_text(MUST_FIX, encoding="utf-8")
    (folder / FOLDER / tip).mkdir(parents=True)
    (folder / FOLDER / "criteria-1.html").write_text("<p>Criteria</p>\n")
    (folder / FOLDER / tip / PAGE).write_text("<p>Merge</p>\n")
    reviewed = replace(REVIEWED, tip=tip, review=review_files.accepted_name(ANSWER))
    decided = (
        picked(1, "Which file", "the short one"),
        picked(2, "Which name", "the long one"),
    )
    made = replace(
        record,
        task=replace(record.task, decisions=decided),
        landing=replace(landing, reviews=(reviewed,)),
    )
    return tasks.update(shop.space.state, SLUG, lambda _: made, record.revision)


def brief_facts(shop: Shop) -> dict[str, Any]:
    """The facts of the brief of the proposed tip, as `merge_brief` writes them: JSON."""
    ports = fake_ports(shop.git, shop.forge)
    record = shop.record
    world = gather(ports, shop.space, record, MOMENT, fetch=False)
    context = frame.Context(
        ports=ports, workspace=shop.space, record=record, world=world
    )
    landing = record.landing
    assert landing is not None and landing.pull and landing.proposed
    found = merge_facts.facts_of(context, landing, (landing.pull, landing.proposed))
    return msgspec.json.decode(msgspec.json.encode(found))


def test_the_merge_brief_gives_the_review_files_decisions_pages_topics_and_bar(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    shop = shop_of(tmp_path, monkeypatch, SETTINGS, None)
    record = laid_out(shop)
    landing = record.landing
    assert landing is not None and landing.proposed is not None
    tip = landing.proposed.tip
    folder = places.task_folder(shop.space.state, SLUG)
    facts = brief_facts(shop)

    listed = facts.get("decisions_listed") or []
    assert [
        (one["state"], one["decision"]["id"], one["decision"]["story"]["case"])
        for one in listed
    ] == [
        ("taken", 1, ["1. One step.", "2. Another."]),
        ("taken", 2, ["1. One step.", "2. Another."]),
    ]
    # The key a brief of the release before gave alone keeps its value.
    assert facts["decisions"] == f"lem decisions list {SLUG}"
    assert facts.get("explainers") == [
        str(folder / FOLDER / "criteria-1.html"),
        str(folder / FOLDER / tip / PAGE),
    ]
    assert facts.get("topics") == [TOPIC]
    # Criterion 1's quote reads each review's own file, which the brief names too.
    assert facts.get("review_texts") == [str(folder / "reviews" / "review-1.md")]
    # The merge agent reads the approved mockup by the line of the task's directions.
    assert facts["files"].get("directions") == str(folder / DIRECTIONS)
    lems = paths.lasting(paths.root()) / "agents" / "lem-builder.md"
    assert facts.get("bar_file") == str(lems)

    own = shop.space.checkout / OWN_BAR
    own.parent.mkdir(parents=True)
    own.write_text("6. A defect outside your task is listed.\n", encoding="utf-8")
    assert brief_facts(shop).get("bar_file") == str(own)


@pytest.mark.parametrize(
    ("raised", "reads", "reason", "landings"),
    [
        pytest.param(
            RAISED,
            (JevRead(key=key(RAISED), score=0.89, at=MOMENT),),
            str(propose_jev.OVER_AT),
            1,
            id="raised-over-the-bar",
        ),
        pytest.param(
            RAISED,
            (
                JevRead(key=key(OTHER), score=0.95, at=MOMENT),
                JevRead(key=key(RAISED), path=SIMILAR, score=0.93, at=MOMENT),
                JevRead(key=key(RAISED), score=0.89, at=MOMENT),
                JevRead(key=key(RAISED), path=SIMILAR, score=0.93, at=MOMENT),
                JevRead(key=key(OTHER), score=0.95, at=MOMENT),
            ),
            str(propose_jev.OVER_AT),
            1,
            id="its-own-read-against-the-bar",
        ),
        pytest.param(
            CITED,
            (JevRead(key=key(CITED), score=0.89, at=MOMENT),),
            CITATION,
            1,
            id="its-record-of-a-real-use",
        ),
        pytest.param(
            CITED,
            (
                JevRead(key=key(CITED), score=0.89, at=MOMENT),
                JevRead(key=key(RENUMBERED), score=0.95, at=MOMENT),
            ),
            CITATION,
            2,
            id="its-record-after-the-landing-started-over",
        ),
    ],
)
def test_the_merge_brief_explains_an_item_jev_raised_with_its_finding_and_score(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    raised: Finding,
    reads: tuple[JevRead, ...],
    reason: str,
    landings: int,
) -> None:
    shop = shop_of(tmp_path, monkeypatch, SETTINGS, None)
    raised_on(shop, raised, reads, over_again=landings > 1)
    facts = brief_facts(shop)

    assert ITEM in facts["filed"]
    entries = facts.get("jev_raised") or []
    said = {
        "where": RAISED.where,
        "title": RAISED.title,
        "score": 0.89,
    }
    ids = [one.pop("finding") for entry in entries for one in entry["findings"]]
    # Its number; after a start over it is another finding's too, so more words follow it.
    assert [found.startswith(RAISED.id) for found in ids] == [True]
    assert [found == RAISED.id for found in ids] == [landings == 1]
    # The rule's words carry the record the finding cites, or for an item raised with none the
    # bar of `propose_jev.OVER_AT`.
    assert [
        (one["path"], one["findings"], reason in one["rule"]) for one in entries
    ] == [(ITEM, [said], True)]
