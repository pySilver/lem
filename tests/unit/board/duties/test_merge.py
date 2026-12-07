"""The merges that are the board server's to make: the merge agent's `merge` and the owner's merge
that stands, never while the forge calls the request conflicting, a call waits on the forge or
this server runs the merge; the count of approved tasks that wait at each (the merge line); and
the wait of a merge that failed, which a new read ends."""

import json
from datetime import timedelta
from pathlib import Path
from typing import TYPE_CHECKING

import msgspec
import pytest
from msgspec.structs import replace

from fakes.records import MOMENT
from lem.addons.inbox import merges as inbox_merges
from lem.addons.inbox import payload, source
from lem.app.landing import merge, merge_count
from lem.app.owner import forge, looking
from lem.app.sessions import acts, log, waking
from lem.app.tasks import resume
from lem.board.duties import conflict
from lem.board.duties import merge as duty
from lem.board.duties.memory import Kept
from lem.kernel import clock
from lem.kernel.envelope import Envelope
from lem.kernel.errors import Refusal
from lem.model.criteria import contract
from lem.model.landing import merge_texts
from lem.model.owner import waiting
from lem.model.owner.looks import MergeBasis
from lem.records.holds import Parked
from lem.records.landing.checks import Checked
from lem.records.landing.merge import MergeIntent
from lem.records.landing.propose import Standing
from lem.records.landing.start import Started
from lem.store import steps, tasks
from unit.board.duties.world import duty_of, landing_of, looked, opened
from unit.landing.worlds import CHECKED
from unit.owner.looked import BASE, TIP, TREE, proposed, read, refused
from unit.sessions.world import here_of, made

if TYPE_CHECKING:
    from datetime import datetime

    from lem.app.sessions.here import Here
    from lem.model.landing.merge_asked import Asked
    from lem.records.record import Record

HOUR = MOMENT + timedelta(hours=1)
LOOK = forge.Look()
# A read of the proposed tip on a moved base, after the run on the base before it, that asks
# another round: Lem reads a base call only on a moved base (`merge_said.answered`).
MOVED = replace(
    read("merge"), base="d" * 40, base_tree="e" * 40, base_call="another round"
)


def asking(
    monkeypatch: pytest.MonkeyPatch, refusal: Refusal | None = None
) -> list[Asked]:
    """The merges the server asks for, each refused with `refusal` when one is named."""
    asked: list[Asked] = []

    def merged(
        folder: Path, slug: str, given: Asked, *, say: merge_count.Say
    ) -> Envelope:
        asked.append(given)
        if refusal is not None:
            raise refusal
        return Envelope(
            ok=True, outcome=msgspec.Raw(msgspec.json.encode({"commit": TIP}))
        )

    monkeypatch.setattr(merge, "run", merged)
    return asked


def ended(kept: Kept) -> None:
    """Wait for each merge the server started."""
    for run in kept.merging.values():
        run.join()


def standing_task(here: Here, slug: str, at: datetime = MOMENT) -> Record:
    """An open task whose owner's merge, refused for the base, stands for the proposed tip
    since `at`."""
    found = opened(
        here, slug, proposed=proposed(green=False, who="owner"), reads=(read("call"),)
    )
    digest = merge_texts.digest_of(
        merge_texts.reasons_now(found), contract.mark(found.task)
    )
    kept = Standing(tip=TIP, reasons_digest=digest, by_act="board", at=at)
    landing = replace(landing_of(found), standing=kept)
    return tasks.update(
        here.where.state, slug, lambda one: replace(one, landing=landing), 1
    )


@pytest.mark.parametrize(
    "peers", ["", "[peers]\nbeta = -1\n", '[peers]\nbeta = "bad"\n']
)
def test_the_merge_agents_merge_of_the_proposed_tip_is_the_servers(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, peers: str
) -> None:
    here = here_of(tmp_path)
    assert here.home is not None
    here.home.mkdir()
    (here.home / "machine.toml").write_text(peers)
    opened(here, "agent-merges", proposed=proposed(), reads=(read("merge"),))
    opened(here, "calls-owner", proposed=proposed(), reads=(read("call"),))
    opened(
        here,
        "owner-merges",
        proposed=proposed(green=False, who="owner"),
        reads=(read("merge"),),
    )
    asked = asking(monkeypatch)
    kept = Kept()
    duty.tick(duty_of(here, HOUR, kept))
    ended(kept)
    assert [(one.by, one.via, one.tip, one.standing) for one in asked] == [
        ("merger", "server", TIP, False)
    ]
    assert asked[0].subject == "Gift note"


KEEP = '[branch]\nbase = "main"\nhistory = "keep"\n'


