"""`lem task again SLUG`, the owner's start again of a task, on real git in a throwaway
repository and the forge over its origin (`docs/plans/2026-12-14-start-again-with-what-was-learned.md`,
task 3; criteria 1 to 7).

The task `gift-note-export` works on `feat/gift-note-export`, six commits over `main` in its
worktree, with three criteria the owner approved and one decision of the lead; origin's `main`
moved one commit on after the branch was cut. Stopped, its breaker 2 waits for the owner since
`Shop.stop`, and Lem's question of it waits in his Inbox. Open, its pull request 412 waits on the
forge, and no breaker waits, so Lem puts the start again to him first (`--ask`). The task
`invoice-dates` waits in the queue after it.

Each case runs `lem task again` through the command's own tree in this process
(`lem.cli.lazy.main`), as the task's session runs it: the app it calls
(`src/lem/app/tasks/again.py`) reads his typed turns from the session's transcript
(`fakes.owner_turns.Session`), his reply from his Inbox (`fakes.plannotator`), and the forge's
close of a pull request with a comment, and its removal from the merge queue, from
`fakes.forge.LocalForge` (`close_pull`, `unqueue`). On the code before the change, `lem task
again` is no command: each case fails at its first check of the command's exit code.
"""

import json
from dataclasses import dataclass
from datetime import timedelta
from typing import TYPE_CHECKING, Any

import pytest
from msgspec.structs import replace

from fakes.forge import LocalForge
from fakes.harness import FakeHarness
from fakes.outside import FakeJudge, FakeTracker
from fakes.owner_turns import Session
from fakes.plannotator import FakePlannotator
from fakes.records import MOMENT, record
from fakes.repo import RealRepo, git_env, run_git, write
from fakes.terminal import FakeTerminal
from lem.adapters import git_cli
from lem.addons.inbox import store
from lem.addons.inbox.messages import Sent
from lem.addons.inbox.records import Entry, Wait
from lem.addons.inbox.records import Record as Asked
from lem.app import wiring
from lem.app.tasks import again as again_run
from lem.app.tasks import where
from lem.cli import lazy
from lem.kernel import clock
from lem.kernel.errors import Refusal
from lem.model.asks import place
from lem.model.decisions import breaker
from lem.ports.forge_facts import MergeText, Pull
from lem.ports.place import Place
from lem.ports.plannotator_inbox import Message
from lem.ports.plannotator_messages import Put
from lem.ports.plannotator_threads import ThreadAnswer
from lem.records.approvals import Approval
from lem.records.criteria import Criteria
from lem.records.criterion import Criterion
from lem.records.decisions import Breaker, Taken
from lem.records.landing import record as landing_record
from lem.records.task import Shape
from lem.store import places, tasks
from unit.landing.owner_word import hermetic
from unit.task.spaces import SETTINGS, workspace

if TYPE_CHECKING:
    from collections.abc import Callable
    from datetime import datetime
    from pathlib import Path

    from lem.records.record import Record
    from lem.store.places import Workspace

OLD = "gift-note-export"
NEW = "gift-note-export-2"
BRANCH = f"feat/{OLD}"
NEW_BRANCH = f"feat/{NEW}"
TAG = f"lem/again/{OLD}"
ASK = "export the gift notes of an order as a CSV file"
ORDER = "before the invoices"
QUEUED = "invoice-dates"
PULL = 412
# The refusal of his pick on a question of the start again that a newer one replaced.
OLDER_ASK = "again-older-ask"
TITLE = "feat: export the gift notes"
CRITERIA = tuple(
    Criterion(number=number, text=text)
    for number, text in enumerate(
        (
            "The export holds one row for each gift note.",
            "The export keeps the line breaks of a note.",
            "The export names its columns in the order's language.",
        ),
        start=1,
    )
)
QUESTION = (
    ":::question\nHelp, Start again or Drop?\n\n"
    "- [ ] Help\n- [ ] Start again\n- [ ] Drop\n:::\n"
)
# The sentences that do not say "start again", each typed after the breaker's stop.
NOT_HIS_START = (
    "No.",
    "Do not start again.",
    "Start again?",
    "Start again?!",
    "Yes.",
    "Yes, start it again from main.",
)


