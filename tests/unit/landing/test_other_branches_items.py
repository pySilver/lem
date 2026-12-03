"""The items that other open tasks' branches add count as open items before an agent files one:
`lem land alike` names them with their task and text, `lem land file` holds a defect by one with
`--same SLUG:PATH` or a review's `open`, the review is told of them, the proposal lets a notes
line name one, and the pull request names the task that adds it
(`docs/plans/2026-11-29-builder-told-of-other-tasks.md`, task 2, criterion 6)."""

import dataclasses
from typing import TYPE_CHECKING

import msgspec
from msgspec.structs import replace

from fakes.forge import LocalForge
from fakes.git import ModelGit
from fakes.outside import FakeJudge
from fakes.ports import fake_ports
from lem.app.landing import (
    alike,
    alike_shelf,
    alike_words,
    backlog_elsewhere,
    frame,
    pr_outside,
    review_facts,
)
from lem.app.landing import filing as filing_act
from lem.app.tasks import where as places_of_tasks
from lem.kernel.errors import Refusal
from lem.model.landing import alike as same
from lem.model.landing import (
    alike_texts,
    elsewhere,
    filing,
    filing_flags,
    items,
    propose,
    propose_facts,
    propose_filed,
    review,
    review_due,
)
from lem.model.landing.filing_place import Shelf
from lem.model.landing.propose_facts import Facts
from lem.model.landing.propose_lines import FILED
from lem.model.landing.review_said import Outside, Said
from lem.ports.judge import Score
from lem.records.landing.review import Counts, Filed, Finding
from unit.landing.proposals import small, with_landing
from unit.landing.worlds import PREPARED, REVIEWED, TIP, task, world
from unit.task.spaces import made, workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app import wiring
    from lem.records.record import Record
    from lem.store.places import Workspace

OWN = "serve-restart"
OTHER = "red-check"
THIRD = "folder-check"
FOLDER = "docs/backlog"
ITEM = f"{FOLDER}/the-red-check-reads-a-folder-as-missing.md"
TITLE = "the red check reads a folder as missing"
WHERE = "src/check.py:red"
RUN = "The red check of `docs/` says the folder is missing, though it is there."
KEY = f"{OTHER}:{ITEM}"
DEFECT = items.Defect(where=WHERE, title=TITLE, what=RUN)


def text_of(run: str = RUN, worth: str = "later") -> str:
    """An item's whole text, with `run` as its body."""
    return f"---\nworth: {worth}\nwhere: {WHERE}\nadded: 2026-11-29\n---\n# {TITLE}\n\n{run}\n"


def lands(tmp_path: Path) -> tuple[ModelGit, Workspace]:
    """A checkout whose `main` is on origin, and the own task, landing. The model lays its
    files first, since it removes every other file of the checkout."""
    git = ModelGit.init(tmp_path, {"README.md": b"readme\n"})
    space = workspace(tmp_path)
    made(space, OWN, status="landing", branch=f"feat/{OWN}")
    return git, space


def cut(git: ModelGit, branch: str, files: dict[str, bytes]) -> str:
    """A local `branch` cut from origin's `main` as last fetched, with one commit of `files`."""
    parent = git.fetched["main"]
    tree = {**git.objects[parent].tree, **files}
    git.branches[branch] = git.store(tree, (parent,), f"change {', '.join(files)}")
    return git.branches[branch]


def other_task(
    git: ModelGit, space: Workspace, slug: str, text: str, status: str = "building"
) -> None:
    """Another task whose branch adds the item at `ITEM` with `text`."""
    made(space, slug, status=status, branch=f"feat/{slug}")
    cut(git, f"feat/{slug}", {ITEM: text.encode()})


def own_worktree(git: ModelGit, space: Workspace, files: dict[str, bytes]) -> None:
    """The own task's worktree, its branch one commit of `files` over origin's `main`."""
    cut(git, f"feat/{OWN}", files)
    path = places_of_tasks.worktree(space, OWN)
    git.worktree_add(space.checkout, path, f"feat/{OWN}", "main")
    (path / ".git").write_text("gitdir: elsewhere\n")


