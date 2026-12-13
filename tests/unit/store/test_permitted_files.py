"""The list of permitted files of an ended task (`model/retention/permitted.py`, task 1 of
`docs/plans/2026-12-13-landed-task-keeps-only-what-a-step-reads.md`): the rule that, given the
task's record, the paths of its folder and the paths of its folder that a kept document of any
task names, gives the paths the task keeps once its cleanup ran and it is quiet.

`permitted.kept(record, files, named)` returns the subset of `files` that stays; every other path
goes. `permitted.named_proof(text, slug, slugs)` reads the paths that the kept document `text` of
the task `slug` names, as pairs of the task whose folder holds the path and the path in that
folder, in three forms: task-relative, `.lem/state/tasks/SLUG/...`, and a path whose first part is
one of `slugs`, the tasks of the state folder. A case takes the pairs of one task's folder as that
task's `named`. The names of the files are of real folders of the maintainer's state folder of
2026-12-13; each case lists only files whose fate the plan decides.
"""

import os
from pathlib import Path
from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from fakes.records import MOMENT, record
from lem.app.retention import named
from lem.app.tasks import carry
from lem.model.retention import permitted
from lem.records.asks import Ask, Question, Receipt, Sender
from lem.records.decisions import Breaker
from lem.records.journal.landing import CheckEnd, CommandEnd
from lem.records.landing.checks import Checked, Outcome
from lem.records.landing.merge import Merged
from lem.records.landing.propose import MergeRead, Proposed
from lem.records.landing.record import Landing
from lem.records.work import Investigation
from lem.store.retention.old import TASKS

if TYPE_CHECKING:
    from lem.records.asks import Place, State
    from lem.records.record import Record
    from lem.records.task import Status

SUITE = ".venv/bin/python -I -B tests --level landing"
GATES = ".venv/bin/python -I -B tests --level gates"
FIRST_TIP = "6f4e727a8a393b634a2c173bd077895ac39f7daf"
SECOND_TIP = "ec766e3a3fa3218ec182bd9016cef764c15144dc"
MERGED_HEAD = "d432457145c1bfc2cd53b9433afc530bd73fe5c7"
FIRST_BASE = "f2a352de190c0e9b2c7d4a1f6e3b5c8d9a0b1c2d"
BASE = "a0423c88b7dc1e2f3a4b5c6d7e8f9a0b1c2d3e4f"
TREE = "60ec174be2de2658d8ab870c8269cc1ee60fef63"
COMMIT = "7cf25dba0ce6abc4101efe5287ad4e1f9bd15e9e"
FOLLOWED = "merge-review-ec766e3a3fa3-a0423c88b7dc-2-2-1.md"
EARLIER = "merge-review-6f4e727a8a39-f2a352de190c-1-1-1.md"
REPAIR_FAILED = "checks/r1-1-dbb0cdabf5dd.log"
REPAIR_PASSED_FIRST = "checks/r1-1-e21217a9d352.log"
REPAIR_PASSED_SECOND = "checks/r2-1-936342b4e230.log"

# Criterion 1: what `repair-page-keeps-what-did-not-change` keeps after its cut.
REPAIR_KEPT = frozenset(
    (
        "task.json",
        "task.lock",
        "step.lock",
        "criteria.lock",
        "session.lock",
        "red.lock",
        "sessions.jsonl",
        "session-acts.jsonl",
        "task.md",
        "criteria.md",
        "session.md",
        "report.md",
        "reports/01-the-rule-of-the-touched-parts.md",
        "reports/tests-first.md",
        "notes.md",
        "handoff.md",
        "merge-review.md",
        FOLLOWED,
        "reviews/review-1.md",
        "reviews/review-2.md",
        "reviews/round-1.json",
        "reviews/round-2.json",
        "reviews/landing-1/review-1.md",
        "reviews/landing-1/round-1.json",
        "explainer/criteria-1.html",
        f"explainer/{FIRST_TIP}/explainer.html",
        f"explainer/{MERGED_HEAD}/explainer.html",
        REPAIR_FAILED,
        "media/board-before.png",
        "media/board-after.png",
    )
)
# Criterion 1: what it loses, the transcripts, the passed logs, the drafts and the expert folders.
REPAIR_GONE = frozenset(
    (
        "brief.md",
        "briefs/builder-1.md",
        "setup.log",
        "probe-1-setup.log",
        "talk-turns.md",
        "criteria-read-1.md",
        REPAIR_PASSED_FIRST,
        REPAIR_PASSED_SECOND,
        "reviews/round-1.log",
        "reviews/round-1.json.exit",
        "reviews/repair-page-keeps-what-did-not-change/round-1/claude-bugs.log",
        "reviews/repair-page-keeps-what-did-not-change/round-1/codex-adversarial.jsonl",
        "experts/2026-12-12-234609-which-text-is-the-right-acceptance/brief.md",
        "experts/2026-12-12-234609-which-text-is-the-right-acceptance/fable.md",
        f"explainer-draft/{MERGED_HEAD}.html",
        f"explainer-draft/{MERGED_HEAD}-lines.md",
        f"explainer/looks/{MERGED_HEAD}.html",
        "merge-brief-ec766e3a3fa3-a0423c88b7dc-2-2.md",
        "merge-answer-ec766e3a3fa3-a0423c88b7dc-2-2.md",
        EARLIER,
        "pr-1-4d81dac5b61d.md",
        "pr-details-1-072b7a58dd9e.md",
    )
)

