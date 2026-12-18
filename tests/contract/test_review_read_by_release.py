"""The last published release reads the records of the night, the retro and the scan that this
release writes with its review (`docs/plans/2026-12-13-repository-review-one-message.md`,
criterion 7; AGENTS.md, "A change of the form of a record takes two releases").

A day of lem: two runs of the night, one of which proposes nothing, a retro whose read ends with
its count of builder decisions, and a scan's proposal filed in lem. The judge passes one proposal
of each kind with its harm and refutes one, the retro's step 7 sends the review with its explainer
page, and the next day's retro, which proposes nothing, sends its count alone. Each record is
written by this checkout's own add, verdict, review and tell (`adding.added`,
`verdicting.judged`, `review_due.reviewed`, `telling.told`), on the fake Inbox.

Then the code of the tag of `BEFORE` (`tests/unit/store/before.py`) reads that state folder, as
`test_split_read_by_release.py` reads its records: `tests/unit/store/before_tree.py` gives the
tag's `src` by `git archive`, and a child Python of the same `.venv` reads with it first on its
path. It reads each day record with no refusal; its list gives no proposal waiting for a verdict,
so its judge judges none again, and each pass as one whose item is not there (decision 1 of the
plan of the whole), since no pass wrote an item; its tell finds every run told, so it sends no
message of its own; and it reads each told file's receipt.

The scan's review lives in Lem's home folder (`docs/plans/2026-12-14-scan-review-in-lem-home.md`,
criterion 1; decisions 7 and 9): Joe's scan files a proposal in shop and one in blog, each
judge passes its own, `lem scan review` and `lem scan tell` send the one home review with the
run's told file. From 0.4.34 the tag finds no second review due while both questions stay
open. Joe keeps shop's finding. The tag then reads Lem's home folder and each repository's
`scans/`: its next scan's read of the list reads both checkouts with no
refusal and no undecided proposal. It lists shop's kept finding with its item and, from 0.4.34,
blog's open one with no item, so it files neither again. It reads the home review's receipt
and finds no run to tell, and the scan's claim, which waits for Joe's reply.
"""

import datetime as dt
import json
import subprocess
import sys
from typing import TYPE_CHECKING

from fakes.plannotator import FakePlannotator
from lem.addons.proposals import adding, review_due, telling, verdicting, verdicts
from lem.addons.proposals.given import Given, RunGiven
from lem.addons.scan import claims, picks
from lem.ports.plannotator_threads import ThreadAnswer
from lem.store import places
from unit.scan.world import SCAN, SECOND, Mac, finding, run_of
from unit.store.before import BEFORE
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from pathlib import Path

MON = dt.date(2026, 12, 14)
TUE = dt.date(2026, 12, 15)
COUNT = "builder decisions the plan did not take: 7 in 2 tasks (gift-note 4, export 3)"
# The child: what the tag's own code reads of the state folder; it stops when the `lem` it
# imported is not the tag's. The tell's plan is `told_plan.planned` where the tag has it (0.4.31
# and 0.4.32), else `told_plan.plan_of`, which writes nothing, with each send it carries.
CHILD = """
import json
import sys
from pathlib import Path

src, state = sys.argv[1:]
sys.path.insert(0, src)
import lem
from lem.addons.proposals import days, listing, notes_open, told_plan

if not Path(lem.__file__).resolve().is_relative_to(Path(src).resolve()):
    raise SystemExit(f"the child read lem from {lem.__file__}, not from the tag's {src}")
state = Path(state)
read = listing.listed(state)
if hasattr(told_plan, "planned"):
    sends, _ = told_plan.planned(state)
else:
    plan = told_plan.plan_of(state)
    sends = (*plan.waiting, *(made.send for made in plan.made))
print(json.dumps({
    "records": sorted(f"{kind} of {record.date}" for kind, _, record in days.every(state)),
    "undecided": [one.name for one in read.undecided],
    "passed": sorted([one.name, one.there] for one in read.passed),
    "sends": [path.name for _, path in sends],
    "receipts": len(notes_open.receipts_of(state)),
}))
"""


def proposed(moves: tuple[str, ...], read: str = "the code") -> RunGiven:
    """A run that proposes `moves`, after its read `read`."""
    given = tuple(
        Given(
            area="tests",
            move=move,
            body=f"Why: {move.lower()}",
            source="the records",
            where="tests/serve.py",
        )
        for move in moves
    )
    return RunGiven(read=read, proposals=given)


def at(day: dt.date, hour: int) -> dt.datetime:
    """The moment `hour` o'clock of `day`."""
    return dt.datetime.combine(day, dt.time(hour), tzinfo=dt.UTC)