def ports_of(git: ModelGit, judge: FakeJudge) -> wiring.Ports:
    """The ports over the model, with Jev's scores `judge`."""
    return dataclasses.replace(fake_ports(git, LocalForge(remote=git)), judge=judge)


def told(space: Workspace, ports: wiring.Ports) -> alike.Told:
    """What `lem land alike` says of `DEFECT` for the own task."""
    shelved, said = alike_shelf.asked_of(space, OWN, DEFECT, ports)
    base = alike.Told(
        task=OWN,
        finding=alike_words.Finding(where=WHERE, title=TITLE),
        count=len(shelved.every()),
        named=(),
        next="",
    )
    return alike.told(base, shelved, said)


# `lem land alike`.


def test_alike_names_an_item_another_open_task_s_branch_adds_with_its_task_and_text(
    tmp_path: Path,
) -> None:
    git, space = lands(tmp_path)
    other_task(git, space, OTHER, text_of())
    own_worktree(git, space, {"src/serve.py": b"restart\n"})
    judge = FakeJudge(same={TITLE: (Score(score=0.9, path=KEY),)})
    said = told(space, ports_of(git, judge))
    assert said.count == 1
    assert said.named == (
        same.Alike(
            path=ITEM,
            title=TITLE,
            where=WHERE,
            worth="later",
            score=0.9,
            jev="Jev: 0.90",
            task=OTHER,
            text=text_of(),
        ),
    )
    assert said.next == alike.NAMED + alike.ELSEWHERE


def test_with_jev_not_asked_an_item_of_another_branch_is_read_with_its_task_and_text(
    tmp_path: Path,
) -> None:
    git, space = lands(tmp_path)
    other_task(git, space, OTHER, text_of())
    own_worktree(git, space, {"src/serve.py": b"restart\n"})
    said = told(space, ports_of(git, FakeJudge(key=False)))
    assert said.read == (
        alike.Listed(
            path=ITEM,
            title=TITLE,
            where=WHERE,
            worth="later",
            task=OTHER,
            text=text_of(),
        ),
    )
    assert said.next == alike.READ_THEM + alike.ELSEWHERE


def test_an_item_of_an_ended_task_is_left_out_and_with_no_other_task_nothing_changes(
    tmp_path: Path,
) -> None:
    git, space = lands(tmp_path)
    other_task(git, space, OTHER, text_of(), status="dropped")
    own_worktree(git, space, {"src/serve.py": b"restart\n"})
    assert backlog_elsewhere.others(git, space, OWN) == ()
    said = told(space, ports_of(git, FakeJudge()))
    assert (said.count, said.named, said.read) == (0, (), ())
    assert said.next == (
        "the backlog folder holds no item: judge the finding by the bar of rule 6"
    )


def test_one_path_on_the_own_tip_and_on_another_branch_with_two_texts_is_two_items(
    tmp_path: Path,
) -> None:
    git, space = lands(tmp_path)
    other_task(git, space, OTHER, text_of())
    mine = text_of("The red check of `src/` says the folder is missing.")
    own_worktree(git, space, {ITEM: mine.encode()})
    scores = (Score(score=0.6, path=ITEM), Score(score=0.9, path=KEY))
    said = told(space, ports_of(git, FakeJudge(same={TITLE: scores})))
    assert said.count == 2
    assert [(one.path, one.task, one.score, one.text) for one in said.named] == [
        (ITEM, OTHER, 0.9, text_of()),
        (ITEM, None, 0.6, None),
    ]


def test_one_path_on_two_other_branches_is_two_items(tmp_path: Path) -> None:
    git, space = lands(tmp_path)
    other_task(git, space, OTHER, text_of())
    theirs = text_of("The red check of `tests/` says the folder is missing.")
    other_task(git, space, THIRD, theirs)
    found = backlog_elsewhere.others(git, space, OWN)
    assert sorted((one.key, one.text) for one in found) == [
        (f"{THIRD}:{ITEM}", theirs),
        (KEY, text_of()),
    ]