# Criterion 2: the logs of task `fewer-lem-commands`.
FAILED_LOG = "checks/r1-1-1dce24037b48.log"
PASSED_IN_RED_RUN = "checks/r1-2-5a1f0c9e7b32.log"
PASSED_LOG = "checks/r2-1-0b7e4d2c9a61.log"
FEWER_REPORT = f"""# Report

Run 1 was red on the suite, and run 2 passed (`{PASSED_LOG}:7113`), so the change is green.
"""

# Criterion 5: an answer that names a folder of its own task as its measurements, and an answer
# that names an ask of another task in two of the three forms.
LOAD = "load-over-forty-on-this-mac"
UX = "question-page-ux-evaluation"
CITED = "unreachable-board-card-queue-count"
BARE = "judge-and-dialectic-start-lean"
SLUGS = frozenset((LOAD, UX, CITED, BARE))
FIRST_ASK = "ask/q1-20261210T215813Z"
SECOND_ASK = "ask/q2-20261210T220154Z"
LOAD_REPORT = f"""# Investigation: what holds the load over 40 on this Mac

How I measured. Everything is in `load-probe/` in this task directory. The samples are gzipped,
and the scripts import from `/tmp/lem-load-probe`, so copy them there before you run them again.

- `sample2.py OUT 180 5` sampled every process every 5 s, from `proc_pid_rusage` (`rusage.py`).
- Window A: 00:47:39 to 00:50:14 UTC, in `result-samples2-at-40.txt`.

The gate waits in `src/lem/app/landing/checks_gate.py`, as the task `{BARE}` saw.
"""
UX_REPORT = f"""# Investigation: the question page

### 3. One real question on both pages
The ask is `{CITED}/{FIRST_ASK}/question.md`: a heading, one picture and two blocks. Both picks
were Lem's recommendations (`task.json`, `asks[0].pages[0]`; `page-1/answer.json`). His next ask
is `.lem/state/tasks/{CITED}/{SECOND_ASK}/question.md:3`.
"""
LOAD_KEPT = frozenset(
    (
        "task.json",
        "task.lock",
        "ask.lock",
        "session.lock",
        "step.lock",
        "sessions.jsonl",
        "session-acts.jsonl",
        "task.md",
        "session.md",
        "investigation.md",
        "explainer/question-1.html",
        "load-probe/analyze2.py",
        "load-probe/rusage.py",
        "load-probe/sample2.py",
        "load-probe/result-samples2-at-40.txt",
        "load-probe/samples2.jsonl.gz",
    )
)
LOAD_GONE = frozenset(
    (
        "brief.md",
        "setup.log",
        "trial/after.json",
        "trial/after.md",
        "ask/q1-20261212T011010Z/question.md",
    )
)
CITED_KEPT = frozenset(
    (
        "task.json",
        "task.md",
        f"{FIRST_ASK}/question.md",
        f"{FIRST_ASK}/page-1/answer.json",
        f"{FIRST_ASK}/media/image-1.png",
        f"{SECOND_ASK}/question.md",
        f"{SECOND_ASK}/page-1/answer.json",
    )
)
CITED_GONE = frozenset(("setup.log", "ask/q3-20261210T230000Z/question.md"))


def landing_of(*outcomes: Outcome) -> Landing:
    """A landing whose cleanup ended, its last checks passed on the merged head with
    `outcomes`."""
    checked = Checked(
        tip=MERGED_HEAD,
        tree=TREE,
        base=BASE,
        inputs="c1bb5202c834592600e8d38340d9c55ef1db4aee9d7ebf330830e02754bafdad",
        outcome="passed",
        outcomes=outcomes,
        at=MOMENT,
    )
    return Landing(phase="ended", checked=checked)


