"""The board server's look at the forge: at the first tick and then every three minutes, only at a
GitHub origin and with a pull request open, written whole into `forge.json`; the forge's silence
as the board's problem, and on record in `forge.json` with the forge's words; and the bookkeeping of a pull request the forge merged or closed, once,
again after a failure only when five minutes passed, and never while this server runs its
merge."""

import subprocess
import threading
from datetime import datetime, timedelta
from typing import TYPE_CHECKING, Literal

import msgspec
import pytest
from msgspec.structs import replace

from fakes.forge import LocalForge
from fakes.git import ModelGit
from fakes.records import MOMENT
from lem.adapters import forge_gh_shell
from lem.adapters.forge_gh_pulls import Pulls
from lem.adapters.forge_gh_queue import Oid
from lem.app.landing import merged
from lem.app.owner import forge, forge_open
from lem.board.duties import conflict, forge_look, merge, runner, seams
from lem.board.duties import forge as duty
from lem.board.duties.memory import Kept
from lem.kernel.errors import Refusal
from lem.model.landing.invariants import target
from lem.model.landing.world import Rules
from lem.ports.faults import Unanswered
from lem.ports.forge_facts import Mergeable, Pull
from lem.records.holds import Parked
from lem.records.landing.merge import MergeAccepted
from lem.store import tasks
from unit.board.duties.test_wakes import wakes
from unit.board.duties.world import PULL, duty_of, looked, opened
from unit.owner.looked import TIP, proposed, read
from unit.sessions.world import here_of

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.sessions.here import Here

type State = Literal["open", "closed", "merged"]

HOUR = MOMENT + timedelta(hours=1)
LOOK = timedelta(seconds=180)


def pulled(
    here: Here, state: State = "open", mergeable: Mergeable = "mergeable"
) -> None:
    """Pull request 44 on the forge, in `state`, as GitHub calls its merge."""
    pull = Pull(
        number=44,
        url="https://github.com/o/r/pull/44",
        title="Gift note",
        state=state,
        head=TIP,
        head_ref="feat/gift-note",
        base="main",
        mergeable=mergeable,
    )
    found = here.ports.forge
    assert isinstance(found, LocalForge)
    found.pulls[44] = pull


def booking(
    monkeypatch: pytest.MonkeyPatch, refusal: Refusal | None = None
) -> list[str]:
    """The bookkeeping the server runs, each refused with `refusal` when one is named."""
    ran: list[str] = []

    def run(folder: Path, slug: str) -> None:
        ran.append(slug)
        if refusal is not None:
            raise refusal

    monkeypatch.setattr(merged, "run", run)
    return ran


def test_the_look_runs_at_the_first_tick_then_every_three_minutes_at_a_github_origin(
    tmp_path: Path,
) -> None:
    here = here_of(tmp_path)
    kept = Kept()
    assert forge_look.due(duty_of(here, HOUR, kept)) is True
    kept.looked = HOUR
    assert (
        forge_look.due(duty_of(here, HOUR + LOOK - timedelta(seconds=1), kept)) is False
    )
    assert forge_look.due(duty_of(here, HOUR + LOOK, kept)) is True
    git = here.ports.git
    assert isinstance(git, ModelGit)
    git.origin = "git@gitlab.com:acme/shop.git"
    assert forge_look.due(duty_of(here, HOUR + LOOK, kept)) is False


def test_the_look_is_written_whole_for_the_list_of_what_waits_and_the_conflicts_wake(
    tmp_path: Path,
) -> None:
    here = here_of(tmp_path)
    opened(here, "gift-note", proposed=proposed())
    pulled(here, mergeable="conflicting")
    duty.tick(duty_of(here, HOUR))
    look = forge.read(here.where.state)
    assert look.looked == HOUR
    assert look.seen == {
        "gift-note": forge.Seen(head=TIP, mergeable="CONFLICTING", looked=HOUR)
    }


def test_a_workspace_with_no_pull_request_open_asks_the_forge_nothing(
    tmp_path: Path,
) -> None:
    here = here_of(tmp_path)
    kept = Kept(problems={"forge": "an old problem"})
    duty.tick(duty_of(here, HOUR, kept))
    assert kept.looked is None
    assert kept.problems == {}
    assert not (here.where.state / forge.LOOK).exists()


