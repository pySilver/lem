"""The retro's stage (`stages/learn.md`, "retro"), the queue's question of `stages/init.md` and
the retro's page of the docs against the owner's words of 2026-12-07: the retro reads his words
from each channel through `lem corrections said` and the transcripts of this repository's task
sessions with narrow searches, and proposes each issue that came back ("It should"; "My initil
retro was about seeing a big picture ... extract repeatable issues"). The keys the stage reads
are those the session's record and a proposal give; the keys of the command are held with the
command, in `tests/unit/addons/flow/test_corrections_said.py`.

A real retro is what tests how an agent follows the text.
"""

from pathlib import Path

import msgspec

from lem.addons.proposals.given import Given
from lem.records.sessions import SessionLine

ROOT = Path(__file__).resolve().parents[3]
LEARN = "skills/lem/stages/learn.md"


def text(name: str) -> str:
    """A text of the repository, as one line with its bold marks gone, so that a sentence wrapped
    over two lines is found."""
    found = (ROOT / name).read_text(encoding="utf-8")
    return " ".join(found.replace("**", "").split())


def part(name: str, start: str, end: str) -> str:
    """The text of `name` from `start` up to `end`."""
    whole = text(name)
    begin = whole.index(start)
    return whole[begin : whole.index(end, begin)]


def retro() -> str:
    """The retro's section of the stage, up to the correction queue."""
    return part(LEARN, "## retro", "## The correction queue")


def test_the_retro_reads_each_channel_since_the_last_retro_less_an_hour() -> None:
    reads = (
        retro().partition(" 2. What it reads")[2].partition(" 3. What it looks for")[0]
    )
    assert (
        "Read his words from each channel, queue or not: `lem corrections said --since FROM`,"
        in reads
    )
    assert "FROM being `newest.retro.at` less one hour" in reads
    assert "with no `--since` for the first retro" in reads
    assert "the hour is a guess" in reads


def test_a_channel_the_retro_could_not_read_is_a_proposal_of_its_own() -> None:
    reads = (
        retro().partition(" 2. What it reads")[2].partition(" 3. What it looks for")[0]
    )
    missed = reads.partition(
        "Each channel its `problems` names goes into `read` (step 4)"
    )[2]
    assert missed.startswith(" with its problem,")
    assert "is a proposal of its own: area `retro`," in missed
    assert (
        'move "read the owner\'s CHANNEL words since FROM, which the retro could not read",'
        in missed
    )
    assert "`source` the problem line" in missed


def test_the_retro_searches_the_task_transcripts_narrowly_by_their_records_time() -> (
    None
):
    reads = (
        retro().partition(" 2. What it reads")[2].partition(" 3. What it looks for")[0]
    )
    transcripts = reads.partition("Read this repository's task transcripts,")[2]
    assert transcripts.startswith(
        " the `transcript` of each line of `.lem/state/tasks/SLUG/sessions.jsonl`,"
        " each modified since FROM:"
    )
    assert (
        "narrow searches only, for the words of a correction, a step's name or a task's slug,"
        " never a whole read" in transcripts
    )
    assert (
        "a hit counts only when its record's `timestamp` is since FROM" in transcripts
    )


def test_an_issue_that_came_back_is_one_proposal_that_names_each_task_and_channel() -> (
    None
):
    looks = retro().partition(" 3. What it looks for")[2]
    assert looks.startswith(
        ": what came back, and each finding is one proposal, whose `source` names each task"
        " and channel it came back in."
    )
    run = retro().partition(" 4. Add the run")[2]
    assert "the tasks, the transcripts and the channels" in run
    assert "the channels typed, notes, inbox and page" in run


def test_the_queue_says_where_the_other_channels_reach_the_retro() -> None:
    queue = text(LEARN).partition("## The correction queue")[2]
    assert "An answer the owner gives on a page never reaches the queue." not in queue
    assert "The hook sees only what the owner types as a message." not in queue
    assert queue.endswith(
        "His notes on a document, Inbox replies and page answers never reach the queue: the"
        ' retro reads them with `lem corrections said` (step 2 of "retro").'
    )


def test_the_queues_question_no_longer_says_a_correction_is_learned_nowhere_else() -> (
    None
):
    question = part(
        "skills/lem/stages/init.md",
        "The correction queue, one time for this machine.",
        "The hook comes with the plugin",
    )
    assert "nowhere else" not in question
    assert (
        "without it, nothing he types goes to that provider, and the retro still reads his"
        " words on this machine" in question
    )


def test_the_records_give_what_the_retro_reads() -> None:
    assert "transcript" in SessionLine.__struct_fields__
    proposal = Given(area="retro", move="m", body="b", source="s", where="w")
    assert msgspec.json.decode(msgspec.json.encode(proposal), type=Given) == proposal


def test_the_docs_and_the_rulings_name_the_channels_and_the_transcripts() -> None:
    page = text("docs/night.md").partition("## The retro")[2]
    assert "the transcripts of their sessions" in page
    assert (
        "It also reads your words from each channel: your messages, your notes in Plannotator,"
        " your replies in the Inbox and your answers on question pages." in page
    )
    assert (
        "When the retro cannot read a channel, that channel is a proposal too" in page
    )
    rulings = text("docs/rulings/rulings.md")
    assert (
        "The retro reads this repository's task transcripts since the last retro, and the"
        " owner's words from each channel" in rulings
    )


def test_the_retro_proposes_no_second_time_a_cause_a_scan_filed() -> None:
    since = retro().partition("1. Since when.")[2].partition("2. What it reads")[0]
    assert "(`undecided`, of the kind `night` or `scan`)" in since
    assert (
        "a cause the scan across repositories filed gets no second proposal here"
        in since
    )
    inbox = (
        retro()
        .partition("7. The owner's Inbox")[2]
        .partition("8. The closing report")[0]
    )
    assert (
        "A scan's records are not among them: `lem scan tell` sends them in the scan's own"
        " message (`stages/scan.md`)." in inbox
    )
