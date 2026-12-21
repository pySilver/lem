"""The overviews of the tabs Checks and review and Criteria and decisions, the rows Timeline
keeps in view, and the fold of a command's last line on the board.

The overview of Checks and review says the result of the newest run of the checks by the one rule
of `model/landing/checks_result.py`, with its commit and its length, then the newest round of the
review, then who merged the change, or who merges it: the owner once a merge review calls him,
while his approval stands, while GitHub's queue holds his merge and while his word holds it. The
overview of Criteria and decisions puts first the answer that waits for the owner on a criterion
his help on a breaker changed, and says not green of a change as green does. Timeline keeps in
view a run that the checks ran again after a review's repair, and that review round. A command's
last line goes into a closed fold on Checks and review and on Timeline, which shows it byte for
byte when opened: no `inline` filter makes markup of it, so names over a word limit stay whole.

Each case calls the tab's view with a record, and the fold's case draws the tab's template with
the board's own Jinja environment; no server, no browser."""

import re
from datetime import timedelta
from html.parser import HTMLParser
from typing import TYPE_CHECKING, NamedTuple

import msgspec
import pytest
from msgspec.structs import replace

from fakes.records import MOMENT, record
from lem.board.pages import render
from lem.board.views import rounds
from lem.board.views.checks import tab as checks_tab
from lem.board.views.criteria import tab as criteria_tab
from lem.board.views.timeline import view as timeline_view
from lem.board.views.world import Seen
from lem.model.asks import change_ask
from lem.model.asks.change_back import back_why
from lem.model.criteria import contract
from lem.model.landing import green, merge_texts
from lem.model.owner.looks import MergeBasis
from lem.records.asks import Answer
from lem.records.journal.landing import CheckEnd, ReviewRound
from lem.records.journal.task import StateNoted
from lem.records.landing.checks import Checked, Outcome
from lem.records.landing.merge import MergeAccepted
from lem.records.landing.propose import MergeRead, Standing
from lem.records.landing.record import Landing
from lem.records.landing.review import Counts
from lem.records.work import Span
from unit.board.views.small import live, world
from unit.landing import worlds
from unit.landing.green.test_green import (
    BACK,
    FOLLOW,
    HELP,
    MOVED,
    NO,
    STOP,
    WAITS,
    YES,
    asked,
    said,
)
from unit.landing.proposals import LATER, TESTED, UNTESTED, changed, full

if TYPE_CHECKING:
    from collections.abc import Callable

    from lem.records.asks import Ask
    from lem.records.decisions import CriterionChanged
    from lem.records.record import Record

SLUG = "repair-page-keeps-what-did-not-change"
TIP = "d432457145c1bfc2cd53b9433afc530bd73fe5c7"
SHORT = TIP[:9]
BASE = "5a10fdebc0e1f2a3b4c5d6e7f8091a2b3c4d5e6f"
MERGE = "c" * 40
COMMAND = ".venv/bin/python -I -B tests --level landing"
OUTPUT = "checks/landing-1.txt"
RUN = "run-3"
SECONDS = 233
# The test entry's last line: its totals, then each text over its soft word limit, with a `**`,
# a `</details>` and a fence of three backticks in it, 3,729 characters long.
HEAD = "total: collected 1942, passed 1942, skipped 0, failed 0, status **ok**; over the limit: "
TRAP = 'docs/board.md: 26 words, "</details> then ``` and more ..."'
FINDING = 'docs/pull-request.md: 26 words, "When the checks find it ..."; '
LENGTH = 3729
LAST = (HEAD + TRAP + "; " + FINDING * 80)[:LENGTH]
# The run's start and its end: its `checks` span, and its `CheckEnd` 233 s later.
START = MOMENT + timedelta(minutes=10)
END = START + timedelta(seconds=SECONDS)
# The end of a run before a review's repair, and the review round that left the must-fix.
FIRST = START - timedelta(minutes=30)
REVIEWED = START - timedelta(minutes=20)


