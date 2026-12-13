"""`lem session place SLUG`: whether `/lem new` asks the owner where the shape runs, and the one
line it asks, before `lem task open` (`docs/plans/2026-12-11-shape-here-or-new-session.md`,
task 3).

No line comes for a caller that runs in no session of agterm, for a task's own session
(`LEM_TASK`), or for the session that carries a task that has not ended (`log.carrier`): the
owner's session during its here shape, until the close that lets it go. The last two are the
rule by which `lem session open --why here` refuses such a session, read from
`opening_here.own_task` and `opening_here.carried`.

Else the line is "Shape SLUG here or in a new session? (here/new)", with `here` first as Lem's
guess.

When the line is asked, it is also written as a line of an open that waits, in the file of the
caller's pane (`open_line.placed`), in place of every line that pane had, so that the board shows
it until the open; `recorded` says whether it was written, and is false for a caller in no agterm
session or in a pane with no stable token (`AGTERM_PANE_ID`), which writes none.

When `seats.session` names a model and the newest assistant turn of the caller's transcript
runs another, the line names both and tells him to switch with `/model` first; the effort is not
compared. A bracketed suffix of either side (`opus[1m]`) goes before the comparison. A seat that
names an alias, one word such as `opus`, compares as a word of the transcript's id
(`claude-opus-5-5`); a seat that names a full id compares it whole. A seat that names no model,
and a transcript that does not read, give no model part; the result says why it did not read.
"""

import re
from typing import TYPE_CHECKING

from lem.adapters import claude_model, claude_talk
from lem.app.sessions import open_line, seating
from lem.app.sessions.opening_here import carried, own_task
from lem.kernel.errors import Refusal
from lem.records.base import Frozen
from lem.store import places

if TYPE_CHECKING:
    from collections.abc import Mapping

    from lem.app.sessions.here import Here

# The model of his session, and why his transcript gives none.
type Talked = tuple[str | None, str | None]
# A bracketed suffix of a model's name, such as the `[1m]` of `opus[1m]`.
SUFFIX = re.compile(r"\[[^\]]*\]$")
ASKED = "Shape {slug} here or in a new session?{models} (here/new)"
MODELS = (
    " Your session runs {talk}, the seat is {seat}:"
    " switch with /model first, or type new."
)


class Placed(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """Whether `/lem new` asks where the shape runs, and the line; whether the line names his
    session's model and the seat's, which differ; why his transcript did not read, or None; and
    whether the line is on record as a line of an open that waits."""

    asks: bool
    line: str | None
    switch: bool
    unread: str | None
    recorded: bool = False


def place(here: Here, slug: str, environ: Mapping[str, str]) -> Placed:
    """Whether the owner is asked where the shape of the task `slug` runs, and the line."""
    places.task_folder(here.where.state, slug)
    if not here.caller or own_task(environ) or carried(here, here.caller):
        return Placed(asks=False, line=None, switch=False, unread=None)
    seat = seating.seat_of("session", here.where.checkout, here.home).model
    talk, unread = talk_model(environ)
    switch = differs(talk, seat)
    line = ASKED.format(slug=slug, models=models_of(talk, seat, switch=switch))
    return Placed(
        asks=True,
        line=line,
        switch=switch,
        unread=unread,
        recorded=open_line.placed(here, slug, line, environ),
    )


def models_of(talk: str | None, seat: str | None, *, switch: bool) -> str:
    """The part of the line that names his session's model and the seat's, when they differ."""
    return MODELS.format(talk=talk, seat=seat) if switch else ""


def talk_model(environ: Mapping[str, str]) -> Talked:
    """The model of the newest assistant turn of the caller's transcript, and why it gives
    none when it does not read."""
    try:
        transcript = claude_talk.own_transcript(environ)
    except Refusal as refusal:
        return None, refusal.why
    try:
        model = claude_model.newest_model(transcript)
    except OSError as error:
        return None, f"{transcript} does not read: {error.strerror}"
    if model is None:
        return None, f"{transcript} names the model of no assistant turn"
    return model, None


def differs(talk: str | None, seat: str | None) -> bool:
    """Whether the model `talk` of his session is not the model `seat` the seat names; false
    when either is not known."""
    if not talk or not seat:
        return False
    named = bare(seat)
    running = bare(talk)
    if "-" not in named:
        return named not in running.split("-")
    return named != running


def bare(model: str) -> str:
    """A model's name with its bracketed suffix left out, in lower case."""
    return SUFFIX.sub("", model.strip()).lower()