def ended(slug: str, status: Status, landing: Landing | None = None) -> Record:
    """Task `slug` ended with `status`, its landing `landing` or one whose cleanup ended."""
    made = record(slug, status=status, since=MOMENT)
    return replace(made, landing=landing or landing_of())


def proof_of(slug: str, *documents: tuple[str, str]) -> frozenset[str]:
    """The paths of the folder of `slug` that the kept `documents` name, each a pair of the
    document's own task and its text."""
    pairs = (
        pair
        for owner, text in documents
        for pair in permitted.named_proof(text, owner, SLUGS)
    )
    return frozenset(path for folder, path in pairs if folder == slug)


def repair_record() -> Record:
    """`repair-page-keeps-what-did-not-change`: landed by the merge agent's merge of a careful
    change, after a red run 1 and a passed run 2, with two reads of the merge agent."""
    commands = (
        CommandEnd(name=SUITE, passed=False, last="failed 1", output=REPAIR_FAILED),
        CommandEnd(name=GATES, passed=True, last="passed", output=REPAIR_PASSED_FIRST),
    )
    passed = (
        CommandEnd(name=SUITE, passed=True, last="passed", output=REPAIR_PASSED_SECOND),
    )
    journal = (
        CheckEnd(at=MOMENT, outcome="red", say="red", commands=commands),
        CheckEnd(at=MOMENT, outcome="passed", say="passed", commands=passed),
    )
    reads = (
        MergeRead(
            tip=FIRST_TIP,
            base=FIRST_BASE,
            base_tree=TREE,
            verdict="call",
            dispatch=1,
            review=EARLIER,
            at=MOMENT,
        ),
        MergeRead(
            tip=MERGED_HEAD,
            base=BASE,
            base_tree=TREE,
            verdict="merge",
            dispatch=2,
            review=FOLLOWED,
            at=MOMENT,
        ),
    )
    proposed = Proposed(
        tip=MERGED_HEAD,
        base=BASE,
        green=True,
        careful=True,
        who_acts="merger",
        at=MOMENT,
    )
    merged = Merged(
        by="merger",
        via="server",
        commit=COMMIT,
        merged_head=MERGED_HEAD,
        parent=BASE,
        destination="main",
        base_merged=BASE,
        base_read=BASE,
        at=MOMENT,
    )
    outcome = Outcome(
        command=SUITE, exit=0, last="passed", output=REPAIR_PASSED_SECOND, passed=True
    )
    landing = replace(
        landing_of(outcome), proposed=proposed, reads=reads, merged=merged
    )
    made = ended("repair-page-keeps-what-did-not-change", "landed", landing)
    return replace(made, journal=journal)


def test_a_landed_task_keeps_only_the_files_of_the_list() -> None:
    """Criterion 1: a landed task whose cleanup ended keeps its record, its texts, the merge
    review the merge followed, the reviews and their results, its explainer pages, its failed
    check log and its paired pictures; its transcripts, passed logs, drafts and expert folders
    go."""
    files = REPAIR_KEPT | REPAIR_GONE

    found = permitted.kept(repair_record(), files, frozenset())

    assert found == REPAIR_KEPT, (
        f"missing {sorted(REPAIR_KEPT - found)}, kept too {sorted(found - REPAIR_KEPT)}"
    )


def fewer_record(status: Status) -> Record:
    """`fewer-lem-commands` ended with `status`: run 1 red, its suite failed and its gates
    passed; run 2 passed; and a run of an older release that kept no log."""
    first = (
        CommandEnd(name=SUITE, passed=False, last="failed 2", output=FAILED_LOG),
        CommandEnd(name=GATES, passed=True, last="passed", output=PASSED_IN_RED_RUN),
    )
    second = (CommandEnd(name=SUITE, passed=True, last="passed", output=PASSED_LOG),)
    journal = (
        CheckEnd(
            at=MOMENT,
            outcome="red",
            say="red",
            commands=(CommandEnd(name=SUITE, passed=False, last="failed 1"),),
        ),
        CheckEnd(at=MOMENT, outcome="red", say="red", commands=first),
        CheckEnd(at=MOMENT, outcome="passed", say="passed", commands=second),
    )
    outcome = Outcome(
        command=SUITE, exit=0, last="passed", output=PASSED_LOG, passed=True
    )
    made = ended("fewer-lem-commands", status, landing_of(outcome))
    return replace(made, journal=journal)