def at(moment: object) -> str:
    """A moment as the journal writes it."""
    return msgspec.json.encode(moment).decode().strip('"')


def landed() -> Record:
    """The landed task: its checks passed on `TIP` in 233 s with the one command whose last line
    is `LAST`, one round of the review, and the owner's merge."""
    passed = Outcome(command=COMMAND, exit=0, last=LAST, output=OUTPUT, passed=True)
    checked = Checked(
        tip=TIP,
        tree="e" * 40,
        base=BASE,
        inputs="inputs",
        outcome="passed",
        outcomes=(passed,),
        run=RUN,
        at=START,
    )
    end = msgspec.convert(
        {
            "kind": "check-end",
            "at": at(END),
            "outcome": "passed",
            "say": f"{SLUG}: the checks passed; nothing for you",
            "tip": TIP,
            "seconds": SECONDS,
            "run": RUN,
            "commands": [
                {
                    "name": COMMAND,
                    "passed": True,
                    "last": LAST,
                    "output": OUTPUT,
                    "exit": 0,
                }
            ],
        },
        type=CheckEnd,
    )
    merged = replace(worlds.MERGED, by="owner", commit=MERGE, at=END)
    landing = Landing(
        checked=checked, reviews=(replace(worlds.REVIEWED, tip=TIP),), merged=merged
    )
    span = Span(name="checks", start=START, end=END)
    made = record(SLUG, status="landed", spans=(span,))
    return replace(made, landing=landing, journal=(*made.journal, end))


def test_criterion_2_the_overview_of_checks_says_the_run_then_the_review_then_the_merge() -> (
    None
):
    """The overview's verdict is the newest run's result on its commit and in its length, and
    its strip names the checks, then the newest round of the review with its verdict, then who
    merged the change, in this order."""
    found = landed()
    seen = Seen(record=found, session=live())
    tab = checks_tab.checks(world(seen), seen)
    glance = getattr(tab, "glance", None)
    assert glance is not None, "the tab Checks and review opens with no overview"
    assert glance.look == "done", "the overview of a passed run is not green"
    assert SHORT in glance.verdict, "the verdict does not name the run's commit"
    assert re.search(rf"\b{SECONDS}\b", glance.verdict), (
        "the verdict does not give the run's length"
    )
    checks, review, merge = glance.steps
    assert checks.look == "done"
    assert found.landing is not None
    assert review.title == rounds.line(found.landing.reviews[-1], found.landing)
    assert MERGE[:9] in (merge.sub or ""), "the last step does not name the merge"
    assert merge.look == "done"


CALLED = MergeRead(
    tip=worlds.TIP,
    base=worlds.BASE,
    base_tree=worlds.TREE,
    verdict="call",
    why="Verdict: call.",
    at=worlds.MOMENT,
)


def called() -> Record:
    """A green proposal that the merge agent may merge, then a merge review of its tip on
    origin's base that calls the owner."""
    return worlds.task("open", **worlds.OPENED, reads=(CALLED,))


def his_merge_stands() -> Record:
    """The task of `called`, then the owner's approval of its merge, which stands."""
    found = called()
    digest = merge_texts.digest_of(
        merge_texts.reasons_now(found), contract.mark(found.task)
    )
    kept = Standing(
        tip=worlds.TIP, reasons_digest=digest, by_act="board", at=worlds.MOMENT
    )
    return worlds.task("open", **worlds.OPENED, reads=(CALLED,), standing=kept)


def his_merge_queued() -> Record:
    """A green proposal that the merge agent may merge, and the owner's merge of it, which
    GitHub's queue holds."""
    queued = MergeAccepted(
        tip=worlds.TIP, at=worlds.MOMENT, queued="2", by="owner", via="server"
    )
    return worlds.task("open", **worlds.OPENED, accepted=queued)


def his_hold_before_the_read() -> Record:
    """A green proposal that the merge agent may merge, then the owner's word that he reviews
    it before the merge (`/lem hold-merge`), with no merge review of its tip yet."""
    found = worlds.task("open", **worlds.OPENED)
    return replace(found, task=replace(found.task, owner_review=worlds.MOMENT))