def passed(name: str, harm: int) -> verdicts.VerdictGiven:
    """The judge's pass of `name` with the harm `harm`."""
    return verdicts.VerdictGiven(
        proposal=name, passed="tests", harm=harm, why=f"{name} costs a run"
    )


def step_seven(
    inbox: FakePlannotator, checkout: Path, state: Path, day: dt.date
) -> str:
    """The retro's step 7 on `day`: `lem proposals review`, then one `lem proposals tell`, with
    an explainer page that names each chosen finding when a review is due; what went."""
    due = review_due.reviewed(state, checkout, day)
    page = None
    if due.due == "review":
        path = checkout.parent / f"page-{day}.html"
        names = "".join(f"<li>{one.name}</li>" for one in due.findings)
        path.write_text(f"<html><body><ul>{names}</ul></body></html>", "utf-8")
        page = str(path)
    return telling.told(inbox, checkout, state, at(day, 7), page).went


def test_the_release_before_reads_the_records_of_the_review_with_no_refusal(
    tmp_path: Path,
    release_src: Path,
) -> None:
    space = workspace(tmp_path / "lem")
    state = space.state
    adding.added(state, "night", MON, proposed(("Wait", "Retry")), at(MON, 3))
    adding.added(state, "night", MON, proposed(()), at(MON, 4))
    retro = proposed(("Time",), f"the tasks since the last retro\n{COUNT}")
    adding.added(state, "retro", MON, retro, at(MON, 6))
    adding.added(state, "scan", MON, proposed(("Name",)), at(MON, 5))
    given = verdicts.VerdictsGiven(
        verdicts=(
            passed("night of 2026-12-14 #1", 4),
            verdicts.VerdictGiven(proposal="night of 2026-12-14 #2", refuted="no"),
            passed("retro of 2026-12-14 #1", 3),
            passed("scan of 2026-12-14 #1", 2),
        )
    )
    verdicting.judged(state, given, MON)
    inbox = FakePlannotator()
    monday = step_seven(inbox, space.checkout, state, MON)
    tuesday = proposed((), f"the tasks since the last retro\n{COUNT}")
    adding.added(state, "retro", TUE, tuesday, at(TUE, 6))
    went = (monday, step_seven(inbox, space.checkout, state, TUE))
    assert went == ("review", "count"), went

    ran = subprocess.run(
        [sys.executable, "-I", "-B", "-c", CHILD, str(release_src), str(state)],
        capture_output=True,
        text=True,
        check=False,
        timeout=120,
    )

    assert ran.returncode == 0, ran.stderr
    read = json.loads(ran.stdout)
    assert read["records"] == [
        "night of 2026-12-14",
        "retro of 2026-12-14",
        "retro of 2026-12-15",
        "scan of 2026-12-14",
    ]
    assert read["undecided"] == []
    assert read["passed"] == [
        ["night of 2026-12-14 #1", False],
        ["retro of 2026-12-14 #1", False],
        ["scan of 2026-12-14 #1", False],
    ]
    assert read["sends"] == []
    assert read["receipts"] == 3


# Both reads of the scan use the tag's code and the same moment.
SCAN_IMPORTS = """
import datetime as dt
import json
import sys
from pathlib import Path

src, home, until = sys.argv[1:]
sys.path.insert(0, src)
import lem

if not Path(lem.__file__).resolve().is_relative_to(Path(src).resolve()):
    raise SystemExit(f"the child read lem from {lem.__file__}, not from the tag's {src}")
home = Path(home)
until = dt.datetime.fromisoformat(until)
"""
DUE_CHILD = """
from lem.addons.scan import home_due
from lem.store import reviewer_items

with reviewer_items.held(home):
    review = home_due.chosen_of(home, until.date())
print(json.dumps({"due": review.due}))
"""
SCAN_CHILD = """
import msgspec
from lem.addons.proposals import days
from lem.addons.scan import claims, history, past, reading, telling, told
from lem.records.scan_runs import Receipt

folder = claims.folder_of(home)
claim = claims.read(folder)
kept = history.kept(folder)
runs = past.ended_runs(kept)
((_, run),) = runs
path = told.path_of(folder, run).with_suffix(".json")
receipt = msgspec.json.decode(path.read_bytes(), type=Receipt)
assert receipt.run == run.at
reads = reading.reads_of(home, kept, until)
print(json.dumps({
    "claim": None if claim is None else [claim.session, claim.at.isoformat()],
    "runs": len(runs),
    "message_id": receipt.message_id,
    "untold": len(telling.untold(folder)),
    "checkouts": sorted([one.name, list(one.undecided)] for one in reads.checkouts),
    "gone": [one.path for one in reads.gone],
    "filed": sorted([one.checkout, one.name, one.item_path] for one in reads.filed),
    "records": sorted(
        f"{Path(one.path).name}: {kind} of {record.date}"
        for one in reads.checkouts
        for kind, _, record in days.every(Path(one.path) / ".lem" / "state")
    ),
}))
"""
# The name the scan's first proposal of the day gets in each repository.
SCANNED = "scan of 2026-12-08 #1"
ITEM = "proposal-scan-2026-12-08-1.md"