def test_an_item_the_other_branch_s_merge_base_has_is_not_one_it_adds(
    tmp_path: Path,
) -> None:
    git = ModelGit.init(tmp_path, {ITEM: text_of().encode()})
    space = workspace(tmp_path)
    made(space, OWN, status="landing", branch=f"feat/{OWN}")
    made(space, OTHER, status="building", branch=f"feat/{OTHER}")
    cut(git, f"feat/{OTHER}", {ITEM: text_of("Another run.").encode()})
    assert backlog_elsewhere.others(git, space, OWN) == ()


# `lem land file`.


def other_shelf(*more: elsewhere.Elsewhere) -> Shelf:
    """The tip's folder with no item, and the item `red-check`'s branch adds, with `more`."""
    item = items.read(ITEM, text_of())
    assert item is not None
    found = elsewhere.Elsewhere(task=OTHER, entry=item, text=text_of())
    return Shelf(folder=FOLDER, elsewhere=(found, *more))


def defect(**fields: object) -> Finding:
    return replace(
        Finding(
            id="r1.1", level="nit", where=WHERE, title=TITLE, what=RUN, against="over"
        ),
        **fields,
    )


def reviewed_record(*found: Finding, filed: tuple[Filed, ...] = ()) -> Record:
    reviewed = replace(
        REVIEWED,
        findings=found,
        counts=Counts(outside=len(found)),
        to_file=tuple(one.id for one in found),
    )
    return task(**{**PREPARED, "reviews": (reviewed,), "filed": filed})


def test_file_holds_a_defect_by_another_task_s_item_with_same_and_records_the_task() -> (
    None
):
    record = reviewed_record(defect())
    flags = filing_flags.Flags(same=(f"r1.1={KEY}",))
    placed = filing.decide(record, world(), other_shelf(), flags)
    assert not isinstance(placed, Refusal)
    assert placed.writes == ()
    assert placed.filed == (
        Filed(
            finding="r1.1",
            disposition="same",
            path=ITEM,
            task=OTHER,
            line=(
                f"`{WHERE}`: {TITLE}; an open item holds it, `{ITEM}`, which the branch "
                f"of task {OTHER} adds"
            ),
        ),
    )
    bare = filing_flags.Flags(same=(f"r1.1={ITEM}",))
    assert getattr(filing.decide(record, world(), other_shelf(), bare), "code", "") == (
        "same"
    )


def test_a_review_s_open_names_another_task_s_item_and_file_holds_the_defect_by_it() -> (
    None
):
    record = reviewed_record(defect(open=KEY))
    placed = filing.decide(record, world(), other_shelf(), filing_flags.Flags())
    assert not isinstance(placed, Refusal)
    assert [(one.disposition, one.path, one.task) for one in placed.filed] == [
        ("same", ITEM, OTHER)
    ]
    ended = filing.decide(record, world(), Shelf(folder=FOLDER), filing_flags.Flags())
    assert not isinstance(ended, Refusal)
    assert [(one.disposition, one.task) for one in ended.filed] == [("item", None)]
    assert [write.path for write in ended.writes] == [ITEM]


def test_a_defect_held_by_another_task_s_item_waits_again_when_that_task_ended() -> (
    None
):
    held = Filed(finding="r1.1", disposition="same", path=ITEM, task=OTHER)
    record = reviewed_record(defect(), filed=(held,))
    assert record.landing is not None
    assert filing.waiting(record.landing) == ()
    kept = filing.decide(record, world(), other_shelf(), filing_flags.Flags())
    assert not isinstance(kept, Refusal) and kept.filed == ()
    again = filing.decide(record, world(), Shelf(folder=FOLDER), filing_flags.Flags())
    assert not isinstance(again, Refusal)
    assert [(one.disposition, one.path) for one in again.filed] == [("item", ITEM)]


def landed_shelf(worth: str = "later", own: frozenset[str] = frozenset()) -> Shelf:
    """The tip's folder once `red-check` landed and the own branch took the base: it holds
    the item at its path, and no open branch adds it; `own` are the paths the own branch
    adds."""
    item = items.read(ITEM, text_of(worth=worth))
    assert item is not None
    return Shelf(folder=FOLDER, paths=frozenset({ITEM}), shelved=(item,), own=own)


