"""The Inbox message of each approval reads first, draws its charts and asks the options (task 8 of
`docs/plans/2026-12-07-explainer-at-each-approval.md`, criteria 11 to 14), from the owner's read
of safety stop 20 of flaky-checks-fixed-not-rerun in his Inbox on 2026-12-07: "in plannotator
inbox I see raw flowchart ... thats weird. Also message to Inbox starts with answer choices which
is a bit weird from UX perspective."

`breaker-20.md` beside this file is the real document of that stop, word for word. The board's
server prepares its message from the task's folder as it does for any breaker: the case in the
document's words opens it, under the line of the explainer page when the stop names one; then the
question, which asks the document's options and Drop, recommends its option with its reason; then
the options, the recommendation, and the other parts folded, each chart of a fold drawn at the
top level above its own fold. A plan's message opens with the first paragraph of the lead's summary, and a merge whose
merge agent would merge recommends Merge.
"""

from pathlib import Path
from typing import TYPE_CHECKING

from msgspec.structs import replace

from fakes import records
from fakes.forge import LocalForge
from fakes.git import ModelGit
from fakes.ports import fake_ports
from lem.addons.inbox import body, source
from lem.addons.inbox.prepare import prepare
from lem.app.sessions.here import Here
from lem.kernel import clock
from lem.model.landing import merge_said
from lem.model.owner.looks import Look, MergeBasis, Row, Session
from lem.records.decisions import Breaker
from lem.records.holds import BreakerHold, OwnerHold
from lem.store.places import Workspace
from unit.landing.export_notes import ON_MOVED, called, export_notes
from unit.landing.verdict_reads import BRIEFED, MERGE

if TYPE_CHECKING:
    from lem.addons.inbox.messages import Payload
    from lem.model.owner.looks import Kind

SLUG = "flaky-checks-fixed-not-rerun"
NOW = clock.now()
# The workspace's address on the board's tailnet, as the fakes give it.
SPACE = "https://mac.tail.test.invalid/mac/lem/"
DOCUMENT = Path(__file__).with_name("breaker-20.md").read_text(encoding="utf-8")
WHAT = "On a busy Mac, no fixed limit can tell a normal hook from a hook that is 40 ms slower"
PAGE = (
    "<!DOCTYPE html>\n<html><head><title>Stop 20</title></head><body></body></html>\n"
)
CHART = (
    "```mermaid\n"
    "flowchart TD\n"
    '  A["A hook line and a bare Python start, on a busy machine"] --> '
    'B{"Does the load slow both the same?"}\n'
    '  B -->|"yes"| C["The difference shows the hook\'s own cost, one limit works"]\n'
    '  B -->|"no, the hook slows more"| D["The difference grows with the load, no limit '
    'works"]\n'
    "```"
)
OPTION_A = "A: Delete the timing test, with its reason"
CHOICES = (
    f"- [ ] {OPTION_A}\n"
    "- [ ] B: Keep it as a measure that never fails\n"
    "- [ ] C: Try median times, one limit per hook\n"
    "- [ ] Drop — the task ends, and nothing is merged"
)
WHY = (
    "The measures show that no fixed limit tells a 40 ms slower hook from a busy machine, and "
    "a test that cannot tell them apart is the flaky test your ask removes; the import test "
    "still catches the usual slow-down on any machine."
)
QUESTION = (
    f":::question\nA, B, C or Drop?\n\n{CHOICES}\n\n"
    f"Recommended: {OPTION_A}\n\nWhy: {WHY}\n:::"
)


def here_of(tmp_path: Path) -> Here:
    """The places of a workspace in `tmp_path`, with the task's folder made."""
    state = tmp_path / ".lem" / "state"
    git = ModelGit(checkout=tmp_path)
    called_here = Here(
        where=Workspace(checkout=tmp_path, lem=state.parent, state=state),
        ports=fake_ports(git, LocalForge(remote=git)),
    )
    called_here.folder(SLUG).mkdir(parents=True)
    return called_here