def agents_read_says_merge() -> Record:
    """A green proposal that the merge agent may merge, and its read of the tip says merge."""
    return worlds.task("open", **worlds.OPENED, reads=(worlds.READ,))


# Each open task, and the look of the last step of the strip: the owner's (`you`) when he merges
# it, else the merge agent's (`quiet`).
MERGES_NOW: dict[str, tuple[Callable[[], Record], str]] = {
    "a merge review calls him": (called, "you"),
    "his merge stands": (his_merge_stands, "you"),
    "his merge is in GitHub's queue": (his_merge_queued, "you"),
    "his hold before the merge review": (his_hold_before_the_read, "you"),
    "the merge agent's read says merge": (agents_read_says_merge, "quiet"),
}


@pytest.mark.parametrize("row", MERGES_NOW)
def test_criterion_2_the_overview_of_checks_names_who_merges_it_now(row: str) -> None:
    """A proposed change, not merged: the last step of the strip names who merges it by the
    merge's own facts, the owner, in his look, while the merge waits for him, his approval
    stands, his merge is queued on GitHub or his word holds it; else the merge agent."""
    made, look = MERGES_NOW[row]
    basis = MergeBasis(tree=worlds.TREE, land="agent")
    seen = Seen(record=made(), session=live(), basis=basis)
    glance = getattr(checks_tab.checks(world(seen), seen), "glance", None)
    assert glance is not None, "the tab Checks and review opens with no overview"
    merge = glance.steps[-1]
    assert merge.look == look, "the strip does not name who merges it"


# Criterion 7's verdict lines, word for word (the owner's word of 2026-12-13): while his Yes or No
# on criterion 1 waits, and once his Yes is on record, for the change by decision 2 (`MOVED`).
WAITS_SAID = "Your Yes or No on criterion 1 waits: it changed by decision 2"
ANSWERED_SAID = "You approved 2 criteria; 1 changed after, by decision 2"


# The texts criterion 1 moves between: as approved, after his help on breaker 1, and his words
# after his No.
Z = "The file holds the word z."
Y = "The file holds the word y."
# His help on breaker 1 changes criterion 1 (change 3); his No records it back (change 4) and
# Lem asks what it should say (`FOLLOW`); his words make change 5, with its own Yes or No.
HIS = replace(MOVED, was=TESTED.text, now=Z)
UNDONE = replace(BACK, was=Z, now=TESTED.text)
WORDS = Answer(words=Y, source="typed", at=LATER)
FOLLOWED = replace(
    FOLLOW, questions=(replace(FOLLOW.questions[0], state="answered", answer=WORDS),)
)
AGAIN = changed(
    5, "changed", 1, "his words", was=TESTED.text, now=Y, decision=2, at=LATER
)
ASKED_AGAIN = replace(
    WAITS, id="a3", path="asks/a3.md", idempotency_key="k3", change=AGAIN.id
)
YES_AGAIN = asked(3, AGAIN.id, said(change_ask.CONFIRMED))
NO_AGAIN = asked(3, AGAIN.id, said(change_ask.REFUSED))
UNDONE_AGAIN = changed(
    6, "changed", 1, back_why(1, NO_AGAIN), was=Y, now=TESTED.text, decision=2, at=LATER
)
FOLLOW_AGAIN = asked(4, AGAIN.id, None)
# His help changes criterion 2 (change 3); while his Yes or No waits, the lead adds a criterion
# before it (change 4), so his No records criterion 3 back (change 5).
HIS_SECOND = changed(
    3, "changed", 2, "his help on breaker 1", was=UNTESTED.text, now=Z, decision=2
)
ADDED = changed(4, "added", 1, "a step first", now="The page opens first.", by="lead")
MOVED_BACK = changed(
    5, "changed", 3, back_why(3, NO), was=Z, now=UNTESTED.text, decision=2, at=LATER
)