@dataclass
class Shop:
    """The repository and its workspace, the forge, the owner's Inbox and the task's session,
    the old branch's tip and its six commits, the moment the breaker stopped the task (or,
    with no breaker, ten minutes ago), and Lem's question of the breaker in the Inbox."""

    repo: RealRepo
    space: Workspace
    forge: LocalForge
    inbox: FakePlannotator
    talk: Session
    tip: str
    commits: tuple[str, ...]
    stop: datetime
    put: Put | None

    @property
    def checkout(self) -> Path:
        return self.repo.checkout

    @property
    def worktree(self) -> Path:
        """The old task's worktree."""
        return self.space.lem / "worktrees" / OLD

    def record(self, slug: str = OLD) -> Record:
        return tasks.read(self.space.state, slug)

    def raw(self, slug: str = OLD) -> bytes:
        """The task's record as its file holds it."""
        return (places.task_folder(self.space.state, slug) / "task.json").read_bytes()

    def has(self, slug: str) -> bool:
        """Whether the task `slug` is on record."""
        return (places.task_folder(self.space.state, slug) / "task.json").is_file()

    def git(self, *args: str) -> str:
        return run_git(self.checkout, *args)

    def tip_of(self, ref: str) -> str | None:
        """The commit `ref` names in the main checkout, or None."""
        return self.git("for-each-ref", "--format=%(objectname)", ref) or None

    def typed(self, words: str) -> None:
        """A turn the owner types now, after everything Lem put to him so far."""
        self.talk.typed(clock.now() + timedelta(minutes=1), words)

    def picked(self, label: str) -> str:
        """The owner's reply now that sends his pick `label` on Lem's question of the
        breaker: its id."""
        return self.answered(ThreadAnswer(selected=(label,)), label)

    def answered(self, answer: ThreadAnswer, body: str) -> str:
        """The owner's reply now with the body `body` that sends `answer` on Lem's question
        of the breaker: its id."""
        assert self.put is not None
        self.inbox.clock = clock.now()
        sent = {f"{self.put.message_id}/q-1": answer}
        return self.inbox.owner_answers(self.put.thread_id, sent, body)


@dataclass(frozen=True)
class Kept:
    """What a refusal leaves as it was: the old task's record, its branch's tip, what its
    worktree holds, and the checkout's branches and tags."""

    raw: bytes
    tip: str | None
    files: str
    refs: str
    worktree: bool


def kept(made: Shop) -> Kept:
    return Kept(
        raw=made.raw(),
        tip=made.tip_of(f"refs/heads/{BRANCH}"),
        files=run_git(made.worktree, "status", "--porcelain", "--untracked-files=all"),
        refs=made.git("for-each-ref", "refs/heads", "refs/tags"),
        worktree=made.worktree.is_dir(),
    )


def begun(made: Record, stop: datetime, *, stopped: bool) -> Record:
    """The old task of `made`, with its approved criteria and the lead's decision, and with
    `stopped` its breaker 2 waiting for the owner since `stop`."""
    approval = Approval(
        number=1,
        at=MOMENT,
        by="owner",
        size="full",
        why="a new export across the order's page",
        digest="approved",
        criteria=CRITERIA,
    )
    lead = Taken(
        id=1,
        at=MOMENT,
        what="the column of the note",
        chose="the last column",
        why="the order's own columns stay first",
        by="lead",
    )
    task = replace(
        made.task,
        criteria=Criteria(size="full", criteria=CRITERIA, approvals=(approval,)),
        decisions=(lead,),
    )
    found = replace(made, task=task)
    if not stopped:
        return found
    tripped = Breaker(
        id=2,
        at=stop,
        cause="criteria",
        what="the line breaks of a note",
        document="breaker-2.md",
        handoff="handoff.md",
    )
    why = breaker.CAUSES["criteria"]
    return breaker.tripped(found, breaker=tripped, why=why, now=stop)