def test_a_look_the_forge_does_not_answer_is_the_boards_problem_in_its_words(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    here = here_of(tmp_path)
    opened(here, "gift-note", proposed=proposed())
    kept = Kept()
    duty.tick(duty_of(here, HOUR, kept))
    assert kept.problems == {
        "forge": "the board cannot ask GitHub about the open pull requests: gh: no pull "
        "request 44"
    }

    def signed_out(number: int) -> Pull:
        raise Unanswered(
            "gh", "To get started with GitHub CLI, please run: gh auth login"
        )

    monkeypatch.setattr(here.ports.forge, "pull", signed_out)
    duty.tick(duty_of(here, HOUR + LOOK, kept))
    assert kept.problems["forge"].endswith(
        "`gh` is not signed in to github.com (`gh auth login` signs it in)"
    )
    pulled(here)
    monkeypatch.undo()
    duty.tick(duty_of(here, HOUR + 2 * LOOK, kept))
    assert kept.problems == {}


def test_the_runner_keeps_the_forge_problem_until_the_next_successful_poll(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    here = here_of(tmp_path)
    opened(here, "gift-note", proposed=proposed())
    kept = Kept()
    runner.ticked(duty_of(here, HOUR, kept))
    assert "no pull request 44" in kept.problems["forge"]
    runner.ticked(duty_of(here, HOUR + timedelta(seconds=1), kept))
    assert "no pull request 44" in kept.problems["forge"]

    def signed_out(number: int) -> Pull:
        raise Refusal(
            "forge-auth", "GitHub authentication is required", "run gh auth login"
        )

    with monkeypatch.context() as patch:
        patch.setattr(here.ports.forge, "pull", signed_out)
        runner.ticked(duty_of(here, HOUR + LOOK, kept))
        assert "run gh auth login" in kept.problems["forge"]
    pulled(here)
    runner.ticked(duty_of(here, HOUR + 2 * LOOK, kept))
    assert "forge" not in kept.problems


def test_a_duty_refusal_keeps_its_repair_in_the_returned_failure(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def refused(_duty: object) -> None:
        raise Refusal(
            "access", "the forge refused access", "the owner runs gh auth login"
        )

    monkeypatch.setattr(duty, "tick", refused)
    failed = seams.failure(duty.__name__, duty_of(here_of(tmp_path), HOUR))
    assert failed is not None
    assert (
        failed.said == "Refusal: the forge refused access. the owner runs gh auth login"
    )
    assert failed.refused


def test_a_pull_request_merged_or_closed_on_github_gets_its_bookkeeping_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    here = here_of(tmp_path)
    opened(here, "gift-note", proposed=proposed())
    pulled(here, state="merged")
    ran = booking(monkeypatch)
    kept = Kept()
    duty.tick(duty_of(here, HOUR, kept))
    duty.tick(duty_of(here, HOUR + LOOK, kept))
    assert ran == ["gift-note"]
    assert (
        "lem serve: shop: pull request 44 of gift-note is merged on GitHub; `lem land merged "
        "gift-note` left it open"
    ) in capsys.readouterr().err


def test_a_merge_github_accepted_still_gets_bookkeeping_after_a_park(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    here = here_of(tmp_path)
    accepted = MergeAccepted(tip=TIP, at=MOMENT, queued="the merge queue")
    found = opened(here, "gift-note", proposed=proposed(), accepted=accepted)
    tasks.update(
        here.where.state,
        "gift-note",
        lambda one: replace(one, task=replace(one.task, hold=Parked(since=MOMENT))),
        found.revision,
    )
    pulled(here, state="merged")
    ran = booking(monkeypatch)
    duty.tick(duty_of(here, HOUR))
    assert ran == ["gift-note"]


def test_a_failed_bookkeeping_is_the_boards_problem_and_is_tried_again_after_five_minutes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    here = here_of(tmp_path)
    opened(here, "gift-note", proposed=proposed())
    pulled(here, state="closed")
    ran = booking(monkeypatch, Refusal("step-held", "the step lock is held", "wait"))
    kept = Kept()
    duty.tick(duty_of(here, HOUR, kept))
    duty.tick(duty_of(here, HOUR + LOOK, kept))
    assert ran == ["gift-note"]
    assert kept.problems == {
        "merged:gift-note": "`lem land merged gift-note` failed after GitHub called pull "
        "request 44 closed: the step lock is held; wait; the board tries it again in a few minutes"
    }
    booking(monkeypatch)
    duty.tick(duty_of(here, HOUR + timedelta(minutes=6), kept))
    assert kept.problems == {}
    assert ("merged", "gift-note", "44") in kept.done


def test_a_bookkeeping_refused_again_with_the_same_words_is_one_line_in_the_servers_log(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    here = here_of(tmp_path)
    opened(here, "gift-note", proposed=proposed())
    pulled(here, state="closed")
    ran = booking(monkeypatch, Refusal("step-held", "the step lock is held", "wait"))
    kept = Kept()
    capsys.readouterr()
    for minutes in (0, 6, 12):
        duty.tick(duty_of(here, HOUR + timedelta(minutes=minutes), kept))
    assert ran == ["gift-note"] * 3
    [line] = kept.problems.values()
    assert capsys.readouterr().err == f"lem serve: shop: {line}\n"


def test_a_task_whose_merge_this_server_runs_gets_no_bookkeeping(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    here = here_of(tmp_path)
    opened(here, "gift-note", proposed=proposed())
    pulled(here, state="merged")
    ran = booking(monkeypatch)
    gate = threading.Event()
    run = threading.Thread(target=gate.wait)
    run.start()
    kept = Kept(merging={"gift-note": run})
    duty.tick(duty_of(here, HOUR, kept))
    gate.set()
    run.join()
    assert ran == []


def test_a_problem_of_a_task_that_no_longer_has_a_pull_request_open_is_forgotten(
    tmp_path: Path,
) -> None:
    here = here_of(tmp_path)
    found = opened(here, "gift-note", proposed=proposed())
    kept = Kept(problems={"merged:gift-note": "old", "merged:gone": "old"}, looked=HOUR)
    duty.tick(duty_of(here, HOUR, kept))
    assert kept.problems == {"merged:gift-note": "old"}
    assert found.task.status == "open"


def test_a_forge_write_failure_keeps_the_fresh_conflict_for_both_duties(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    here = here_of(tmp_path)
    slug = "gift-note"
    opened(here, slug, proposed=proposed(), reads=(read("merge"),))
    pulled(here, mergeable="conflicting")
    looked(here, slug, "MERGEABLE")

    def unavailable(path: Path, body: bytes) -> None:
        raise OSError("forge.json cannot be replaced")

    board = duty_of(here, HOUR)
    with monkeypatch.context() as patch:
        patch.setattr(forge_look.files, "write_whole", unavailable)
        duty.tick(board)
    started: list[str] = []
    monkeypatch.setattr(merge.merge_run, "started", lambda *_: started.append(slug))

    merge.tick(board)
    conflict.tick(board)

    assert started == []
    assert [(why, head) for why, head in wakes(here) if head] == [("conflict", TIP)]


def test_a_merge_into_another_branch_shows_the_owners_remedy(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    here = here_of(tmp_path)
    opened(here, "gift-note", proposed=proposed())
    pulled(here, state="merged")
    refusal = target("release", Rules(base="main"), "https://github.com/o/r/pull/44")
    assert refusal is not None
    booking(monkeypatch, refusal)
    board = duty_of(here, HOUR)

    duty.tick(board)

    assert "drops the task" in board.kept.problems["merged:gift-note"]
    assert "brings the change onto main" in board.kept.problems["merged:gift-note"]


def test_a_damaged_task_keeps_its_facts_and_stops_no_other_pull_requests_look(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    here = here_of(tmp_path)
    opened(here, "gift-note", proposed=proposed())
    opened(here, "broken", proposed=proposed())
    looked(here, "broken", "CONFLICTING")
    (here.folder("broken") / "task.json").write_text("{")
    pulled(here, state="merged")
    ran = booking(monkeypatch)
    kept = Kept(problems={"merged:broken": "old"})
    duty.tick(duty_of(here, HOUR, kept))
    assert ran == ["gift-note"]
    assert kept.problems == {"merged:broken": "old"}
    seen = forge.read(here.where.state).seen
    assert seen["broken"] == forge.Seen(head=TIP, mergeable="CONFLICTING")


def test_a_look_that_skips_an_unread_task_leaves_its_clock_and_the_bar_warns_at_its_time(
    tmp_path: Path,
) -> None:
    """Question 4 of the plan talk: both pull requests are seen at 15:29; at a look of 118 at
    15:33 the record of 117 does not read, and it reads again at 15:34; at 15:35 the clock of
    117 still counts from 15:29, so a missed look starves it, and 118 not."""
    here = here_of(tmp_path)
    for slug, number in (("first", 117), ("second", 118)):
        pull = Pull(
            number=number,
            url=f"https://github.com/o/r/pull/{number}",
            title=slug,
            state="open",
            head=TIP,
            head_ref=f"feat/{slug}",
            base="main",
            mergeable="mergeable",
        )
        opened(here, slug, pull=replace(PULL, number=number))
        found = here.ports.forge
        assert isinstance(found, LocalForge)
        found.pulls[number] = pull
    seen_at = MOMENT.replace(hour=15, minute=29)
    kept = Kept()
    duty.tick(duty_of(here, seen_at, kept))
    record = here.folder("first") / "task.json"
    body = record.read_bytes()
    record.write_text("{")
    duty.tick(duty_of(here, seen_at + timedelta(minutes=4), kept))
    record.write_bytes(body)
    look = forge.read(here.where.state)
    assert look.looked == seen_at + timedelta(minutes=4)
    assert look.seen["first"].looked == seen_at
    assert look.seen["second"].looked == seen_at + timedelta(minutes=4)
    records = tuple(tasks.read(here.where.state, slug) for slug in ("first", "second"))
    now = seen_at + timedelta(minutes=6)
    looks = forge_open.looks_of(look)
    assert forge_open.starved(records, looks, now) == {117: 360.0}


def test_a_forge_json_of_lem_0_4_4_reads_and_a_new_write_keeps_its_every_key(
    tmp_path: Path,
) -> None:
    """The rule of two releases: a `Seen` with no `looked` and a look with no failed look, as
    Lem 0.4.4 writes them, read, and the `Seen` counts from the file's look; the form of 0.4.4
    reads a new write, with a failed look in it, with each old key."""
    old = (
        b'{"looked":"2026-11-25T06:46:00Z","seen":{"gift-note":'
        b'{"head":"' + TIP.encode() + b'","mergeable":"CONFLICTING"}}}'
    )
    state = here_of(tmp_path).where.state
    (state / forge.LOOK).write_bytes(old)
    look = forge.read(state)
    assert look.said is None
    assert look.seen["gift-note"] == forge.Seen(head=TIP, mergeable="CONFLICTING")
    assert look.seen["gift-note"].looked is None
    assert (look.failed, look.failure) == (None, None)
    assert forge_open.looks_of(look) == {"gift-note": look.looked}
    written = forge.Look(
        looked=HOUR,
        seen={"gift-note": forge.Seen(head=TIP, mergeable="CONFLICTING", looked=HOUR)},
        failed=HOUR - LOOK,
        failure="gh: authentication required",
    )
    before = msgspec.json.decode(msgspec.json.encode(written), type=OldLook)
    assert before == OldLook(
        looked=HOUR, seen={"gift-note": OldSeen(head=TIP, mergeable="CONFLICTING")}
    )


class OldSeen(msgspec.Struct, frozen=True, kw_only=True):
    """`Seen` of `forge.json` as Lem 0.4.4 reads it."""

    head: str
    mergeable: str | None = None


class OldLook(msgspec.Struct, frozen=True, kw_only=True):
    """`Look` of `forge.json` as Lem 0.4.4 reads it."""

    looked: datetime | None = None
    seen: dict[str, OldSeen] = msgspec.field(default_factory=dict)
    said: str | None = None


def test_a_failed_look_stays_on_record_after_the_pull_request_closes_and_a_good_look(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Criterion 3: a good look at 12:55; the look at 13:00 fails with gh's "gh:
    authentication required", and leaves the good look's time and marks as they were; pull
    request 44 closes, a look at 13:09 sees it and its bookkeeping drops the task; at 17:38 no
    pull request is open and `forge.json` still holds 13:00 and gh's words."""
    here = here_of(tmp_path)
    opened(here, "gift-note", proposed=proposed())
    pulled(here, mergeable="conflicting")
    kept = Kept()
    good = MOMENT.replace(hour=12, minute=55)
    duty.tick(duty_of(here, good, kept))
    before = forge.read(here.where.state)
    said = subprocess.CompletedProcess(
        ["gh"], 4, stdout="", stderr="gh: authentication required\n"
    )
    refusal = forge_gh_shell.unanswered(
        said, forge_gh_shell.Gh(checkout=tmp_path, environ={})
    )
    assert isinstance(refusal, Refusal)

    def signed_out(number: int) -> Pull:
        raise refusal

    failed_at = MOMENT.replace(hour=13, minute=0)
    with monkeypatch.context() as patch:
        patch.setattr(here.ports.forge, "pull", signed_out)
        duty.tick(duty_of(here, failed_at, kept))
    look = forge.read(here.where.state)
    assert (look.looked, look.seen) == (good, before.seen)
    assert look.failed == failed_at
    assert look.failure is not None
    assert look.failure.endswith("gh said: gh: authentication required")
    assert kept.look == look
    assert "gift-note" in conflict_marks(here, kept)

    pulled(here, state="closed")
    ran = dropping(here, monkeypatch)
    closed_at = MOMENT.replace(hour=13, minute=9)
    duty.tick(duty_of(here, closed_at, kept))
    assert ran == ["gift-note"]
    assert tasks.read(here.where.state, "gift-note").task.status == "dropped"
    look = forge.read(here.where.state)
    assert (look.looked, look.failed, look.failure) == (
        closed_at,
        failed_at,
        refusal.why,
    )

    duty.tick(duty_of(here, MOMENT.replace(hour=17, minute=38), kept))
    look = forge.read(here.where.state)
    assert (look.looked, look.failed) == (closed_at, failed_at)
    assert "gh: authentication required" in (look.failure or "")


def conflict_marks(here: Here, kept: Kept) -> list[str]:
    """The tasks the look in memory calls conflicting, as the merge and conflict duties read
    it."""
    look = forge_look.current(duty_of(here, HOUR, kept))
    return [
        slug for slug, seen in look.seen.items() if seen.mergeable == forge.CONFLICTING
    ]


def dropping(here: Here, monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """The bookkeeping the server runs, each dropping its task as a close on GitHub does."""
    ran: list[str] = []

    def run(folder: Path, slug: str) -> None:
        ran.append(slug)
        found = tasks.read(here.where.state, slug)
        tasks.update(
            here.where.state,
            slug,
            lambda one: replace(one, task=replace(one.task, status="dropped")),
            found.revision,
        )

    monkeypatch.setattr(merged, "run", run)
    return ran


class NullPull(Pulls):
    """gh answers `null` for the pull request: GitHub has none of that number."""

    def said(self, *args: str, given: str | None = None) -> str:
        return "null\n"

    def named(self) -> str:
        return "o/r"


class NullCommit(Pulls):
    """gh shows pull request 44 merged, and answers `null` for a commit of its history."""

    def said(self, *args: str, given: str | None = None) -> str:
        if args[:2] != ("api", "graphql"):
            return "null\n"
        return msgspec.json.encode(
            forge_gh_shell.GhPull(
                number=44,
                url=PULL.url,
                title=PULL.title,
                body="",
                state="MERGED",
                head_ref_oid=TIP,
                head_ref_name="feat/gift-note",
                base_ref_name="main",
                merge_commit=Oid("c" * 40),
            )
        ).decode()

    def named(self) -> str:
        return "o/r"


@pytest.mark.parametrize(
    ("shown", "asked"),
    [(NullPull, "pull request 44"), (NullCommit, f"commit {'c' * 40}")],
)
def test_an_answer_of_gh_that_does_not_decode_is_unanswered_and_kept_as_a_failed_look(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, shown: type[Pulls], asked: str
) -> None:
    """Decision 6: a `null` of gh for the pull request, or for a commit of a merged one's
    history (`forge_gh_history.found`), is `Unanswered`, which the look keeps as a failure
    and which runs no bookkeeping."""
    here = here_of(tmp_path)
    opened(here, "gift-note", proposed=proposed())
    gh = shown(checkout=tmp_path, environ={})
    with pytest.raises(Unanswered) as unanswered:
        gh.pull(44)
    words = str(unanswered.value)
    assert words.startswith(f"gh: no {asked} in its answer: ")
    assert "null" in words
    ran = booking(monkeypatch)
    monkeypatch.setattr(here.ports.forge, "pull", gh.pull)
    kept = Kept()
    duty.tick(duty_of(here, HOUR, kept))
    assert ran == []
    look = forge.read(here.where.state)
    assert (look.looked, look.failed, look.failure) == (None, HOUR, words)
    assert kept.problems["forge"].endswith(words)