def test_a_defect_held_by_another_task_s_item_that_landed_does_not_wait_again() -> None:
    held = Filed(finding="r1.1", disposition="same", path=ITEM, task=OTHER)
    record = reviewed_record(defect(), filed=(held,))
    kept = filing.decide(record, world(), landed_shelf(), filing_flags.Flags())
    assert not isinstance(kept, Refusal)
    assert (kept.filed, kept.writes) == ((), ())
    mine = landed_shelf(own=frozenset({ITEM}))
    again = filing.decide(record, world(), mine, filing_flags.Flags())
    assert not isinstance(again, Refusal)
    assert [(one.disposition, one.path) for one in again.filed] == [("item", ITEM)]


def test_the_shelf_of_file_knows_the_items_the_own_branch_adds_and_not_a_landed_one(
    tmp_path: Path,
) -> None:
    landed = f"{FOLDER}/landed-before.md"
    git = ModelGit.init(tmp_path, {landed: text_of().encode()})
    space = workspace(tmp_path)
    record = made(space, OWN, status="landing", branch=f"feat/{OWN}")
    mine = f"{FOLDER}/the-serve-restart-loses-its-port.md"
    own_worktree(git, space, {mine: b"# mine\n", landed: b"# edited\n"})
    facing = world(base=git.fetched["main"], tip=git.branches[f"feat/{OWN}"])
    ports = ports_of(git, FakeJudge())
    context = frame.Context(ports=ports, workspace=space, record=record, world=facing)
    shelf = filing_act.shelf_of(context)
    assert shelf.own == frozenset({mine})
    assert shelf.paths >= {landed, mine}


def test_a_review_s_open_on_another_task_s_item_that_landed_holds_it_by_its_path() -> (
    None
):
    record = reviewed_record(defect(open=KEY))
    placed = filing.decide(record, world(), landed_shelf(), filing_flags.Flags())
    assert not isinstance(placed, Refusal)
    assert placed.writes == ()
    assert [(one.disposition, one.path, one.task) for one in placed.filed] == [
        ("same", ITEM, None)
    ]


def test_again_files_an_over_defect_whose_landed_item_says_no_beside_it() -> None:
    held = Filed(finding="r1.1", disposition="same", path=ITEM, task=OTHER)
    record = reviewed_record(defect(open=KEY), filed=(held,))
    flags = filing_flags.Flags(again=True)
    placed = filing.decide(record, world(), landed_shelf(worth="no"), flags)
    assert not isinstance(placed, Refusal)
    assert [(one.disposition, one.cites) for one in placed.filed] == [("item", ITEM)]
    assert [write.path for write in placed.writes] != [ITEM]


def test_an_item_beside_another_task_s_no_item_names_its_path_and_takes_another_name() -> (
    None
):
    item = items.read(ITEM, text_of(worth="no"))
    assert item is not None
    said_no = elsewhere.Elsewhere(task=OTHER, entry=item, text=text_of(worth="no"))
    shelf = Shelf(folder=FOLDER, elsewhere=(said_no,))
    record = reviewed_record(defect(open=KEY))
    placed = filing.decide(record, world(), shelf, filing_flags.Flags())
    assert not isinstance(placed, Refusal)
    assert [(one.disposition, one.cites) for one in placed.filed] == [("item", ITEM)]
    (write,) = placed.writes
    assert write.path != ITEM
    assert f"The same defect as `{ITEM}`, now over the bar." in write.text
    assert KEY not in write.text


def test_the_jev_same_refusal_names_another_task_s_item_with_its_task_and_text() -> (
    None
):
    item = items.read(ITEM, text_of())
    assert item is not None
    other = elsewhere.Elsewhere(task=OTHER, entry=item, text=text_of())
    found = same.named({KEY: 0.8}, (other.keyed(),))
    line = same.line_of("r1.1", TITLE, alike_texts.attached(found, (other,)))
    assert line == (
        f'r1.1 "{TITLE}": `{KEY}` "{TITLE}" (Jev: 0.80, worth: later), which the branch '
        f"of task {OTHER} adds, its text:\n{text_of().strip()}\n"
    )
    refused = same.refused((line,), OWN, elsewhere=True)
    assert refused is not None
    assert refused.fix == (
        f"read each item named, then run lem land file {OWN} again with, for each defect "
        "named, --same r1.1=PATH (--same r1.1=SLUG:PATH for an item that the branch of the "
        "task SLUG adds, as named here) when that item holds the defect, or --new r1.1 when "
        "it is a defect of its own"
    )