def breaker_asked(space: Workspace, inbox: FakePlannotator, stop: datetime) -> Put:
    """Lem's question of breaker 2 in the task's Inbox thread, on the board's record of the
    Inbox."""
    key = f"lem-{OLD}-breaker-2"
    sent = inbox.send(Message(thread=OLD, body=QUESTION, idempotency_key=key))
    wait = Wait(key=f"breaker:{OLD}:2", task=OLD, kind="breaker", since=stop)
    posted = Sent(message_id=sent.message_id, thread_id=sent.thread_id)
    entry = Entry(wait=wait, key=key, sent=posted)
    store.write(space.state, Asked(), Asked(entries=(entry,)), stop)
    return Put(thread_id=sent.thread_id, message_id=sent.message_id)


def bound(
    monkeypatch: pytest.MonkeyPatch,
    repo: RealRepo,
    forge: LocalForge,
    inbox: FakePlannotator,
) -> None:
    """Real git over the repository, the forge over its origin, and the owner's Inbox, as
    every command of Lem binds them."""
    place = Place(
        checkout=repo.checkout, home=repo.checkout.parent / "home", environ=git_env()
    )
    ports = wiring.Ports(
        git=git_cli.bind(place),
        forge=forge,
        terminal=FakeTerminal(),
        harness=FakeHarness(),
        tracker=FakeTracker(),
        judge=FakeJudge(),
    )
    monkeypatch.setattr(wiring, "bound", lambda _place: ports)
    adapter = wiring.adapter

    def chosen(module: str, given: Place) -> object:
        return inbox if module == "lem.adapters.plannotator" else adapter(module, given)

    monkeypatch.setattr(wiring, "adapter", chosen)


def shop(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    *,
    stopped: bool = True,
    settings: str = SETTINGS,
) -> Shop:
    """The task stopped at its breaker (`stopped`), or open with its pull request 412."""
    hermetic(monkeypatch)
    stop = clock.now() - timedelta(minutes=10)
    repo = RealRepo.init(tmp_path / "repo", {"README.md": b"The shop.\n"})
    space = workspace(repo.checkout, settings)
    path = where.worktree(space, OLD)
    run_git(
        repo.checkout, "worktree", "add", "--quiet", "-b", BRANCH, str(path), "main"
    )
    for number in range(1, 7):
        write(path, {f"export/part_{number}.py": f"PART = {number}\n".encode()})
        run_git(path, "add", "--all")
        run_git(
            path, "commit", "--quiet", "--message", f"feat: part {number} of the export"
        )
    tip = run_git(path, "rev-parse", "HEAD")
    commits = tuple(run_git(path, "rev-list", "main..HEAD").split())
    repo.outside_commit("main", {"LICENSE": b"MIT\n"})
    forge = LocalForge(remote=repo)
    shape = Shape(type="feat", why="a new export", track="full")
    old = record(
        OLD,
        ask=ASK,
        status="building" if stopped else "open",
        branch=BRANCH,
        shape=shape,
        owner_careful=MOMENT,
        owner_review=MOMENT,
        plan_only=True,
        order=ORDER,
    )
    if not stopped:
        run_git(path, "push", "--quiet", "origin", BRANCH)
        url = forge.url(PULL)
        pull = landing_record.Pull(number=PULL, url=url, title=TITLE)
        old = replace(old, landing=landing_record.Landing(pull=pull, pushed=tip))
        forge.pulls[PULL] = Pull(
            number=PULL,
            url=url,
            title=TITLE,
            state="open",
            author=forge.login,
            head=tip,
            head_ref=BRANCH,
            base="main",
            mergeable="mergeable",
        )
    tasks.create(space.state, begun(old, stop, stopped=stopped))
    tasks.create(space.state, record(QUEUED, ask="date the invoices", after=(OLD,)))
    folder = places.task_folder(space.state, OLD)
    (folder / "handoff.md").write_text("## Settled\n\nThe rows.\n", encoding="utf-8")
    inbox = FakePlannotator()
    put = None
    if stopped:
        (folder / "breaker-2.md").write_text("The line breaks.\n", encoding="utf-8")
        put = breaker_asked(space, inbox, stop)
    bound(monkeypatch, repo, forge, inbox)
    talk = Session(config=tmp_path / "claude", cwd=repo.checkout, task=OLD)
    talk.launched(stop - timedelta(minutes=20))
    talk.recorded(space.state, stop - timedelta(minutes=20))
    for name, value in talk.environ().items():
        monkeypatch.setenv(name, value)
    monkeypatch.chdir(tmp_path)
    return Shop(
        repo=repo,
        space=space,
        forge=forge,
        inbox=inbox,
        talk=talk,
        tip=tip,
        commits=commits,
        stop=stop,
        put=put,
    )