@pytest.mark.parametrize("status", ["landed", "dropped", "answered"])
def test_a_failed_log_stays_and_a_passed_log_goes_also_when_a_report_names_it(
    status: Status,
) -> None:
    """Criterion 2: the log of a command that failed in any run stays, for a task of each ended
    status; the log of a command that passed goes, in a red run too, and a report that names it
    makes it no proof."""
    slug = "fewer-lem-commands"
    files = frozenset(
        ("task.json", "report.md", FAILED_LOG, PASSED_IN_RED_RUN, PASSED_LOG)
    )
    named = proof_of(slug, (slug, FEWER_REPORT))

    found = permitted.kept(fewer_record(status), files, named)

    assert FAILED_LOG in found
    assert PASSED_IN_RED_RUN not in found
    assert PASSED_LOG not in found


def written(path: Path, body: bytes) -> None:
    """Write `body` to `path`, its folders made."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(body)


def listed(folder: Path) -> frozenset[str]:
    """Each file under `folder`, by its path in it."""
    return frozenset(
        (Path(at) / name).relative_to(folder).as_posix()
        for at, _, names in os.walk(folder)
        for name in names
    )


def test_a_dropped_task_keeps_every_file_a_resume_reads(tmp_path: Path) -> None:
    """Criterion 4: the files a resume of a dropped task reads (`carry.read_whole`, each of its
    notes, breaker documents, approval pages and the whole `media/`) and its brief stay, so a
    resume after the cut carries what it carried before; the resume and the list read one
    source, so a note a resume comes to read is one the list keeps."""
    folder = tmp_path / "gift-note-in-export"
    story = (
        "handoff.md",
        "breaker-2.md",
        "brief.md",
        "media/image-1.png",
        "media/image-2.jpg",
    )
    others = (
        "task.json",
        "explainer/breaker-1.html",
        "explainer/criteria-1.html",
        "media/capture/session.mov",
        "setup.log",
        "checks/r1-1-3c9d1e2f4a5b.log",
        "briefs/builder-1.md",
    )
    for name in (*carry.NOTES, *story, *others):
        written(folder / name, f"{name}\n".encode())
    breaker = Breaker(
        id=2,
        at=MOMENT,
        cause="criteria",
        what="the export's order is the owner's",
        document="breaker-2.md",
        handoff="handoff.md",
        explainer="breaker-1.html",
    )
    made = ended("gift-note-in-export", "dropped")
    dropped = replace(made, task=replace(made.task, decisions=(breaker,)))
    carried = frozenset((*carry.read_whole(folder), "brief.md"))

    found = permitted.kept(dropped, listed(folder), frozenset())

    assert frozenset(story) <= carried
    assert carried <= found, f"a resume reads {sorted(carried - found)}, which goes"


def answered_record() -> Record:
    """`load-over-forty-on-this-mac`: a question answered in `investigation.md`."""
    made = ended(LOAD, "answered")
    investigation = Investigation(
        kind="question",
        found="question",
        call="answer",
        report="investigation.md",
        at=MOMENT,
    )
    return replace(made, task=replace(made.task, investigation=investigation))


def test_an_answer_keeps_its_report_and_every_file_it_names_as_proof() -> None:
    """Criterion 5: an answered task keeps its report and the whole folder the report names,
    and the rest of its folder goes; an answer that names a file of another task's ask keeps
    that ask's folder whole, the answer beside it too, in the slug-first form and in the form
    `.lem/state/tasks/SLUG/...` with a line; and a task the report names by its slug alone
    keeps nothing for it."""
    documents = ((LOAD, LOAD_REPORT), (UX, UX_REPORT))
    cited = ended(CITED, "landed")
    bare = ended(BARE, "landed")

    load = permitted.kept(
        answered_record(), LOAD_KEPT | LOAD_GONE, proof_of(LOAD, *documents)
    )
    other = permitted.kept(cited, CITED_KEPT | CITED_GONE, proof_of(CITED, *documents))
    alone = permitted.kept(
        bare, frozenset(("task.json", "setup.log")), proof_of(BARE, *documents)
    )

    assert load == LOAD_KEPT, (
        f"missing {sorted(LOAD_KEPT - load)}, kept too {sorted(load - LOAD_KEPT)}"
    )
    assert other == CITED_KEPT, (
        f"missing {sorted(CITED_KEPT - other)}, kept too {sorted(other - CITED_KEPT)}"
    )
    assert alone == frozenset(("task.json",))


def test_an_answer_keeps_a_file_at_the_top_it_names_by_its_name_alone() -> None:
    """Criterion 5: a file at the folder's top that an answer names by its name alone, or as
    `./NAME`, is proof and stays; a file it does not name goes, and a bare word that names no
    file at the top keeps nothing."""
    slug = UX
    report = """# Investigation: the question page