def scan_by_tag(src: Path, home: Path, child: str) -> dict[str, object]:
    """What the tag reads of the scan before or after Keep."""
    ran = subprocess.run(
        [
            sys.executable,
            "-I",
            "-B",
            "-c",
            SCAN_IMPORTS + child,
            str(src),
            str(home),
            SECOND.isoformat(),
        ],
        capture_output=True,
        text=True,
        check=False,
        timeout=120,
    )
    assert ran.returncode == 0, ran.stderr
    return json.loads(ran.stdout)


def expected_filed(shop: Path, blog: Path) -> list[list[str | None]]:
    """The tag reads the pass's copy until it knows the path of the item Keep wrote."""
    folder = "docs/backlog"
    if BEFORE in {"0.4.33", "0.4.34"}:
        folder = ".lem/state/backlog"
    kept: list[str | None] = [str(shop), SCANNED, f"{folder}/{ITEM}"]
    if BEFORE == "0.4.33":
        return [kept]
    return [[str(blog), SCANNED, None], kept]


def came_back(mac: Mac, checkout: Path, cause: str) -> dict[str, object]:
    """A finding of `cause`, owned by `checkout` and seen in two of its tasks."""
    moment = dt.datetime(2026, 12, 7, 10, tzinfo=dt.UTC)
    sessions = [
        (checkout, mac.session(checkout, task, moment, f"{checkout.name}-{task}"))
        for task in ("gift-note", "export-order")
    ]
    return finding(checkout, sessions, cause)


def test_the_release_before_reads_the_home_folder_and_the_scans_of_the_home_review(
    tmp_path: Path,
    release_src: Path,
) -> None:
    mac = Mac(tmp_path)
    shop = mac.checkout("shop")
    blog = mac.checkout("blog")
    found = (
        came_back(mac, shop, "the checks ran from the main checkout"),
        came_back(mac, blog, "the docs build skipped the plans"),
    )
    mac.begin(SCAN)
    mac.end(run_of(*found), SCAN)
    for checkout in (shop, blog):
        given = verdicts.VerdictsGiven(verdicts=(passed(SCANNED, 4),))
        verdicting.judged(places.state_of(checkout), given, SCAN.date())
    due = mac.review(SECOND)
    labels = "".join(f"<li>{one.label}</li>" for one in due.findings)
    page = tmp_path / "page-1.html"
    page.write_text(f"<html><body><ul>{labels}</ul></body></html>", "utf-8")
    told = mac.tell(SECOND, str(page))
    assert (told.went, len(told.sent)) == ("review", 1), told
    # 0.4.33 tells runs alone. After Keep the home review has a different set of questions.
    if BEFORE != "0.4.33":
        assert scan_by_tag(release_src, mac.home, DUE_CHILD)["due"] == "nothing"
    ((sent, _),) = mac.inbox.messages
    shops = next(one for one in sent.questions if f"{SCANNED} in shop" in one.prompt)
    keep = {f"{sent.message_id}/{shops.key}": ThreadAnswer(selected=("Keep",))}
    mac.inbox.owner_answers(sent.thread_id, keep, "Q Keep")
    kept = picks.taken(mac.inbox, mac.home, SECOND.date())
    assert [one.pick for one in kept.picks] == ["keep"], kept

    read = scan_by_tag(release_src, mac.home, SCAN_CHILD)
    # The review went, so the claim stays and waits for the owner's reply; the tag reads it.
    waiting = claims.read(mac.folder)
    assert waiting is not None
    assert waiting.waits == SECOND
    assert read["claim"] == [waiting.session, waiting.at.isoformat()]
    assert (read["runs"], read["untold"]) == (1, 0)
    assert read["message_id"] == sent.message_id
    assert read["checkouts"] == [["blog", []], ["shop", []]]
    assert read["gone"] == []
    assert read["filed"] == expected_filed(shop, blog)
    backlog = shop / "docs/backlog"
    assert list(backlog.glob("*.md")) == [backlog / ITEM]
    assert (backlog / ITEM).is_file()
    assert list((blog / "docs/backlog").glob("*.md")) == []
    assert list((blog / ".lem/state/backlog").glob("*.md")) == []
    assert read["records"] == [
        "blog: scan of 2026-12-08",
        "shop: scan of 2026-12-08",
    ]