def facts_of(kind: Kind, **task: object) -> source.RowFacts:
    """The row of `kind` of the task, whose session lives."""
    record = records.record(SLUG, **task)
    row = Row(kind=kind, key=f"{kind}:{SLUG}", task=SLUG, since=NOW)
    look = Look(record=record, session=Session(live=True, since=NOW))
    return source.RowFacts(row=row, look=look, claude="lead", now=NOW)


def stop_20(
    here: Here, document: str = DOCUMENT, explainer: str | None = None
) -> source.RowFacts:
    """Safety stop 20 of the task, which holds it, with its document `document` in the task's
    folder and the page `explainer` on its record. A stop with no page is built without the
    key, so that a case of criteria 12 to 14 reaches its own assertion on a base that lacks it."""
    tripped = Breaker(
        id=20,
        at=NOW,
        cause="criteria",
        what=WHAT,
        document="breaker-20.md",
        handoff="handoff.md",
    )
    if explainer is not None:
        tripped = replace(tripped, explainer=explainer)
    (here.folder(SLUG) / "breaker-20.md").write_text(document, encoding="utf-8")
    hold = BreakerHold(number=20, since=NOW)
    return facts_of("breaker", status="building", decisions=(tripped,), hold=hold)


def sent(here: Here, found: source.RowFacts) -> Payload:
    """The message the board's server prepares for the row of `found`."""
    wait = source.wait_of(found)
    assert wait is not None
    entry = prepare(here, SPACE, (found,), wait)
    assert entry.payload is not None
    return entry.payload


def part_of(heading: str) -> str:
    """The lines of the part `heading` of the document, its heading left out."""
    start = DOCUMENT.index(f"## {heading}\n")
    rest = DOCUMENT[start:].split("\n", 1)[1]
    end = rest.find("\n## ")
    return (rest if end < 0 else rest[:end]).strip("\n")


def fold(title: str, inner: str) -> str:
    """A closed fold titled `title` around `inner`."""
    return f"<details>\n<summary>{title}</summary>\n\n{inner}\n\n</details>"


def lead_of() -> str:
    """The document's text before its first heading, its title left out."""
    lead = DOCUMENT.split("\n## ", 1)[0]
    return lead.split("\n", 1)[1].strip("\n")


def stop_20_body() -> str:
    """The whole message of safety stop 20 with no explainer page, as the server sends it."""
    case = part_of("The case that broke").replace(f"\n\n{CHART}", "")
    return "\n\n".join(
        (
            f"**{WHAT}**",
            lead_of(),
            QUESTION,
            f"## The options\n\n{part_of('The options')}",
            f"## The recommendation\n\n{part_of('The recommendation')}",
            fold("Today and after", part_of("Today and after")),
            CHART,
            fold("The case that broke", case),
            fold("The root cause", part_of("The root cause")),
            fold("The assumptions", part_of("The assumptions")),
            f"[Open the task on the board]({SPACE.rstrip('/')}/tasks/{SLUG})",
        )
    )


def test_criterion_11_the_chart_of_stop_20_is_drawn_under_the_recommendation(
    tmp_path: Path,
) -> None:
    here = here_of(tmp_path)
    said = sent(here, stop_20(here)).body
    assert said == stop_20_body()
    recommendation = said.index("## The recommendation")
    chart = said.index("```mermaid")
    assert recommendation < chart < said.index("<summary>The case that broke</summary>")
    assert said.index("<summary>Today and after</summary>") < chart
    case = said[said.index("<summary>The case that broke</summary>") :]
    case = case[: case.index("</details>")]
    assert "```mermaid" not in case
    assert "The measures show the second branch" in case


def test_criterion_11_no_line_of_stop_20_is_lost(tmp_path: Path) -> None:
    here = here_of(tmp_path)
    lines = sent(here, stop_20(here)).body.splitlines()
    for line in DOCUMENT.splitlines():
        if line.startswith("# "):
            assert f"**{WHAT}**" in lines
        elif line.startswith("## "):
            assert line in lines or f"<summary>{line[3:]}</summary>" in lines, line
        else:
            assert line in lines, line