# The review.


def test_a_review_may_name_another_task_s_item_as_open_by_its_task_and_path() -> None:
    out = Outside(where=WHERE, title=TITLE, what=RUN, against="over", open=KEY)
    said = Said(
        attempt=1,
        tip=TIP,
        kind="read",
        answered=("claude",),
        lowered=(),
        careful=False,
        careful_why="it reaches no topic",
        outside=(out,),
    )
    fresh = task(**{**PREPARED, "reviews": (), "filed": ()})
    alone = review_due.Facts()
    assert getattr(review.decide(fresh, world(), said, alone), "code", "") == "outside"
    told_of = review_due.Facts(elsewhere=frozenset({KEY}))
    recorded = review.decide(fresh, world(), said, told_of)
    assert not isinstance(recorded, Refusal)
    assert [one.open for one in recorded.findings] == [KEY]


def test_the_review_is_told_of_each_item_of_another_branch_with_its_task_and_open(
    tmp_path: Path,
) -> None:
    git, space = lands(tmp_path)
    other_task(git, space, OTHER, text_of())
    found = backlog_elsewhere.others(git, space, OWN)
    seen = tuple(map(review_facts.Seen.elsewhere, found))
    assert msgspec.json.decode(msgspec.json.encode(seen)) == [
        {
            "path": ITEM,
            "where": WHERE,
            "title": TITLE,
            "task": OTHER,
            "open": KEY,
            "text": text_of(),
        }
    ]


# The proposal and the pull request.


def test_a_notes_line_that_names_another_task_s_item_passes_the_gate() -> None:
    line = f"- `{WHERE}`: {TITLE}; the open item `{ITEM}` of task {OTHER} holds it\n"
    alone = propose.decide(small(), world(), Facts(notes=line), "feat: the word")
    assert getattr(alone, "code", "") == "no-bar-call"
    passing = Facts(notes=line, elsewhere=frozenset({KEY}))
    proposed = propose.decide(small(), world(), passing, "feat: the word")
    assert not isinstance(proposed, Refusal)


def test_a_finding_held_by_another_task_s_item_is_lost_only_when_that_task_s_branch_drops_it() -> (
    None
):
    held = Filed(finding="r1.1", disposition="same", path=ITEM, task=OTHER)
    record = with_landing(small(), filed=(held,))
    assert propose_filed.gone(record, Facts(elsewhere=frozenset({KEY}))) is None
    third = Facts(elsewhere=frozenset({f"{THIRD}:{ITEM}"}))
    gone = propose_filed.gone(record, third)
    assert gone is not None and gone.code == "item-gone"
    assert propose_filed.gone(record, Facts(in_tip=frozenset({ITEM}))) is None


def test_a_finding_held_by_another_task_s_item_is_lost_when_the_own_branch_adds_the_path() -> (
    None
):
    held = Filed(finding="r1.1", disposition="same", path=ITEM, task=OTHER)
    record = with_landing(small(), filed=(held,))
    own = Facts(
        in_tip=frozenset({ITEM}),
        added=(propose_facts.Filing(path=ITEM, worth="later"),),
    )
    gone = propose_filed.gone(record, own)
    assert gone is not None and gone.code == "item-gone"


def test_a_finding_held_by_another_task_s_item_that_landed_on_the_base_is_kept() -> (
    None
):
    held = Filed(finding="r1.1", disposition="same", path=ITEM, task=OTHER)
    record = with_landing(small(), filed=(held,))
    landed = Facts(
        in_tip=frozenset({ITEM}),
        added=(propose_facts.Filing(path=f"{FOLDER}/another-item.md"),),
    )
    assert propose_filed.gone(record, landed) is None