def feature_of(here: Here, slug: str) -> None:
    """The open task `slug` made a feature: a landed part names it, and its `after` names
    the part, as `lem task open --part-of` leaves them."""
    made(here, "a-part", part_of=slug, status="landed")
    found = tasks.read(here.where.state, slug)

    def joined(record: Record) -> Record:
        return replace(record, task=replace(record.task, after=("a-part",)))

    tasks.update(here.where.state, slug, joined, found.revision)


@pytest.mark.parametrize("feature", [False, True])
def test_the_server_leaves_a_features_merge_to_the_owner(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, *, feature: bool
) -> None:
    here = here_of(tmp_path)
    opened(here, "the-feature", proposed=proposed(), reads=(read("merge"),))
    if feature:
        feature_of(here, "the-feature")
    asked = asking(monkeypatch)
    kept = Kept()
    duty.tick(duty_of(here, HOUR, kept))
    ended(kept)
    merged = [(one.by, one.tip) for one in asked]
    assert merged == ([] if feature else [("merger", TIP)])


@pytest.mark.parametrize(("feature", "subject"), [(False, None), (True, "Gift note")])
def test_where_the_history_keeps_commits_a_features_standing_merge_is_a_squash(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    *,
    feature: bool,
    subject: str | None,
) -> None:
    here = here_of(tmp_path)
    (tmp_path / ".lem" / "settings.toml").write_text(KEEP)
    standing_task(here, "stands")
    if feature:
        feature_of(here, "stands")
    asked = asking(monkeypatch)
    kept = Kept()
    duty.tick(duty_of(here, HOUR, kept))
    ended(kept)
    assert [(one.by, one.standing, one.subject) for one in asked] == [
        ("owner", True, subject)
    ]