def run(capsys: pytest.CaptureFixture[str], made: Shop, *argv: str) -> dict[str, Any]:
    """`lem --repo CHECKOUT ARGV` in this process: its envelope, its exit code (`code`) and
    all it printed (`text`)."""
    code = lazy.main(["--repo", str(made.checkout), *argv])
    said = capsys.readouterr()
    found = json.loads(said.out) if said.out.strip() else {}
    return {**found, "code": code, "text": said.out + said.err}


def again(
    capsys: pytest.CaptureFixture[str], made: Shop, *flags: str, slug: str = OLD
) -> dict[str, Any]:
    """`lem task again SLUG FLAGS`."""
    return run(capsys, made, "task", "again", slug, *flags)


def done(said: dict[str, Any]) -> None:
    assert (said["code"], said.get("ok")) == (0, True), said


def refused(said: dict[str, Any]) -> dict[str, str]:
    """The refusal of a call that exited 1."""
    assert (said["code"], said.get("ok")) == (1, False), said
    return said["refusal"]


def started(capsys: pytest.CaptureFixture[str], made: Shop) -> dict[str, Any]:
    """The start again of the stopped task, by "Start again." he typed after the breaker."""
    made.typed("Start again.")
    said = again(capsys, made, "--typed", "Start again.")
    done(said)
    return said


def asked_first(capsys: pytest.CaptureFixture[str], made: Shop) -> str:
    """Lem's ask of the start again with no breaker, and his "Start it again." after it: the
    sentence that proves it."""
    done(again(capsys, made, "--ask"))
    made.typed("Start it again.")
    return "Start it again."


@pytest.mark.parametrize("proof", ["typed", "reply"])
def test_criterion_1_after_the_breaker_only_his_word_starts_it_again_and_stays_on_record(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    proof: str,
) -> None:
    made = shop(tmp_path, monkeypatch)
    before = kept(made)
    made.talk.typed(made.stop - timedelta(minutes=5), "Start again.")
    early = refused(again(capsys, made, "--typed", "Start again."))
    assert early["code"] == "owner-word-typed", early
    assert refused(again(capsys, made))["code"] == "owner-word-missing"
    for minute, words in enumerate(NOT_HIS_START, start=1):
        made.talk.typed(made.stop + timedelta(minutes=minute), words)
        refused(again(capsys, made, "--typed", words))
    assert kept(made) == before
    assert not made.has(NEW)

    if proof == "typed":
        made.typed("Start again.")
        done(again(capsys, made, "--typed", "Start again."))
        quote = "Start again."
    else:
        reply = made.picked("Start again")
        done(again(capsys, made, "--reply", reply))
        quote = "Start again"
    first = made.record(NEW).task.decisions[0]
    assert isinstance(first, Taken), first
    assert first.by == "owner"
    assert first.proof is not None
    assert (first.proof.source, first.proof.quote) == (proof, quote)


def again_path(made: Shop) -> Path:
    """The task's `again.json`."""
    return places.task_folder(made.space.state, OLD) / "again.json"