class End(NamedTuple):
    """The changes after breaker 1 and his help, the asks, and what the overview shows: its
    verdict word for word, or the number of the criterion whose follow question waits; the
    count of its flags of changes; and the look of each change's row of the fold, by its id."""

    changes: tuple[CriterionChanged, ...]
    asks: tuple[Ask, ...]
    verdict: str | int
    flags: int
    rows: tuple[tuple[int, str], ...]


ENDS = [
    pytest.param(
        End((HIS,), (WAITS,), WAITS_SAID, 1, ((3, "you"),)),
        id="his-yes-or-no-waits",
    ),
    pytest.param(
        End((HIS,), (YES,), ANSWERED_SAID, 0, ((3, "done"),)),
        id="his-yes-confirms",
    ),
    pytest.param(
        End((HIS, UNDONE), (NO, FOLLOW), 1, 0, ((3, "done"), (4, "done"))),
        id="his-first-no",
    ),
    pytest.param(
        End(
            (HIS, UNDONE, AGAIN),
            (NO, FOLLOWED, ASKED_AGAIN),
            WAITS_SAID,
            1,
            ((3, "done"), (4, "done"), (5, "you")),
        ),
        id="lem-s-follow-question-answered",
    ),
    pytest.param(
        End(
            (HIS, UNDONE, AGAIN),
            (NO, FOLLOWED, YES_AGAIN),
            ANSWERED_SAID,
            0,
            ((3, "done"), (4, "done"), (5, "done")),
        ),
        id="his-yes-confirms-his-words",
    ),
    pytest.param(
        End(
            (HIS, UNDONE, AGAIN, UNDONE_AGAIN),
            (NO, FOLLOWED, NO_AGAIN, FOLLOW_AGAIN),
            1,
            0,
            ((3, "done"), (4, "done"), (5, "done"), (6, "done")),
        ),
        id="his-no-reverses-his-words",
    ),
    pytest.param(
        End(
            (HIS_SECOND, ADDED, MOVED_BACK),
            (NO, FOLLOW),
            3,
            1,
            ((3, "done"), (4, "you"), (5, "done")),
        ),
        id="an-added-criterion-moves-the-number",
    ),
]


@pytest.mark.parametrize("end", ENDS)
def test_the_overview_of_criteria_reads_each_change_as_the_pull_request_does(
    end: End,
) -> None:
    """The verdict names the answer that waits for the owner next: his Yes or No on a change, or
    Lem's question after his No, by the number of the change back, in the owner's look while it
    waits; the flags and the fold's rows
    say not green of exactly the changes green gives a reason."""
    made = full(decisions=(STOP, HELP, *end.changes), asks=end.asks)
    seen = Seen(record=made, session=live())
    glance = getattr(criteria_tab.criteria(world(seen), seen), "glance", None)
    assert glance is not None, "the tab Criteria and decisions opens with no overview"
    if isinstance(end.verdict, str):
        assert glance.verdict == end.verdict
    else:
        assert "Yes or No" not in glance.verdict, (
            "his Yes or No on a refused change waits"
        )
        named = re.findall(r"criterion (\d+)", glance.verdict, re.IGNORECASE)
        assert set(named) == {str(end.verdict)}, "the follow question is not named"
    if end.verdict == ANSWERED_SAID:
        assert (glance.look, glance.icon) == ("done", "check")
    else:
        assert glance.look == "you", "the answer that waits is not in the owner's look"
    step = next(one for one in glance.steps if "changed after" in one.label)
    expected = ("you", "triangle-exclamation") if end.flags else ("done", "check")
    assert (step.look, step.icon) == expected
    reasons = green.changed(made)
    # A flag of a change opens no row; a breaker's and a decision's open theirs.
    changes = [flag for flag in glance.flags if flag.link is None]
    assert len(changes) == end.flags == len(reasons)
    assert glance.fold is not None
    rows = {row.id: row.look for row in glance.fold.rows}
    looks = {f"crit-change-{number}": look for number, look in end.rows}
    assert {name: rows.get(name) for name in looks} == looks
    flagged = {f"crit-change-{one.key.subject}" for one in reasons}
    assert flagged == {name for name, look in looks.items() if look == "you"}