def test_criterion_11_a_chart_in_a_fold_of_the_plans_summary_is_drawn_before_the_folds() -> (
    None
):
    summary = (
        "The plan sorts the notes in 2 tasks.\n\n"
        "<details>\n<summary>How it works</summary>\n\n"
        '  ```mermaid\n  flowchart TD\n    A["The notes"] --> B{"One date?"}\n  ```\n\n'
        "The rest of the fold.\n\n</details>\n"
    )
    from lem.addons.inbox import payload

    facts = facts_of(
        "plan", status="planned", hold=OwnerHold(on="plan", line="the plan", since=NOW)
    )
    wait = source.wait_of(facts)
    assert wait is not None
    written = payload.Material(plan="/work/plan.md", summary=summary)
    drafted = payload.message(wait, facts, "/work", None, written)
    assert drafted.payload is not None
    said = drafted.payload.body
    chart = '```mermaid\nflowchart TD\n  A["The notes"] --> B{"One date?"}\n```'
    assert f"{chart}\n\n<details>\n<summary>How it works</summary>\n\nThe rest" in said
    assert said.index(":::\n\n") < said.index(chart)


def test_criterion_11_an_ask_is_stored_with_its_chart_out_of_its_fold(
    tmp_path: Path,
) -> None:
    from lem.app.asks import stored
    from lem.records.asks import Ask

    text = (
        "# The export\n\n:::question\nKeep the column?\n\n- [ ] Yes\n- [ ] No\n:::\n\n"
        "<details>\n<summary>Why</summary>\n\n"
        '```mermaid\nflowchart TD\n  A["Row"] --> B["Column"]\n```\n\n'
        "The column is new.\n\n</details>\n"
    )
    source_file = tmp_path / "ask.md"
    source_file.write_text(text, encoding="utf-8")
    ask = Ask(
        id="ask-1",
        kind="page",
        path="ask/ask-1/question.md",
        digest="",
        title="The export",
        thread=SLUG,
        idempotency_key="ask-1-key",
        asked=NOW,
        questions=(),
    )
    stored.stored(text, source_file, tmp_path, ask)
    kept = (tmp_path / ask.path).read_text(encoding="utf-8")
    assert kept == (
        "# The export\n\n:::question\nKeep the column?\n\n- [ ] Yes\n- [ ] No\n:::\n\n"
        '```mermaid\nflowchart TD\n  A["Row"] --> B["Column"]\n```\n\n'
        "<details>\n<summary>Why</summary>\n\n"
        "The column is new.\n\n</details>\n"
    )


def test_criterion_12_stop_20_opens_with_what_stopped_and_why_then_the_question(
    tmp_path: Path,
) -> None:
    here = here_of(tmp_path)
    said = sent(here, stop_20(here)).body
    title, callout, outcome, question = said.split("\n\n")[:4]
    assert title == f"**{WHAT}**"
    assert callout.startswith(
        "> [!IMPORTANT]\n> **The build of flaky-checks-fixed-not-rerun stopped here"
    )
    assert outcome.startswith("**You asked that a red check of Lem is a defect again")
    assert question == ":::question\nA, B, C or Drop?"
    options = said.index("## The options")
    assert said.index(":::\n\n## The options") < options < said.index("<details>")


def test_the_line_of_the_page_of_stop_20_stands_above_what_stopped(
    tmp_path: Path,
) -> None:
    here = here_of(tmp_path)
    (here.folder(SLUG) / "explainer").mkdir()
    page = here.folder(SLUG) / "explainer" / "breaker-1.html"
    page.write_text(PAGE, encoding="utf-8")
    said = sent(here, stop_20(here, explainer="breaker-1.html")).body
    explainer, title = said.split("\n\n")[:2]
    assert explainer.startswith("Explainer: [breaker-1.html](")
    assert title == f"**{WHAT}**"
    assert said.split("\n\n", 1)[1] == stop_20_body()