def asked_at(capsys: pytest.CaptureFixture[str], made: Shop, minutes: int) -> None:
    """`lem task again --ask` with Lem's clock `minutes` after the breaker's stop."""
    with pytest.MonkeyPatch.context() as moved:
        moved.setattr(clock, "now", lambda: made.stop + timedelta(minutes=minutes))
        done(again(capsys, made, "--ask"))


def two_asks(
    capsys: pytest.CaptureFixture[str], made: Shop
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Two questions of the start again in the task's thread, two minutes apart: the asks as
    `again.json` holds them, in the order they went out."""
    asked_at(capsys, made, 2)
    asked_at(capsys, made, 4)
    first, second = json.loads(again_path(made).read_bytes())["asks"]
    return first, second


def picked_on(made: Shop, ask: dict[str, Any]) -> str:
    """His reply now that picks Start again on the question of the ask `ask`: its id."""
    made.inbox.clock = clock.now()
    name = f"{ask['message_id']}/{ask['key']}"
    pick = ThreadAnswer(selected=("Start again",))
    return made.inbox.owner_answers(ask["thread_id"], {name: pick}, "Start again")


def cut_after_the_intent(*_: object) -> None:
    """A start again that stops after its intent is written, before its steps 4 to 10."""
    raise Refusal("cut", "the run stopped after the intent", "run it again")


def his_own_words(_capsys: pytest.CaptureFixture[str], made: Shop) -> tuple[str, str]:
    """His own words "Start again?" beside the options of Lem's question of the breaker."""
    reply = made.answered(ThreadAnswer(other="Start again?"), "Start again?")
    return reply, "owner-word-reply"


def an_older_question(
    capsys: pytest.CaptureFixture[str], made: Shop
) -> tuple[str, str]:
    """His pick of Start again on the first of two questions of the start again."""
    first, _ = two_asks(capsys, made)
    return picked_on(made, first), OLDER_ASK


def an_older_question_with_an_intent(
    capsys: pytest.CaptureFixture[str], made: Shop
) -> tuple[str, str]:
    """The same pick, after his typed word on the second question wrote the intent and the run
    stopped: the intent waits on record."""
    first, _ = two_asks(capsys, made)
    made.typed("Start it again.")
    with pytest.MonkeyPatch.context() as cut:
        cut.setattr(again_run, "finished", cut_after_the_intent)
        refused(again(capsys, made, "--typed", "Start it again."))
    assert json.loads(again_path(made).read_bytes())["intent"] is not None
    return picked_on(made, first), OLDER_ASK


def an_older_question_written_last(
    capsys: pytest.CaptureFixture[str], made: Shop
) -> tuple[str, str]:
    """The same pick, when a slow send wrote the first question's ask last in `again.json`, with
    the later moment: the Inbox's order still makes it the older one."""
    first, second = two_asks(capsys, made)
    held = json.loads(again_path(made).read_bytes())
    held["asks"] = [{**second, "at": first["at"]}, {**first, "at": second["at"]}]
    again_path(made).write_bytes(json.dumps(held).encode())
    return picked_on(made, first), OLDER_ASK


def a_question_a_talk_replaced(
    capsys: pytest.CaptureFixture[str], made: Shop
) -> tuple[str, str]:
    """His pick of Start again on a question in his Inbox, after Lem put the start again to him
    once more as a line of a talk, an ask with no question."""
    asked_at(capsys, made, 2)
    with pytest.MonkeyPatch.context() as talked:
        talked.setattr(place, "talk", lambda _task: True)
        asked_at(capsys, made, 4)
    first, line = json.loads(again_path(made).read_bytes())["asks"]
    assert line.get("message_id") is None, line
    return picked_on(made, first), OLDER_ASK


def a_question_in_a_thread_he_archived(
    capsys: pytest.CaptureFixture[str], made: Shop
) -> tuple[str, str]:
    """His pick of Start again on a question at place 1 of the task's thread, after he archived
    that thread and the next question opened a new one at place 0: the Inbox's times make it
    the older question, and his pick on the newest is taken, its run cut after the intent."""
    asked_at(capsys, made, 2)
    first = json.loads(again_path(made).read_bytes())["asks"][0]
    made.inbox.archived.add(first["thread_id"])
    asked_at(capsys, made, 4)
    newest = json.loads(again_path(made).read_bytes())["asks"][1]
    assert newest["thread_id"] != first["thread_id"], newest
    with pytest.MonkeyPatch.context() as cut:
        cut.setattr(again_run, "finished", cut_after_the_intent)
        taken = refused(again(capsys, made, "--reply", picked_on(made, newest)))
    assert taken["code"] == "cut", taken
    return picked_on(made, first), OLDER_ASK


@pytest.mark.parametrize(
    "row",
    [
        pytest.param(
            his_own_words,
            id="his-own-words-pick-no-option",
        ),
        pytest.param(
            an_older_question,
            id="a-pick-on-a-question-a-newer-one-replaced",
        ),
        pytest.param(
            an_older_question_with_an_intent,
            id="the-same-with-an-intent-on-record",
        ),
        pytest.param(
            an_older_question_written_last,
            id="the-same-written-last-by-a-slow-send",
        ),
        pytest.param(
            a_question_a_talk_replaced,
            id="a-pick-on-a-question-a-talk-s-line-replaced",
        ),
        pytest.param(
            a_question_in_a_thread_he_archived,
            id="a-pick-on-a-question-of-a-thread-he-archived",
        ),
    ],
)
def test_a_reply_that_proves_nothing_or_answers_a_replaced_question_starts_nothing(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    row: Callable[[pytest.CaptureFixture[str], Shop], tuple[str, str]],
) -> None:
    made = shop(tmp_path, monkeypatch)
    reply, code = row(capsys, made)
    before = kept(made)
    refusal = refused(again(capsys, made, "--reply", reply))
    assert refusal["code"] == code, refusal
    assert kept(made) == before
    assert not made.has(NEW)


def test_criterion_2_he_says_it_before_the_merge_and_an_ended_task_names_lem_new(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    made = shop(tmp_path, monkeypatch, stopped=False)
    for status in ("landed", "answered", "dropped"):
        slug = f"{status}-export"
        tasks.create(made.space.state, record(slug, ask=ASK, status=status))
        raw = made.raw(slug)
        refusal = refused(again(capsys, made, "--ask", slug=slug))
        assert "/lem new" in refusal["why"] + refusal["fix"], refusal
        refused(again(capsys, made, "--typed", "Start it again.", slug=slug))
        assert made.raw(slug) == raw, status
    assert not made.has(NEW)

    made.talk.typed(made.stop, "Start it again.")
    before = kept(made)
    refused(again(capsys, made, "--typed", "Start it again."))
    assert kept(made) == before
    done(again(capsys, made, "--ask"))
    made.typed("Yes.")
    done(again(capsys, made, "--typed", "Yes."))
    assert made.record().task.status == "dropped"
    assert made.record(NEW).task.status == "shaping"

    # The start again ran to its end: the old task is an ended task like any other.
    went_on = made.raw(NEW)
    refusal = refused(again(capsys, made, "--ask"))
    assert "/lem new" in refusal["why"] + refusal["fix"], refusal
    made.typed("Start it again.")
    refusal = refused(again(capsys, made, "--typed", "Start it again."))
    assert refusal["code"] == "again-ended", refusal
    assert made.raw(NEW) == went_on
    assert not made.has(f"{OLD}-3")


@pytest.mark.parametrize("protected", [False, True])
def test_criterion_3_a_tag_keeps_the_old_tip_its_branch_and_worktree_go_and_nothing_is_pushed(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    *,
    protected: bool,
) -> None:
    settings = f'{SETTINGS}protected = ["{BRANCH}"]\n' if protected else SETTINGS
    made = shop(tmp_path, monkeypatch, settings=settings)
    origin = run_git(made.repo.origin, "for-each-ref")
    if protected:
        before = kept(made)
        made.typed("Start again.")
        refused(again(capsys, made, "--typed", "Start again."))
        assert kept(made) == before
        assert not made.has(NEW)
        return
    started(capsys, made)
    tags = made.git("tag", "--list").splitlines()
    assert TAG in tags, tags
    assert not [one for one in tags if one.startswith("v")], tags
    assert made.git("rev-parse", f"{TAG}^{{commit}}") == made.tip
    assert made.git("rev-list", "--count", f"main..{TAG}") == "6"
    assert made.tip_of(f"refs/heads/{BRANCH}") is None
    assert not made.worktree.exists()
    listed = made.git("worktree", "list", "--porcelain").splitlines()
    assert not [one for one in listed if one.endswith(f"/{OLD}")], listed
    assert run_git(made.repo.origin, "for-each-ref") == origin


def test_criterion_4_changes_in_the_old_worktree_refuse_it_by_name_and_spend_his_word(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    made = shop(tmp_path, monkeypatch)
    write(
        made.worktree,
        {"export/part_1.py": b"PART = 'changed'\n", "notes.txt": b"what I tried\n"},
    )
    before = kept(made)
    made.talk.typed(made.stop + timedelta(minutes=5), "Start again.")
    refusal = refused(again(capsys, made, "--typed", "Start again."))
    named = refusal["why"] + refusal["fix"]
    assert "notes.txt" in named, refusal
    assert "export/part_1.py" in named, refusal
    assert kept(made) == before
    assert (made.worktree / "notes.txt").read_bytes() == b"what I tried\n"
    assert not made.has(NEW)

    (made.worktree / "notes.txt").unlink()
    run_git(made.worktree, "checkout", "--", "export/part_1.py")
    cleaned = kept(made)
    refused(again(capsys, made, "--typed", "Start again."))
    assert kept(made) == cleaned
    assert not made.has(NEW)

    # A commit on a detached HEAD in the old worktree: the worktree is in use, and its removal
    # would lose that commit.
    run_git(made.worktree, "checkout", "--quiet", "--detach")
    write(made.worktree, {"export/part_7.py": b"PART = 7\n"})
    run_git(made.worktree, "add", "--all")
    run_git(
        made.worktree, "commit", "--quiet", "--message", "feat: part 7 on no branch"
    )
    detached = run_git(made.worktree, "rev-parse", "HEAD")
    held = kept(made)
    made.typed("Start again.")
    refusal = refused(again(capsys, made, "--typed", "Start again."))
    assert refusal["code"] == "in-use", refusal
    assert kept(made) == held
    assert run_git(made.worktree, "rev-parse", "HEAD") == detached
    assert not made.has(NEW)
    run_git(made.worktree, "checkout", "--quiet", BRANCH)

    started(capsys, made)
    assert made.record().task.status == "dropped"


@pytest.mark.parametrize("queued", [False, True])
def test_criterion_5_its_open_pull_request_closes_with_a_comment_that_names_the_new_task(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    *,
    queued: bool,
) -> None:
    made = shop(tmp_path, monkeypatch, stopped=False)
    if queued:
        text = MergeText(subject=TITLE, body="")
        made.forge.waiting[PULL] = (made.tip, "squash", text)
        shown = made.forge.pulls[PULL]
        made.forge.pulls[PULL] = replace(shown, queued="the merge queue")
    words = asked_first(capsys, made)
    if queued:
        # A removal from the queue that GitHub does not carry out: the read back finds the
        # request still queued, and nothing is closed, so no merge can come after the drop.
        unqueue = made.forge.unqueue
        monkeypatch.setattr(made.forge, "unqueue", lambda number: None)
        refusal = refused(again(capsys, made, "--typed", words))
        assert refusal["code"] == "again-queued", refusal
        pull = made.forge.pulls[PULL]
        assert (pull.state, pull.queued) == ("open", "the merge queue"), pull
        assert made.forge.closes == []
        assert made.record().task.status == "open"
        monkeypatch.setattr(made.forge, "unqueue", unqueue)
    done(again(capsys, made, "--typed", words))
    pull = made.forge.pulls[PULL]
    assert (pull.state, pull.merge_commit) == ("closed", None)
    comments = [one.body for one in made.forge.notes.get(PULL, [])]
    assert len(comments) == 1, comments
    assert NEW in comments[0], comments
    assert (PULL in made.forge.waiting, pull.queued) == (False, None)
    assert made.forge.merge_calls == []
    assert made.repo.head_of(BRANCH) == made.tip


@pytest.mark.parametrize("cut", [False, True])
def test_criterion_6_the_old_task_ends_dropped_with_its_line_and_its_decisions_as_before(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    *,
    cut: bool,
) -> None:
    made = shop(tmp_path, monkeypatch, stopped=False)
    old = made.record()
    words = asked_first(capsys, made)
    if cut:
        made.forge.fail_closes = True
        said = again(capsys, made, "--typed", words)
        assert said["code"] != 0, said
        assert made.record().task.status == "open"
        made.forge.fail_closes = False
    done(again(capsys, made, "--typed", words))
    after = made.record()
    assert after.task.status == "dropped"
    assert after.task.decisions == old.task.decisions
    assert after.task.criteria == old.task.criteria
    shown = run(capsys, made, "task", "show", OLD)
    done(shown)
    assert shown["result"]["status"] == "dropped"
    assert f"started again as {NEW}" in json.dumps(shown["result"]), shown
    assert made.forge.closes == [PULL]
    assert not made.has(f"{OLD}-3")


def test_criterion_7_the_new_task_has_the_ask_names_the_old_one_and_starts_from_the_base(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    made = shop(tmp_path, monkeypatch)
    said = started(capsys, made)
    new = made.record(NEW).task
    assert (new.ask, new.resumed_from, new.status, new.branch) == (
        ASK,
        OLD,
        "shaping",
        NEW_BRANCH,
    )
    assert (new.owner_careful, new.owner_review, new.plan_only, new.order) == (
        MOMENT,
        MOMENT,
        True,
        ORDER,
    )
    assert made.tip_of(f"refs/heads/{NEW_BRANCH}") == made.repo.head_of("main")
    cut = set(made.git("rev-list", f"main..{NEW_BRANCH}").split())
    assert not cut & set(made.commits), cut
    worktree = made.space.lem / "worktrees" / NEW
    assert run_git(worktree, "rev-parse", "--abbrev-ref", "HEAD") == NEW_BRANCH
    assert made.record(QUEUED).task.after == (NEW,)
    assert f"lem session open {NEW} --why owner" in said["text"], said
    # The old breaker's document goes under the old slug: the name the new task's first
    # breaker takes, from its own decisions, is free.
    folder = places.task_folder(made.space.state, NEW)
    first = breaker.KEPT.format(number=len(new.decisions) + 1)
    assert not (folder / first).exists(), first
    assert (folder / OLD / "breaker-2.md").read_text(encoding="utf-8") == (
        "The line breaks.\n"
    )


def test_a_branch_of_the_new_name_on_origin_refuses_it_before_its_pull_request_closes(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    made = shop(tmp_path, monkeypatch, stopped=False)
    pushed = f"main:refs/heads/{NEW_BRANCH}"
    run_git(made.checkout, "push", "--quiet", "origin", pushed)
    words = asked_first(capsys, made)
    refusal = refused(again(capsys, made, "--typed", words))
    assert refusal["code"] == "branch-taken", refusal
    assert NEW_BRANCH in refusal["fix"], refusal
    assert made.forge.pulls[PULL].state == "open"
    assert made.forge.closes == []
    assert made.record().task.status == "open"
    assert made.record(QUEUED).task.after == (OLD,)
    assert made.tip_of(f"refs/heads/{NEW_BRANCH}") is None
    assert not made.has(NEW)

    run_git(made.checkout, "push", "--quiet", "origin", "--delete", NEW_BRANCH)
    words = asked_first(capsys, made)
    done(again(capsys, made, "--typed", words))
    assert made.record(QUEUED).task.after == (NEW,)
    assert made.record(NEW).task.branch == NEW_BRANCH
