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