def test_criterion_12_a_plan_opens_with_the_first_paragraph_of_its_summary() -> None:
    from lem.addons.inbox import payload

    facts = facts_of(
        "plan", status="planned", hold=OwnerHold(on="plan", line="the plan", since=NOW)
    )
    wait = source.wait_of(facts)
    assert wait is not None
    summary = (
        "The export sorts the notes by date in 2 tasks.\n\nIt gets the full review.\n"
    )
    written = payload.Material(plan="/work/plan.md", summary=summary)
    drafted = payload.message(wait, facts, "/work", None, written)
    assert drafted.payload is not None
    first, question = drafted.payload.body.split("\n\n")[:2]
    assert first == "The export sorts the notes by date in 2 tasks."
    assert question == f":::question\nBuild the plan of {SLUG}, or drop it?"
    assert "\n:::\n\nIt gets the full review.\n\n" in drafted.payload.body


def test_criterion_13_stop_20_asks_its_options_or_drop_and_no_park(
    tmp_path: Path,
) -> None:
    here = here_of(tmp_path)
    said = sent(here, stop_20(here)).body
    block = said[said.index(":::question") : said.index("\n:::\n") + 4]
    assert block.startswith(f":::question\nA, B, C or Drop?\n\n{CHOICES}\n\n")
    labels = [
        line[6:].split(" — ")[0] for line in block.splitlines() if line[:6] == "- [ ] "
    ]
    assert labels == [
        OPTION_A,
        "B: Keep it as a measure that never fails",
        "C: Try median times, one limit per hook",
        "Drop",
    ]
    assert "Park" not in block


def test_criterion_13_a_document_with_no_options_asks_help_or_drop(
    tmp_path: Path,
) -> None:
    here = here_of(tmp_path)
    plain = f"# {WHAT}\n\n**It stopped.**\n\n## The root cause\n\nThe load.\n"
    said = sent(here, stop_20(here, document=plain)).body
    assert said.startswith(
        f"**{WHAT}**\n\n**It stopped.**\n\n:::question\nHelp or Drop?\n\n"
        "- [ ] Help — you talk it through with the task's session, and the task goes on from "
        "what you decide\n"
        "- [ ] Drop — the task ends, and nothing is merged\n:::"
    )
    assert "Recommended:" not in said


def test_criterion_13_a_stop_with_no_document_opens_with_its_line_and_asks_help_or_drop(
    tmp_path: Path,
) -> None:
    here = here_of(tmp_path)
    found = stop_20(here)
    (here.folder(SLUG) / "breaker-20.md").write_bytes(b"\xff")
    said = sent(here, found).body
    assert said.startswith(
        f"{WHAT} Give the next step with Help.\n\n:::question\nHelp or Drop?\n\n- [ ] Help"
    )


def test_criterion_14_stop_20_recommends_option_a_with_its_reason_in_one_line(
    tmp_path: Path,
) -> None:
    here = here_of(tmp_path)
    said = sent(here, stop_20(here)).body
    lines = said.splitlines()
    assert f"Recommended: {OPTION_A}" in lines
    assert f"- [ ] {OPTION_A}" in lines
    assert f"Why: {WHY}" in lines


def test_criterion_14_a_recommendation_that_names_no_option_is_left_out(
    tmp_path: Path,
) -> None:
    here = here_of(tmp_path)
    other = DOCUMENT.replace(f"> **{OPTION_A}.**", "> **D: Something else.**")
    said = sent(here, stop_20(here, document=other)).body
    assert "Recommended:" not in said
    assert "Why:" not in said


def test_criterion_14_a_merge_the_merge_agent_would_merge_recommends_merge() -> None:
    merged = merge_said.answered(BRIEFED, MERGE, moved=True)
    owners = replace(ON_MOVED, land="owner")
    asked = body.question(merge_facts(export_notes(merged, reasons=()), owners))
    assert asked.endswith("- [ ] Not now\n\nRecommended: Merge\n:::")
    call = body.question(merge_facts(export_notes(called()), ON_MOVED))
    assert "Recommended:" not in call


def merge_facts(record: object, basis: MergeBasis) -> source.RowFacts:
    """The owner's merge of the task of `record`, as the board server's look reads it."""
    from lem.records.record import Record

    assert isinstance(record, Record)
    slug = record.task.slug
    row = Row(kind="merge", key=f"merge:{slug}", task=slug, since=NOW)
    return source.RowFacts(
        row=row, look=Look(record=record, basis=basis), claude="lead", now=NOW
    )
