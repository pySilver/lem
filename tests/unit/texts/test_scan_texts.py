"""The scan's stage (`stages/scan.md`), its row in `SKILL.md`, the reviewer's and the retro's texts
and the owner's rulings, against the plan of 2026-12-08 (`docs/plans/2026-12-08-global-scan-
across-projects.md`, task 3, criteria 1 to 7 as texts) and the commands as task 2 built them.

The stage names its commands in the order it runs them, with `lem scan begin` first and no read
of a project's settings; each key it says `begin`, `end` and `tell` give is a key of their result;
the example it gives `lem scan end` reads as that command's form (`addons/scan/given.py`). The
retro proposes no second time a cause the scan filed (decision 15), the reviewer keeps one cause
from becoming two items and a scan's proposals in items of their own (questions 6, 7 and 11), and
the rulings say in his words that the scan is Lem's one read across repositories and that it
files only what comes back (criterion 7). The skill's texts of the scan name no project.

A real scan is what tests how an agent follows the text.
"""

from pathlib import Path

import msgspec

from lem.addons.scan.ending import Ended, FiledIn
from lem.addons.scan.given import EndGiven, FindingGiven
from lem.addons.scan.sending import HeldRun, SentRun
from lem.addons.scan.telling import Telling
from lem.records.scan_claim import Claim
from lem.records.scan_reads import Cause, Checkout, Held, Transcript

ROOT = Path(__file__).resolve().parents[3]
SCAN = "skills/lem/stages/scan.md"
SKILL = "skills/lem/SKILL.md"
LEARN = "skills/lem/stages/learn.md"
REVIEWER = "skills/lem/prompts/proposals.md"
RULINGS = "docs/rulings/rulings.md"
# Names of real projects and of this Mac's folders, which no text of the skill holds but as the
# dated source of a measurement; the scan's texts name none.
PROJECTS = (
    "mybaze",
    "convertiser",
    "agent-routines",
    "better-lem",
    "/Users/",
    "~/Projects",
)
# The commands of the stage, in the order it runs them.
COMMANDS = (
    "`lem scan begin`",
    "lem scan end --file -",
    "`skills/lem/prompts/proposals.md`",
    "`lem scan tell`",
    "`lem session close-job`",
)
# The keys of a result that the stage leaves to the command: the claim's own session and moment.
UNSAID = frozenset(("session", "at"))


def raw(name: str) -> str:
    return (ROOT / name).read_text(encoding="utf-8")


def text(name: str) -> str:
    """A text of the repository, as one line with its bold marks gone, so that a sentence wrapped
    over two lines is found."""
    return " ".join(raw(name).replace("**", "").split())


def part(name: str, start: str, end: str) -> str:
    """The text of `name` from `start` up to `end`."""
    whole = text(name)
    begin = whole.index(start)
    return whole[begin : whole.index(end, begin)]


def keys(*structs: type[msgspec.Struct]) -> set[str]:
    """The keys the structs encode, by their names in JSON."""
    return {
        field.encode_name for one in structs for field in msgspec.structs.fields(one)
    }


def example() -> EndGiven:
    """The run the stage gives `lem scan end` on stdin, between its heredoc's lines."""
    lines = raw(SCAN).splitlines()
    start = next(
        index for index, line in enumerate(lines) if "lem scan end --file -" in line
    )
    end = next(
        index
        for index, line in enumerate(lines)
        if index > start and line.strip() == "JSON"
    )
    body = "\n".join(lines[start + 1 : end])
    return msgspec.json.decode(body, type=EndGiven)


def row(name: str, head: str) -> str:
    found = [line for line in raw(name).splitlines() if line.startswith(f"| {head} |")]
    assert len(found) == 1, (head, found)
    return found[0]


def bullet(head: str) -> str:
    """The bullet of the rulings whose bold sentence starts with `head`, as one line."""
    found = [
        " ".join(one.split())
        for one in raw(RULINGS).split("\n- ")
        if one.startswith(f"**{head}")
    ]
    assert len(found) == 1, (head, found)
    return found[0]


def test_the_scan_begins_with_lem_scan_begin_and_reads_no_projects_settings() -> None:
    stage = text(SCAN)
    assert "lem settings show" not in stage
    assert stage.index("`lem ") == stage.index("`lem scan begin`")
    assert "`lem scan begin` is the first command, with nothing before it." in stage
    assert "reads no project's settings and no lessons file" in stage
    before = part(SKILL, "## Before any subcommand", "## Subcommands")
    assert (
        "`scan` takes no project's settings: it runs in any folder, a folder outside git too,"
        " since a scheduled job may start it there, and its first command is"
        " `lem scan begin` (`stages/scan.md`)." in before
    )
    assert before.index("`scan` takes no project's settings") < before.index(
        "lem settings show"
    )


def test_the_stage_names_its_commands_in_the_order_it_runs_them() -> None:
    stage = text(SCAN)
    places = [stage.index(command) for command in COMMANDS]
    assert places == sorted(places)
    assert "`run-in-background` with `lem session close-job`" in stage


def test_the_scan_reads_each_transcript_begin_printed_narrowly_from_since_to_until() -> (
    None
):
    reads = part(SCAN, "2. What it reads", "3. What it looks for")
    assert (
        "each transcript that `begin` printed, and nothing else of the sessions"
        in reads
    )
    assert "Narrow searches only" in reads
    assert "never a whole read" in reads
    assert (
        "a hit counts only when its record's `timestamp` is at or after its repository's"
        " `since` (any, when it is null) and before `until`" in reads
    )
    assert "it keeps its `since`, and the next scan reads it again" in reads