def held_over_by_other() -> Record:
    """A record whose over-bar finding is held by the item `red-check`'s branch adds."""
    held = Filed(finding="r1.1", disposition="same", path=ITEM, task=OTHER)
    return reviewed_record(defect(), filed=(held,))


def test_an_own_tip_item_that_says_no_at_the_path_does_not_refute_another_task_s_item() -> (
    None
):
    facts = Facts(
        in_tip=frozenset({ITEM}),
        elsewhere=frozenset({KEY}),
        heads=(propose_facts.Filing(path=ITEM, worth="no"),),
        heads_elsewhere=(propose_facts.Filing(path=ITEM, worth="later", task=OTHER),),
    )
    assert propose_filed.refuted(held_over_by_other(), facts) is None


def test_a_finding_held_by_another_task_s_item_that_says_no_is_refuted() -> None:
    facts = Facts(
        elsewhere=frozenset({KEY}),
        heads_elsewhere=(propose_facts.Filing(path=ITEM, worth="no", task=OTHER),),
    )
    refused = propose_filed.refuted(held_over_by_other(), facts)
    assert refused is not None and refused.code == "item-refuted"
    assert refused.why.endswith(f"at the tip of the branch of task {OTHER}")
    third = Facts(
        elsewhere=frozenset({KEY}),
        heads_elsewhere=(propose_facts.Filing(path=ITEM, worth="no", task=THIRD),),
    )
    assert propose_filed.refuted(held_over_by_other(), third) is None
    item = items.read(ITEM, text_of(worth="no"))
    assert item is not None
    found = elsewhere.Elsewhere(task=OTHER, entry=item, text=text_of(worth="no"))
    assert found.head() == propose_facts.Filing(
        path=ITEM, title=TITLE, worth="no", task=OTHER
    )


def test_a_finding_held_by_another_task_s_item_that_landed_and_says_no_is_refuted() -> (
    None
):
    facts = Facts(
        in_tip=frozenset({ITEM}),
        heads=(propose_facts.Filing(path=ITEM, worth="no"),),
    )
    refused = propose_filed.refuted(held_over_by_other(), facts)
    assert refused is not None and refused.code == "item-refuted"
    assert refused.why.endswith("says `worth: no` at the tip")
    own = replace(facts, added=(propose_facts.Filing(path=ITEM, worth="no"),))
    assert propose_filed.refuted(held_over_by_other(), own) is None


def test_the_pull_request_s_line_for_a_finding_held_by_another_task_s_item_names_it() -> (
    None
):
    held = Filed(finding="r1.1", disposition="same", path=ITEM, task=OTHER)
    record = reviewed_record(defect(), filed=(held,))
    headed, seen = pr_outside.parts(record, Facts(elsewhere=frozenset({KEY})), "")
    assert headed[FILED] == [
        f"- `{ITEM}`: {TITLE} (the branch of task {OTHER} adds it)"
    ]
    assert seen == ()


def test_the_pull_request_s_line_names_no_task_once_that_task_landed_the_item() -> None:
    held = Filed(finding="r1.1", disposition="same", path=ITEM, task=OTHER)
    record = reviewed_record(defect(), filed=(held,))
    landed = Facts(in_tip=frozenset({ITEM}))
    headed, seen = pr_outside.parts(record, landed, "")
    assert headed[FILED] == [f"- `{ITEM}`: {TITLE}"]
    assert seen == ()


# The record.


def test_a_filed_place_of_the_old_form_reads_and_the_new_form_keeps_each_old_key() -> (
    None
):
    old = (
        b'{"finding":"r1.1","disposition":"same","path":"docs/backlog/x.md",'
        b'"line":"seen"}'
    )
    read = msgspec.json.decode(old, type=Filed)
    assert read.task is None
    assert msgspec.json.encode(read) == old
    written = msgspec.json.decode(
        msgspec.json.encode(replace(read, task=OTHER)), type=dict[str, str]
    )
    assert written == {**msgspec.json.decode(old, type=dict[str, str]), "task": OTHER}