def test_the_owners_merge_that_stands_is_carried_out_by_the_server(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    here = here_of(tmp_path)
    standing_task(here, "stands")
    asked = asking(monkeypatch)
    kept = Kept()
    duty.tick(duty_of(here, HOUR, kept))
    ended(kept)
    assert [(one.by, one.standing) for one in asked] == [("owner", True)]


def test_a_parked_approval_waits_for_resume_before_the_server_dispatches_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    here = here_of(tmp_path)
    found = standing_task(here, "stands")
    hold = Parked(since=MOMENT, words="wait for the owner")
    tasks.update(
        here.where.state,
        "stands",
        lambda one: replace(one, task=replace(one.task, hold=hold)),
        found.revision,
    )
    asked = asking(monkeypatch)
    board = duty_of(here, HOUR)
    intent = MergeIntent(tip=BASE, by="merger", via="server", at=HOUR)
    assert merge_count.waited(board.here, "other", intent, board.say).behind == ()
    duty.tick(board)
    ended(board.kept)
    assert asked == []

    resume.resumed(here.where.checkout, "stands")
    assert merge_count.waited(board.here, "other", intent, board.say).behind == (
        "stands",
    )
    duty.tick(board)
    ended(board.kept)
    assert [(one.by, one.standing, one.tip) for one in asked] == [("owner", True, TIP)]


def test_no_merge_while_the_forge_calls_it_conflicting_a_call_waits_or_it_runs(
    tmp_path: Path,
) -> None:
    here = here_of(tmp_path)
    found = opened(here, "x", proposed=proposed(), reads=(read("merge"),))
    assert duty.merger_of(found, LOOK, frozenset()) == "merger"
    looked(here, "x", forge.CONFLICTING)
    assert duty.merger_of(found, forge.read(here.where.state), frozenset()) is None
    assert duty.merger_of(found, LOOK, frozenset({"x"})) is None
    intent = MergeIntent(tip=TIP, by="merger", via="server", at=MOMENT)
    waiting = replace(found, landing=replace(landing_of(found), intent=intent))
    assert duty.merger_of(waiting, LOOK, frozenset()) is None


def test_a_failed_merge_waits_for_its_own_read_only(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    here = here_of(tmp_path)
    found = opened(here, "x", proposed=proposed(), reads=(read("merge"),))
    asked = asking(monkeypatch, Refusal("lock", "the merge lock is held", "wait"))
    kept = Kept()
    for minutes in (0, 1, 4):
        moment = HOUR + timedelta(minutes=minutes)
        monkeypatch.setattr(clock, "now", lambda at=moment: at)
        duty.tick(duty_of(here, moment, kept))
        ended(kept)
    assert len(asked) == 1
    newer = replace(read("merge"), at=HOUR)
    reads = landing_of(found).reads
    landing = replace(landing_of(found), reads=(*reads, newer))
    tasks.update(here.where.state, "x", lambda one: replace(one, landing=landing), 1)
    duty.tick(duty_of(here, HOUR + timedelta(minutes=4), kept))
    ended(kept)
    assert len(asked) == 2
    duty.tick(duty_of(here, HOUR + timedelta(minutes=9), kept))
    ended(kept)
    assert len(asked) == 3


def test_a_merge_that_ran_says_so_and_one_refused_says_why(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    here = here_of(tmp_path)
    goes = opened(here, "goes", proposed=proposed(), reads=(read("merge"),))
    asking(monkeypatch)
    kept = Kept()
    duty.tick(duty_of(here, HOUR, kept))
    ended(kept)
    assert kept.said["goes"].startswith("Merged: goes is on the base.")
    tasks.update(
        here.where.state,
        "goes",
        lambda one: replace(one, task=replace(one.task, status="landed")),
        goes.revision,
    )
    asking(monkeypatch, Refusal("github", "GitHub refused it", "the owner acts"))
    opened(here, "refused", proposed=proposed(), reads=(read("merge"),))
    duty.tick(duty_of(here, HOUR, kept))
    ended(kept)
    assert (
        kept.said["refused"]
        == "The merge did not go: GitHub refused it; the owner acts"
    )
    said = capsys.readouterr().err
    assert "lem serve: shop: Merged: goes is on the base." in said


def test_the_server_picks_a_passed_run_on_the_current_base_first(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    here = here_of(tmp_path)
    (tmp_path / ".lem" / "settings.toml").write_text('[branch]\nbase = "main"\n')
    refs: list[str] = []

    def head(_git: object, _where: Path, ref: str) -> str:
        refs.append(ref)
        return BASE

    monkeypatch.setattr(type(here.ports.git), "remote_head", head)
    monkeypatch.setattr(
        type(here.ports.git), "tree", lambda *_: read("merge").base_tree
    )
    checked = Checked(
        tip=TIP, tree=TIP, base=BASE, inputs="inputs", outcome="passed", at=HOUR
    )
    for slug, base in (("a-stale", TIP), ("z-current", BASE)):
        opened(
            here,
            slug,
            proposed=proposed(),
            reads=(read("merge"),),
            checked=replace(checked, base=base),
        )
    asking(monkeypatch)
    kept = Kept()
    duty.tick(duty_of(here, HOUR, kept))
    ended(kept)
    assert tuple(kept.merging) == ("z-current",)
    assert refs == ["main"]


def test_his_standing_merge_that_the_base_refuses_again_still_stands_in_its_line(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    here = here_of(tmp_path)
    standing_task(here, "stands")
    asking(
        monkeypatch, Refusal("base", "origin's base moved", "a read of the moved base")
    )
    kept = Kept()
    duty.tick(duty_of(here, HOUR, kept))
    ended(kept)
    assert kept.said["stands"] == (
        f"The owner's merge still stands for {TIP}, and Lem merges it when it may: origin's "
        "base moved; a read of the moved base"
    )


def test_a_github_refusal_calls_the_owner_even_with_standing_approval(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    here = here_of(tmp_path)
    standing_task(here, "stands")
    asking(
        monkeypatch,
        Refusal("github", "a required check failed", "the owner acts on GitHub"),
    )
    kept = Kept()
    duty.tick(duty_of(here, HOUR, kept))
    ended(kept)
    assert kept.said["stands"] == (
        "The merge did not go: a required check failed; the owner acts on GitHub"
    )


def test_a_base_back_at_the_checked_commit_releases_the_standing_merge(
    tmp_path: Path,
) -> None:
    here = here_of(tmp_path)
    found = standing_task(here, "stands")
    landing = replace(landing_of(found), refused=refused("lem", "base"))
    assert landing.checked is not None
    record = replace(found, landing=landing)
    basis = MergeBasis(base=landing.checked.base, tree=read("call").base_tree)
    assert duty.merger_of(record, LOOK, frozenset(), basis) == "owner"
    assert duty.merger_of(record, LOOK, frozenset(), replace(basis, base=TIP)) is None


def test_a_task_uses_its_recorded_destination_once_for_order_and_eligibility(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    here = here_of(tmp_path)
    (tmp_path / ".lem" / "settings.toml").write_text('[branch]\nbase = "stable"\n')
    found = standing_task(here, "stands")
    landing = landing_of(found)
    assert landing.checked is not None
    started = Started(round=1, branch="docs/stands", base_ref="main", at=MOMENT)
    resumed = replace(landing, refused=refused("lem", "base"), started=started)
    tasks.update(
        here.where.state,
        "stands",
        lambda one: replace(one, landing=resumed),
        found.revision,
    )
    refs: list[str] = []
    checked = landing.checked.base

    def head(_git: object, _checkout: Path, branch: str) -> str:
        refs.append(branch)
        return checked if branch == "main" else TIP

    monkeypatch.setattr(type(here.ports.git), "remote_head", head)
    monkeypatch.setattr(type(here.ports.git), "tree", lambda *_: read("call").base_tree)
    asked = asking(monkeypatch)
    kept = Kept()
    duty.tick(duty_of(here, HOUR, kept))
    ended(kept)
    assert [(one.by, one.standing) for one in asked] == [("owner", True)]
    assert refs == ["main"]


def changed(here: Here, slug: str, **fields: object) -> None:
    """The task `slug` on record with the task's `fields` over it."""
    found = tasks.read(here.where.state, slug)
    tasks.update(
        here.where.state,
        slug,
        lambda one: replace(one, task=replace(one.task, **fields)),
        found.revision,
    )


def test_a_stale_approval_holds_the_front_and_every_other_merge_waits_behind_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    here = here_of(tmp_path)
    (tmp_path / ".lem" / "settings.toml").write_text('[branch]\nbase = "main"\n')
    stale = standing_task(here, "a-stale")
    standing_task(here, "b-parked")
    changed(here, "b-parked", hold=Parked(since=MOMENT))
    standing_task(here, "d-stale", MOMENT + timedelta(minutes=1))
    landing = landing_of(stale)
    assert landing.checked is not None
    base = TIP
    assert landing.checked.base != base
    current = replace(landing.checked, base=base)
    opened(
        here, "z-ready", proposed=proposed(), reads=(read("merge"),), checked=current
    )
    monkeypatch.setattr(type(here.ports.git), "remote_head", lambda *_: base)
    monkeypatch.setattr(
        type(here.ports.git), "tree", lambda *_: read("merge").base_tree
    )
    sent: list[str] = []

    def wake(
        woken_here: Here, slug: str, aim: waking.Aim, now: datetime
    ) -> waking.Woken:
        sent.append(slug)
        act = acts.Wake(
            at=now, session="session", why=aim.why, head=aim.head, base=aim.base
        )
        log.reached(woken_here.folder(slug), act)
        return waking.Woken(
            task=slug,
            session="session",
            why=aim.why,
            woke=True,
            opened=False,
            say="woke",
        )

    monkeypatch.setattr(waking, "sent", wake)
    asking(monkeypatch)
    kept = Kept()
    for now in (HOUR, HOUR + timedelta(seconds=1)):
        duty.tick(duty_of(here, now, kept))
        ended(kept)
    assert sent == ["a-stale"]
    assert tuple(kept.merging) == ()

    changed(here, "a-stale", status="landed")
    duty.tick(duty_of(here, HOUR + timedelta(seconds=2), kept))
    ended(kept)
    assert sent == ["a-stale", "d-stale"]
    assert tuple(kept.merging) == ()

    changed(here, "d-stale", hold=Parked(since=HOUR))
    duty.tick(duty_of(here, HOUR + timedelta(seconds=3), kept))
    ended(kept)
    assert sent == ["a-stale", "d-stale"]
    assert tuple(kept.merging) == ("z-ready",)


@pytest.mark.parametrize(
    "stage", ["conflict", "moved-base", "rebasing", "red", "repairing"]
)
def test_the_merge_wait_count_keeps_standing_approval_until_rebase_checks_fail(
    tmp_path: Path, stage: str
) -> None:
    here = here_of(tmp_path)
    found = standing_task(here, "stands")
    landing = landing_of(found)
    if stage == "conflict":
        looked(here, "stands", forge.CONFLICTING)
    if stage == "moved-base":
        landing = replace(landing, refused=refused("lem", "base"))
    if stage in {"rebasing", "red", "repairing"}:
        found = replace(found, task=replace(found.task, status="landing"))
        landing = replace(landing, phase="preparing")
    if stage == "red":
        checked = Checked(
            tip=TIP, tree=TIP, base=TIP, inputs="inputs", outcome="red", at=HOUR
        )
        landing = replace(landing, checked=checked)
    if stage == "repairing":
        landing = replace(landing, checked=None, refused=refused("lem", "rule"))
    tasks.update(
        here.where.state,
        "stands",
        lambda one: replace(found, landing=landing),
        found.revision,
    )
    intent = MergeIntent(tip=TIP, by="merger", via="server", at=HOUR)
    board = duty_of(here, HOUR)
    waited = merge_count.waited(here, "merges", intent, board.say)
    assert (waited.waiting, waited.behind) == (
        (0, ()) if stage in {"red", "repairing"} else (1, ("stands",))
    )


def test_after_lems_base_refusal_the_server_merges_only_once_a_read_answers_it(
    tmp_path: Path,
) -> None:
    here = here_of(tmp_path)
    base = replace(refused("lem", "base"), by="merger")
    found = opened(here, "x", proposed=proposed(), reads=(read("merge"),), refused=base)
    assert duty.merger_of(found, LOOK, frozenset()) is None
    answered = replace(found, landing=replace(landing_of(found), refused=None))
    assert duty.merger_of(answered, LOOK, frozenset()) == "merger"
    again = replace(answered, landing=replace(landing_of(answered), reads=(MOVED,)))
    assert duty.merger_of(again, LOOK, frozenset()) is None
    github = replace(
        found, landing=replace(landing_of(found), refused=refused("github", "rule"))
    )
    assert duty.merger_of(github, LOOK, frozenset()) is None


def test_a_passed_run_on_the_base_of_a_read_that_asked_another_round_lets_the_server_merge(
    tmp_path: Path,
) -> None:
    here = here_of(tmp_path)
    found = opened(here, "x", proposed=proposed(), reads=(MOVED,))
    assert duty.merger_of(found, LOOK, frozenset()) is None
    run = replace(CHECKED, tip=TIP, base=MOVED.base)
    ran = replace(found, landing=replace(landing_of(found), checked=run))
    assert duty.merger_of(ran, LOOK, frozenset()) == "merger"


def test_a_failed_merge_waits_under_its_own_tip_and_read_and_a_wake_under_its_own_why(
    tmp_path: Path,
) -> None:
    here = here_of(tmp_path)
    found = opened(here, "x", proposed=proposed(), reads=(read("merge"),))
    key = duty.key_of(found)
    assert key == ("merge", "x", TIP, read("merge").at.isoformat())
    other = replace(proposed(), tip="e" * 40)
    moved = replace(found, landing=replace(landing_of(found), proposed=other))
    assert duty.key_of(moved) != key
    assert key != ("wake", "x", "queue")


def test_a_standing_merge_with_the_step_lock_held_tells_the_owner_to_wait(
    tmp_path: Path,
) -> None:
    here = here_of(tmp_path)
    standing_task(here, "stands")
    board = duty_of(here, HOUR)

    with steps.step(here.where.state, "stands", "merge-review", HOUR):
        duty.tick(board)
        ended(board.kept)

    line = board.kept.said["stands"]
    assert "lem land merge-review stands" in line
    assert "wait for it to end, then run lem land merge stands again" in line


def test_the_ledger_names_the_standing_merge_step_lock_test() -> None:
    path = Path(__file__).parents[3] / "ledger" / "fates" / "board-duties.tsv"
    row = "Duties.test_his_standing_merge_whose_step_lock_is_held_is_refused_with_land_s_line"
    (proof,) = (
        line.split("\t")[2]
        for line in path.read_text().splitlines()
        if line.split("\t")[0].endswith(row)
    )
    test = test_a_standing_merge_with_the_step_lock_held_tells_the_owner_to_wait
    assert proof == f"unit.board.duties.test_merge.{test.__name__}"


ONE = "1" * 40
TWO = "2" * 40
THREE = "3" * 40
FOUR = "4" * 40


def origin_of(monkeypatch: pytest.MonkeyPatch, here: Here) -> dict[str, str]:
    """Origin's base `main` as the fake git reads it: the commit at `head` and its tree at
    `tree`, which a case moves; first at ONE, whose tree no read covers."""
    (here.where.checkout / ".lem" / "settings.toml").write_text(
        '[branch]\nbase = "main"\n'
    )
    moved: dict[str, str] = {"head": ONE, "tree": "e" * 40}
    monkeypatch.setattr(type(here.ports.git), "remote_head", lambda *_: moved["head"])
    monkeypatch.setattr(type(here.ports.git), "tree", lambda *_: moved["tree"])
    return moved


def looks(here: Here, now: datetime, kept: Kept | None = None) -> Kept:
    """One tick of the merge duty and then the conflict duty, as the server runs them, with
    what the server keeps (a fresh memory when none is given)."""
    memory = kept or Kept()
    duty.tick(duty_of(here, now, memory))
    ended(memory)
    conflict.tick(duty_of(here, now, memory))
    return memory


def refused_wakes(here: Here, slug: str) -> list[tuple[str | None, str | None]]:
    """Each wake for `refused` of the task's session on record, with its head and base."""
    found = log.read(here.folder(slug))
    return [
        (act.head, act.base)
        for act in found
        if isinstance(act, acts.Wake) and act.why == "refused"
    ]


def refused_for_the_base(here: Here, slug: str, at: datetime = MOMENT) -> None:
    """Lem's refusal at `at` of the owner's merge of the task because the base moved, kept."""
    found = tasks.read(here.where.state, slug)
    kept = replace(refused("lem", "base"), at=at)
    landing = replace(landing_of(found), refused=kept)
    tasks.update(
        here.where.state,
        slug,
        lambda one: replace(one, landing=landing),
        found.revision,
    )


def test_an_approval_that_stands_is_woken_once_for_each_base_it_holds_the_front_on(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    here = here_of(tmp_path)
    origin = origin_of(monkeypatch, here)
    asking(monkeypatch)
    standing_task(here, "task-a")
    standing_task(here, "pr-123", MOMENT + timedelta(minutes=1))
    refused_for_the_base(here, "pr-123")
    answered = acts.Wake(
        at=MOMENT + timedelta(minutes=2), session="session-0", why="refused"
    )
    log.append(here.folder("pr-123"), answered)

    looks(here, HOUR)
    assert refused_wakes(here, "task-a") == [(TIP, ONE)]
    assert refused_wakes(here, "pr-123") == [(None, None)]

    changed(here, "task-a", status="landed")
    origin.update(head=TWO, tree="f" * 40)
    kept = looks(here, HOUR + timedelta(seconds=1))
    looks(here, HOUR + timedelta(seconds=2), kept)
    looks(here, HOUR + timedelta(seconds=3))
    assert refused_wakes(here, "pr-123") == [(None, None), (TIP, TWO)]

    origin.update(head=THREE)
    looks(here, HOUR + timedelta(seconds=4))
    assert refused_wakes(here, "pr-123") == [(None, None), (TIP, TWO), (TIP, THREE)]
    assert tuple(kept.merging) == ()


def test_one_duty_wakes_an_approval_that_stands_in_the_second_of_its_refusal(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    here = here_of(tmp_path)
    origin_of(monkeypatch, here)
    asking(monkeypatch)
    standing_task(here, "pr-123")
    refused_for_the_base(here, "pr-123", HOUR)
    kept = looks(here, HOUR)
    looks(here, HOUR + timedelta(minutes=1), kept)
    assert refused_wakes(here, "pr-123") == [(TIP, ONE)]


@pytest.mark.parametrize("kept_refusal", [True, False])
def test_an_approval_written_after_the_moment_of_the_tick_is_woken_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, *, kept_refusal: bool
) -> None:
    here = here_of(tmp_path)
    origin_of(monkeypatch, here)
    asking(monkeypatch)
    approved = HOUR + timedelta(seconds=5)
    standing_task(here, "pr-123", approved)
    if kept_refusal:
        refused_for_the_base(here, "pr-123", approved)
    looks(here, HOUR)
    kept = looks(here, HOUR + timedelta(seconds=20))
    looks(here, HOUR + timedelta(seconds=40), kept)
    assert refused_wakes(here, "pr-123") == [(TIP, ONE)]


def test_a_read_wake_for_a_base_leaves_the_wake_of_a_later_approval_for_that_base(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    here = here_of(tmp_path)
    origin_of(monkeypatch, here)
    asking(monkeypatch)
    found = opened(here, "pr-122", proposed=proposed(), reads=(read("merge"),))
    looks(here, HOUR)
    assert refused_wakes(here, "pr-122") == [(TIP, ONE)]

    approved = HOUR + timedelta(minutes=5)
    digest = merge_texts.digest_of(
        merge_texts.reasons_now(found), contract.mark(found.task)
    )
    kept = Standing(tip=TIP, reasons_digest=digest, by_act="board", at=approved)
    landing = replace(landing_of(found), standing=kept)
    tasks.update(
        here.where.state, "pr-122", lambda one: replace(one, landing=landing), 1
    )
    refused_for_the_base(here, "pr-122", approved)
    memory = looks(here, approved + timedelta(seconds=1))
    looks(here, approved + timedelta(seconds=2), memory)
    assert refused_wakes(here, "pr-122") == [(TIP, ONE), (TIP, ONE)]


def test_a_read_that_said_merge_on_an_older_base_wakes_its_session_once_the_base_rests(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    here = here_of(tmp_path)
    origin = origin_of(monkeypatch, here)
    asked = asking(monkeypatch)
    standing_task(here, "task-a")
    found = opened(here, "pr-122", proposed=proposed(), reads=(read("merge"),))

    looks(here, HOUR)
    assert refused_wakes(here, "pr-122") == []

    changed(here, "task-a", status="landed")
    origin.update(head=TWO, tree="f" * 40)
    kept = looks(here, HOUR + timedelta(seconds=1))
    looks(here, HOUR + timedelta(seconds=2), kept)
    looks(here, HOUR + timedelta(seconds=3))
    assert refused_wakes(here, "pr-122") == [(TIP, TWO)]
    assert asked == []

    origin.update(head=THREE, tree="9" * 40)
    looks(here, HOUR + timedelta(seconds=4))
    assert refused_wakes(here, "pr-122") == [(TIP, TWO), (TIP, THREE)]

    covers = replace(read("merge"), base=THREE, base_tree="9" * 40, at=HOUR)
    landing = replace(landing_of(found), reads=(read("merge"), covers))
    tasks.update(
        here.where.state, "pr-122", lambda one: replace(one, landing=landing), 1
    )
    origin.update(head=FOUR)
    looks(here, HOUR + timedelta(seconds=5))
    assert refused_wakes(here, "pr-122") == [(TIP, TWO), (TIP, THREE)]
    assert [(one.by, one.tip) for one in asked] == [("merger", TIP)]


def test_a_task_behind_the_front_or_whose_kept_read_calls_the_owner_gets_no_wake(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    here = here_of(tmp_path)
    origin = origin_of(monkeypatch, here)
    asking(monkeypatch)
    standing_task(here, "task-a")
    standing_task(here, "pr-124", MOMENT + timedelta(minutes=1))
    looks(here, HOUR)
    assert refused_wakes(here, "task-a") == [(TIP, ONE)]
    assert refused_wakes(here, "pr-124") == []

    changed(here, "task-a", status="landed")
    changed(here, "pr-124", status="landed")
    # pr-125's newest read calls the owner on an older base: it is kept on the base as it is
    # now, so the merge stays his, and no read of the merge agent is woken for.
    called = replace(
        read("call"), base="5" * 40, base_tree="6" * 40, at=HOUR - timedelta(minutes=1)
    )
    opened(here, "pr-125", proposed=proposed(), reads=(read("merge"), called))
    opened(here, "parked", proposed=proposed(), reads=(read("merge"),))
    changed(here, "parked", hold=Parked(since=MOMENT))
    opened(here, "the-feature", proposed=proposed(), reads=(read("merge"),))
    feature_of(here, "the-feature")
    opened(here, "pr-122", proposed=proposed(), reads=(read("merge"),))
    origin.update(head=TWO, tree="f" * 40)
    looks(here, HOUR + timedelta(seconds=1))
    assert refused_wakes(here, "pr-122") == [(TIP, TWO)]
    for slug in ("pr-125", "parked", "the-feature"):
        assert refused_wakes(here, slug) == []


def test_a_merge_of_the_merge_agents_takes_one_read_wake_when_the_base_moves(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Criterion 4: pull request 194 is green, its read on T1 says merge, and nothing makes the
    # merge the owner's. Origin's base is at ONE, whose tree the read does not cover.
    here = here_of(tmp_path)
    origin_of(monkeypatch, here)
    asked = asking(monkeypatch)
    opened(here, "pr-194", proposed=proposed(), reads=(read("merge"),))
    kept = looks(here, HOUR)
    looks(here, HOUR + timedelta(seconds=1), kept)
    looks(here, HOUR + timedelta(seconds=2))
    assert refused_wakes(here, "pr-194") == [(TIP, ONE)]
    assert asked == []
    assert merge_rows(here, "pr-194") == []


def merge_rows(here: Here, slug: str) -> list[str]:
    """The kinds of the task's rows of the owner's merge review and merge in what waits for
    him now."""
    rows = waiting.rows(looking.current(here, HOUR).looks, now=HOUR)
    return [
        row.kind for row in rows if row.task == slug and row.kind in {"review", "merge"}
    ]


def gap_called(here: Here, slug: str) -> None:
    """A careful task whose read on the base tree of `read` names a gap a builder closes, with
    no gap round yet, on record."""
    careful = replace(proposed(), careful=True)
    named = replace(read("call", why="Gap: add a test"), gap="add a test")
    opened(here, slug, proposed=careful, reads=(named,))


def test_a_gap_kept_through_a_move_wakes_its_session_once_for_each_tip_and_base(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Criterion 6: pull request 196 is careful, and its read on T1 calls for a gap a builder
    # closes, which is the session's step. Origin's base is at ONE, whose tree the read does
    # not cover. task-a holds the front of the merge line, so the base is not at rest: the
    # gap's builder reads no base, so the wake does not wait for it.
    here = here_of(tmp_path)
    origin = origin_of(monkeypatch, here)
    asked = asking(monkeypatch)
    standing_task(here, "task-a")
    gap_called(here, "pr-196")
    assert merge_rows(here, "pr-196") == []

    kept = looks(here, HOUR)
    looks(here, HOUR + timedelta(seconds=1), kept)
    looks(here, HOUR + timedelta(seconds=2))
    assert refused_wakes(here, "pr-196") == [(TIP, ONE)]
    assert asked == []

    origin.update(head=TWO, tree="f" * 40)
    looks(here, HOUR + timedelta(seconds=3))
    looks(here, HOUR + timedelta(seconds=4))
    assert refused_wakes(here, "pr-196") == [(TIP, ONE), (TIP, TWO)]


def test_a_gap_on_the_base_as_it_is_or_with_a_hold_gets_no_gap_wake(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # The session acts on the gap when it records the read on the base as it is: no wake. A
    # hold shows its own row.
    here = here_of(tmp_path)
    origin = origin_of(monkeypatch, here)
    asking(monkeypatch)
    gap_called(here, "covered")
    gap_called(here, "parked")
    changed(here, "parked", hold=Parked(since=MOMENT))
    origin.update(head=BASE, tree=TREE)
    looks(here, HOUR)
    assert refused_wakes(here, "covered") == []
    origin.update(head=TWO, tree="f" * 40)
    looks(here, HOUR + timedelta(seconds=1))
    assert refused_wakes(here, "covered") == [(TIP, TWO)]
    assert refused_wakes(here, "parked") == []


def test_a_move_that_makes_the_request_conflicting_takes_the_conflicts_path(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Criterion 8: pull request 192 is not green and its read on T1 calls the owner;
    # pull request 196's read names a gap. Origin's base moved to ONE, and GitHub shows each
    # conflicting at its proposed tip.
    here = here_of(tmp_path)
    origin_of(monkeypatch, here)
    asking(monkeypatch)
    opened(here, "pr-192", proposed=proposed(green=False), reads=(read("call"),))
    gap_called(here, "pr-196")
    seen = {
        slug: forge.Seen(head=TIP, mergeable=forge.CONFLICTING)
        for slug in ("pr-192", "pr-196")
    }
    (here.where.state / forge.LOOK).write_bytes(
        msgspec.json.encode(forge.Look(seen=seen))
    )
    kept = looks(here, HOUR)
    looks(here, HOUR + timedelta(seconds=1), kept)
    for slug in ("pr-192", "pr-196"):
        reached = log.read(here.folder(slug))
        woke = [act.why for act in reached if isinstance(act, acts.Wake)]
        assert woke == ["conflict"]
        assert refused_wakes(here, slug) == []
    assert merge_rows(here, "pr-192") == ["review", "merge"]

    found = source.facts(looking.current(here, HOUR), {}, HOUR, here.folder)
    (merge_row,) = [one for one in found if one.row.kind == "merge"]
    assert (merge_row.row.task, merge_row.row.conflict) == ("pr-192", True)
    assert inbox_merges.review_of(merge_row) is None
    wait = source.wait_of(merge_row)
    assert wait is not None
    assert not wait.asks
    assert wait.review_digest is None
    words = payload.words_of(wait, merge_row, payload.Material())
    assert "conflicts with its base" in words
    assert "session resolves the conflict" in words


def test_no_read_wake_goes_while_a_merge_call_is_on_its_way_to_github(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    here = here_of(tmp_path)
    origin_of(monkeypatch, here)
    asking(monkeypatch)
    intent = MergeIntent(tip=TIP, by="merger", via="server", at=MOMENT)
    calling = opened(
        here, "calling", proposed=proposed(), reads=(read("merge"),), intent=intent
    )
    opened(here, "pr-122", proposed=proposed(), reads=(read("merge"),))
    looks(here, HOUR)
    assert refused_wakes(here, "pr-122") == []

    landing = replace(landing_of(calling), intent=None)
    tasks.update(
        here.where.state, "calling", lambda one: replace(one, landing=landing), 1
    )
    looks(here, HOUR + timedelta(seconds=1))
    assert refused_wakes(here, "pr-122") == [(TIP, ONE)]


def test_a_wake_act_of_the_old_form_is_read_and_the_new_act_keeps_each_of_its_keys(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    here = here_of(tmp_path)
    origin_of(monkeypatch, here)
    asking(monkeypatch)
    standing_task(here, "pr-123")
    old = {
        "kind": "wake",
        "at": "2026-11-25T10:00:00Z",
        "session": "session-0",
        "why": "refused",
        "head": TIP,
    }
    path = here.folder("pr-123") / log.ACTS
    path.write_bytes(b"\n" + json.dumps(old).encode() + b"\n")
    assert log.read(here.folder("pr-123")) == (
        acts.Wake(at=MOMENT, session="session-0", why="refused", head=TIP),
    )

    looks(here, HOUR)
    written = [json.loads(line) for line in path.read_text().splitlines() if line]
    new = written[-1]
    assert set(old) <= set(new)
    assert (new["kind"], new["why"], new["head"], new["base"]) == (
        "wake",
        "refused",
        TIP,
        ONE,
    )


def test_a_kept_base_refusal_of_the_merge_agents_merge_is_the_conflict_dutys_to_wake(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    here = here_of(tmp_path)
    origin_of(monkeypatch, here)
    asking(monkeypatch)
    kept_refusal = replace(refused("lem", "base"), by="merger")
    opened(
        here,
        "pr-122",
        proposed=proposed(),
        reads=(read("merge"),),
        refused=kept_refusal,
    )
    kept = Kept()
    conflict.tick(duty_of(here, HOUR, kept))
    looks(here, HOUR + timedelta(minutes=1), kept)
    reached = [
        act
        for act in log.read(here.folder("pr-122"))
        if isinstance(act, acts.Open | acts.Wake) and act.why == "refused"
    ]
    assert [type(act) for act in reached] == [acts.Open]