The ask `choice-2.md` offers it as the recommended option. The fault is on record
(`./mac-mini-probe.txt`). The scan reads `rusage.py` and `checks`.
"""
    files = frozenset(
        (
            "task.json",
            "investigation.md",
            "choice-2.md",
            "mac-mini-probe.txt",
            "choice.md",
            "load-probe/rusage.py",
            "checks/r1-1-0b7e4d2c9a61.log",
        )
    )
    made = answered_record()
    answered = replace(made, task=replace(made.task, slug=slug))

    found = permitted.kept(answered, files, proof_of(slug, (slug, report)))

    assert found == frozenset(
        ("task.json", "investigation.md", "choice-2.md", "mac-mini-probe.txt")
    ), f"kept {sorted(found)}"


def an_ask(number: int, place: Place, state: State, *, taken: bool) -> Ask:
    """The ask `ask/qN-20261210T215813Z/question.md` waiting in `place`, its one question in
    `state`, and taken by the Inbox when `taken`."""
    receipt = Receipt(
        message_id=f"m{number}",
        thread_id="t1",
        url="http://localhost:19432/inbox#thread=t1",
        at=MOMENT,
        sender=Sender(by="session"),
    )
    question = Question(number=1, block="question", prompt="Which page?", state=state)
    return Ask(
        id=f"q{number}",
        kind="page",
        path=f"ask/q{number}-20261210T215813Z/question.md",
        digest="d" * 64,
        title="Which page?",
        thread="t1",
        idempotency_key=f"k{number}",
        asked=MOMENT,
        questions=(question,),
        receipt=receipt if taken else None,
        place=place,
    )


def test_an_ask_whose_question_still_waits_keeps_its_folder() -> None:
    """Criterion 1: an ask the Inbox took whose question still waits keeps its folder whole,
    its pictures in `media/` too, since the owner's Inbox shows them by their paths; so does an
    ask that waits in the session; an answered ask's folder goes."""
    asks = (
        an_ask(1, "inbox", "open", taken=True),
        an_ask(2, "session", "open", taken=False),
        an_ask(3, "inbox", "answered", taken=True),
    )
    made = answered_record()
    waiting = replace(made, task=replace(made.task, asks=asks))
    kept_files = frozenset(
        (
            "task.json",
            "ask/q1-20261210T215813Z/question.md",
            "ask/q1-20261210T215813Z/media/image-1.png",
            "ask/q2-20261210T215813Z/question.md",
        )
    )
    gone = frozenset(
        (
            "ask/q3-20261210T215813Z/question.md",
            "ask/q3-20261210T215813Z/media/image-1.png",
        )
    )

    found = permitted.kept(waiting, kept_files | gone, frozenset())

    assert found == kept_files, (
        f"missing {sorted(kept_files - found)}, kept too {sorted(found - kept_files)}"
    )


def test_a_failed_command_with_no_log_keeps_each_log_the_record_cannot_place() -> None:
    """Criterion 2: a check end written before Lem kept a command's log names a failed command
    with no log, so each log of `checks/` that no command on record names stays; the log a
    passed command names goes."""
    passed_log = "checks/r2-1-e6c1ed3630a9.log"
    unplaced = frozenset(
        ("checks/r1-1-3c9d1e2f4a5b.log", "checks/r1-2-5a1f0c9e7b32.log")
    )
    journal = (
        CheckEnd(
            at=MOMENT,
            outcome="red",
            say="red",
            commands=(
                CommandEnd(name="bash tests/all.sh", passed=False, last="failed"),
            ),
        ),
        CheckEnd(
            at=MOMENT,
            outcome="passed",
            say="passed",
            commands=(
                CommandEnd(name=SUITE, passed=True, last="passed", output=passed_log),
            ),
        ),
    )
    made = ended("board-answered-question-closes", "landed")
    old = replace(made, journal=journal)

    found = permitted.kept(old, unplaced | {"task.json", passed_log}, frozenset())

    assert unplaced <= found, f"a failed run's log goes: {sorted(unplaced - found)}"
    assert passed_log not in found


