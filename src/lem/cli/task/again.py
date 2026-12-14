"""`lem task again`: the owner's start again of a task, in his name.

    lem task again SLUG --typed SENTENCE
    lem task again SLUG --reply ID
    lem task again SLUG --ask

The task ends as a drop ends it and a new one, `SLUG-2`, opens from the base with the same ask
and `learned.md`; the old branch's tip stays under the tag `lem/again/SLUG` on this Mac, the old
worktree and branch go, and an open pull request closes with a comment that names the new task
(`app/tasks/again.py`). It takes the proof of the owner's word (`cli/owner_word.py`): with a
breaker that waits, his sentence typed after its stop or his reply that picks Start again on
Lem's question of the breaker, which the command reads from the board's record of the Inbox;
with none, his answer after `--ask`, which puts the start again to him first
(`app/tasks/again_ask.py`). A start again cut off halfway finishes from its own record with no
proof.
"""

import click
import msgspec

from lem.addons.inbox import asked_for
from lem.app.tasks import again, again_ask
from lem.cli import owner_word, place
from lem.kernel.envelope import Envelope, Next
from lem.store import places


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem task again`."""

    slug: str
    typed: str | None = None
    reply: str | None = None
    ask: bool = False


def asked(call: Call) -> Envelope:
    """Put the start again to the owner in its one place."""
    if call.typed is not None or call.reply is not None:
        raise click.UsageError(
            "--ask puts the start again to the owner, and takes no proof of his word",
            click.get_current_context(silent=True),
        )
    put = again_ask.asked(place.folder(), call.slug)
    outcome = msgspec.Raw(msgspec.json.encode(put))
    return Envelope(ok=True, outcome=outcome, say=put.say)


def started(call: Call) -> again.Started:
    """Start the task again with the call's proof, and Lem's question of the breaker that waits
    from the board's record of the Inbox."""
    folder = place.folder()
    breaker = asked_for.breaker_put(places.workspace(folder).state, call.slug)
    return again.started(folder, call.slug, ((call.typed, call.reply), breaker))


def run(call: Call) -> Envelope:
    """Start the task again, and name the new task's session."""
    if call.ask:
        return asked(call)
    done = started(call)
    following = Next(
        act="run",
        command=f"lem session open {done.task} --why owner",
        why="its session takes its shape, with learned.md first",
    )
    return Envelope(
        ok=True,
        outcome=msgspec.Raw(msgspec.json.encode(done)),
        say=done.says,
        following=following,
    )


COMMAND = click.Command(
    "again",
    params=[
        click.Argument(["slug"]),
        owner_word.typed_option(),
        owner_word.reply_option(),
        click.Option(
            ["--ask"],
            is_flag=True,
            help="put the start again to the owner first, with what it does to the task",
        ),
    ],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help="Start a task again from the base, with what it learned, on the owner's word.",
)