def repaired() -> Record:
    """The landed task of `landed`, whose landing began, then whose checks passed on `BASE`, then
    whose review round left a must-fix that a builder repaired before the checks ran again on
    `TIP`, all in the preparing phase: no new round of the landing (`LandAgain`) between."""
    found = landed()
    began = StateNoted(at=FIRST - timedelta(minutes=1), status="landing", line="")
    first = msgspec.convert(
        {
            "kind": "check-end",
            "at": at(FIRST),
            "outcome": "passed",
            "say": f"{SLUG}: the checks passed; nothing for you",
            "tip": BASE,
            "seconds": SECONDS,
            "run": "run-2",
        },
        type=CheckEnd,
    )
    must = replace(
        worlds.REVIEWED, tip=BASE, findings=(), to_file=(), counts=Counts(must_fix=1)
    )
    review = ReviewRound(at=REVIEWED, review=must)
    *before, end = found.journal
    return replace(found, journal=(*before, began, first, review, end))


def test_criterion_6_timeline_keeps_the_run_before_a_review_s_repair_and_its_cause() -> (
    None
):
    """A pass, a review round with a must-fix, its repair and a second pass, with no new round
    of the landing between: Timeline keeps in view the first pass, the run that ran again, and
    the review round that made the checks run again, its cause; the start's routine move goes
    in the fold of every other event."""
    seen = Seen(record=repaired(), session=live())
    tab = timeline_view.timeline(world(seen), SLUG)
    more = getattr(tab, "more", None)
    assert more is not None, "Timeline folds no event"
    shown = {event.at.at for event in tab.feed}
    folded = {event.at.at for event in more}
    assert {FIRST, REVIEWED} <= shown, (
        "Timeline folds the run before the review's repair or its cause"
    )
    assert FIRST - timedelta(minutes=1) in folded


class Folds(HTMLParser):
    """The text of each `<pre>` of a page that sits in a `<details>` with no `open`, as a
    browser shows it once the fold opens."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.folds: list[bool] = []
        self.held: list[str] | None = None
        self.texts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "details":
            self.folds.append(all(name != "open" for name, _ in attrs))
        if tag == "pre" and self.folds and all(self.folds):
            self.held = []

    def handle_endtag(self, tag: str) -> None:
        if tag == "pre" and self.held is not None:
            self.texts.append("".join(self.held))
            self.held = None
        if tag == "details" and self.folds:
            self.folds.pop()

    def handle_data(self, data: str) -> None:
        if self.held is not None:
            self.held.append(data)


def checks_page(seen: Seen) -> tuple[str, object]:
    """The template and the input of the tab Checks and review."""
    return "task/checks.html", checks_tab.checks(world(seen), seen)


def timeline_page(seen: Seen) -> tuple[str, object]:
    """The template and the input of the tab Timeline."""
    return "task/timeline.html", timeline_view.timeline(world(seen), SLUG)


@pytest.mark.parametrize(
    "page", [checks_page, timeline_page], ids=["checks", "timeline"]
)
def test_criterion_9_the_fold_of_the_board_opens_on_the_last_line_byte_for_byte(
    page: Callable[[Seen], tuple[str, object]],
) -> None:
    """The tab holds the command's last line in a closed fold, and opened, the fold shows the
    3,729 characters as the record has them, its `**`, its `</details>` and its backticks as
    text."""
    seen = Seen(record=landed(), session=live())
    name, tab = page(seen)
    parts = render.ENV.get_template("parts.html").make_module(
        {"symbols": render.SYMBOLS}
    )
    html = render.ENV.get_template(name).render(
        tab=tab, native=True, symbols=render.SYMBOLS, p=parts
    )
    folds = Folds()
    folds.feed(html)
    assert LAST in folds.texts, "no closed fold opens on the last line whole"