def test_the_record_beside_each_kept_merge_page_stays() -> None:
    """Criterion 1: the record beside each merge page (`explainer/TIP/explainer.json`), whose
    made time and round order the Overview's rows, stays with its page; a record with no page
    beside it, and a copy under `explainer/looks/`, go."""
    pages = frozenset(
        (
            f"explainer/{FIRST_TIP}/explainer.html",
            f"explainer/{MERGED_HEAD}/explainer.html",
        )
    )
    records = frozenset(
        (
            f"explainer/{FIRST_TIP}/explainer.json",
            f"explainer/{MERGED_HEAD}/explainer.json",
        )
    )
    gone = frozenset(
        (
            f"explainer/{SECOND_TIP}/explainer.json",
            f"explainer/looks/{MERGED_HEAD}.json",
        )
    )

    found = permitted.kept(repair_record(), pages | records | gone, frozenset())

    assert records <= found, f"a merge page's record goes: {sorted(records - found)}"
    assert not gone & found, f"kept too {sorted(gone & found)}"


def test_a_picture_that_a_kept_document_names_stays(tmp_path: Path) -> None:
    """Criterion 1: the owner's picture that a kept document of the task names stays, in any
    form: `task.md` by its bare name at the folder's top, `criteria.md` as a path of `media/` in
    plain text, and an agent's report as an image's target beside it (`../media/NAME.png`); a
    picture that only a document that goes names, and a picture no document names, go."""
    slug = "long-card-values-sit-well"
    folder = tmp_path / TASKS / slug
    texts = {
        "task.md": "The owner's picture is `owner-screenshot.png` in this task directory.\n",
        "criteria.md": "3. The value sits on one line (media/long-value.png).\n",
        "reports/04-board-row.md": "![The chip](../media/limit-chip-card.png)\n",
        "brief.md": "The old look is `media/old-look.png`.\n",
    }
    pictures = frozenset(
        ("owner-screenshot.png", "media/long-value.png", "media/limit-chip-card.png")
    )
    gone = frozenset(("media/old-look.png", "media/unnamed.png", "brief.md"))
    for name, text in texts.items():
        written(folder / name, text.encode())
    for name in (*pictures, *gone - texts.keys(), "task.json"):
        written(folder / name, b"picture")
    made = ended(slug, "landed")

    proof = named.named_of(tmp_path, (made,)).get(slug, frozenset())
    found = permitted.kept(made, listed(folder), proof)

    assert pictures <= found, f"the owner's picture goes: {sorted(pictures - found)}"
    assert not gone & found, f"kept too {sorted(gone & found)}"


def test_a_picture_that_a_kept_explainer_page_shows_stays(tmp_path: Path) -> None:
    """Criterion 1: an unpaired picture of `media/` that a kept explainer page shows by its path
    stays: the merge page of `codex-can-drive-a-task` names it in its caption and in its
    Markdown copy, and an approval page loads one beside it (`../media/NAME.png`), its quotes
    as HTML entities; a picture that only a copy under `explainer/looks/` names, and one that no
    page names, go."""
    slug = "codex-can-drive-a-task"
    folder = tmp_path / TASKS / slug
    shown = "media/install-codex-block-1280.png"
    merge_page = (
        '<figure class="shot"><img alt="Set up Codex" src="data:image/png;base64,iVBORw0KGgo=">'
        "<figcaption>The new part at 1280 px (media/install-codex-block-1280.png of the "
        "task).</figcaption></figure>\n"
        f"![The new part](.lem/state/tasks/{slug}/media/install-codex-block-1280.png)\n"
    )
    pages = {
        f"explainer/{FIRST_TIP}/explainer.html": merge_page,
        "explainer/criteria-1.html": "<img src=&quot;../media/criteria-row.png&quot;>\n",
        f"explainer/looks/{FIRST_TIP}.html": '<img src="../../media/old-look.png">\n',
    }
    pictures = frozenset((shown, "media/criteria-row.png"))
    gone = frozenset(("media/old-look.png", "media/unnamed.png"))
    for name, text in pages.items():
        written(folder / name, text.encode())
    for name in (*pictures, *gone, "task.json"):
        written(folder / name, b"picture")
    made = ended(slug, "landed")

    proof = named.named_of(tmp_path, (made,)).get(slug, frozenset())
    found = permitted.kept(made, listed(folder), proof)

    assert pictures <= found, f"a kept page's picture goes: {sorted(pictures - found)}"
    assert not gone & found, f"kept too {sorted(gone & found)}"