def test_each_key_the_stage_says_begin_prints_is_a_key_of_its_claim() -> None:
    says = part(SCAN, "1. Since when.", "2. What it reads")
    printed = keys(Claim, Checkout, Transcript, Held, Cause) - UNSAID
    assert sorted(key for key in printed if f"`{key}`" not in says) == []


def test_the_stage_looks_for_what_came_back_and_names_a_filed_cause() -> None:
    looks = part(SCAN, "3. What it looks for", "4. End the run")
    for sought in (
        "a correction the owner gave again",
        "a step that failed the same way in two sessions",
        "a review finding that repeats",
        "a held finding that a session of this run shows again: name it in `same_as`",
    ):
        assert sought in looks
    assert "one proposal for one cause, never one for each repository" in looks
    assert "stays in the report, since its item waits" in looks
    assert "with `new_fact`, the fact the reviewer's reason did not know" in looks


def test_the_stages_example_of_lem_scan_end_reads_as_its_form() -> None:
    given = example()
    assert given.read
    assert len(given.findings) == 1
    finding = given.findings[0]
    assert finding.sessions
    assert finding.same_as == ("scan 2026-12-07 #3",)
    stage = text(SCAN)
    assert (
        sorted(key for key in keys(EndGiven, FindingGiven) if f"`{key}`" not in stage)
        == []
    )


def test_the_code_applies_the_limit_and_the_stage_names_what_end_and_tell_give() -> (
    None
):
    end = part(SCAN, "4. End the run", "5. The reviewer")
    assert "The code, not you, applies the limit" in end
    assert (
        "in two sessions or more or in two repositories or more (the owner's limit,"
        " 2026-12-07, its numbers a first guess)" in end
    )
    assert sorted(key for key in keys(Ended, FiledIn) if f"`{key}`" not in end) == []
    tell = part(SCAN, "6. The owner's Inbox", "7. The closing report")
    named = keys(Telling) - {"failed"}
    assert sorted(key for key in named if f"`{key}`" not in tell) == []
    assert {"file", "url"} <= keys(SentRun)
    assert "why" in keys(HeldRun)
    assert "Then it ends the claim." in tell


def test_a_reviewer_runs_for_each_repository_with_a_scans_proposal() -> None:
    review = part(SCAN, "5. The reviewer, for each repository", "6. The owner's Inbox")
    assert (
        "`undecided` of `begin`, of an earlier run, or in `filed` of `end`, of this one"
        in (review)
    )
    assert "checkout: the checkout's path, as begin printed it" in review
    brief = (
        "Read `skills/lem/prompts/proposals.md` in the folder that `lem version` prints as"
        " `root`, and follow it;"
    )
    assert brief in review
    assert brief in text(LEARN)


def test_the_skill_lists_the_scan_and_its_stage() -> None:
    scan = row(SKILL, "`scan`")
    assert scan.endswith("| `stages/scan.md` |")
    assert "Lem's one read across repositories" in scan
    head = raw(SKILL).split("---", 2)[1]
    assert "`retro`, `scan` and `init`" in head
    assert '\\"lem scan\\"' in head


def test_the_scans_texts_name_no_project() -> None:
    texts = (
        raw(SCAN),
        row(SKILL, "`scan`"),
        part(SKILL, "`scan` takes no project's settings", "lem settings show"),
    )
    assert [(name, one[:40]) for one in texts for name in PROJECTS if name in one] == []


def test_the_retro_proposes_no_second_time_a_cause_a_scan_filed() -> None:
    retro = part(LEARN, "## retro", "## The correction queue")
    since = retro.partition("1. Since when.")[2].partition("2. What it reads")[0]
    assert "(`undecided`, of the kind `night` or `scan`)" in since
    assert (
        "a cause the scan across repositories filed gets no second proposal here"
        in since
    )
    inbox = retro.partition("7. The owner's Inbox")[2].partition(
        "8. The closing report"
    )[0]
    assert (
        "A scan's records are not among them: `lem scan tell` sends them in the scan's own"
        " message (`stages/scan.md`)." in inbox
    )


def test_the_reviewer_keeps_one_cause_in_one_item_and_a_scans_proposals_apart() -> None:
    reviewer = text(REVIEWER)
    assert "`scan of 2026-12-08 #1`" in reviewer
    assert (
        "an item of the retro holds a scan's cause as well as one of the scan does"
        in (reviewer)
    )
    assert '"the same change as NAME, judged in this read"' in reviewer
    assert "A scan's proposals take areas of their own" in reviewer
    assert "(`verdict-mixed`)" in reviewer
    assert '"verdict-mixed"' in raw("src/lem/addons/proposals/apart.py")
    assert "`lem --repo CHECKOUT NOUN VERB ...`" in reviewer
    facts = part(REVIEWER, "2. Its facts hold.", "3. It clears the bar")
    assert "A scan's `source` names each session by its task's folder" in facts
    assert "with `lem --repo CHECKOUT` for its commands" in facts
    assert "a scan's proposals go in the scan's own message" in reviewer


def test_the_rulings_say_the_scan_is_the_one_read_across_repositories_and_files_what_comes_back() -> (
    None
):
    one = bullet("One Lem for one repository")
    assert (
        '"lem should work per project and I want it also run a global cross-project'
        ' (singleton) scan too"' in one
    )
    assert "`/lem scan` is Lem's one read across repositories" in one
    assert one.endswith("(2026-11-14, 2026-11-19, 2026-12-05, 2026-12-07)")
    scan = bullet(
        "The scan across repositories files a finding only when it comes back"
    )
    assert "as one proposal for its cause" in scan
    assert (
        "in two sessions or more, or in two repositories or more (the form is the session's)"
        in scan
    )
    retro = bullet("The retro reads this repository's task transcripts")
    assert "stays outside Lem" not in retro
    assert "the read across repositories is the scan's alone" in retro
