"""The body of the update's overlay (`templates/update_body.html`), which the Update button of the
sidebar's notice opens: the notes of each newer release, the commands of the update in their
order, the installs it leaves, and the confirm, or the commands to run by hand in its place
under each list of installs that did not read; or those lists alone when no install that read
is behind."""

from lem.board.inputs.parts import Input
from lem.board.inputs.text import Markdown, Plain


class Note(Input, frozen=True, kw_only=True):
    """The notes of one newer release: its title (`Lem 0.4.33`), its tag and the body of its
    GitHub release."""

    title: Plain
    tag: Plain
    body: Markdown


class Command(Input, frozen=True, kw_only=True):
    """A command of the update: the install it brings to the release in the owner's words, and
    the command as the owner types it, in its folder when it has one."""

    name: Plain
    typed: Plain


class Kept(Input, frozen=True, kw_only=True):
    """An install the update leaves as it is: which, why, and the command that updates it by
    hand, when there is one."""

    name: Plain
    why: Plain
    command: Plain | None = None


class ByHand(Input, frozen=True, kw_only=True):
    """A step to take by hand: what it is, and its command, when it has one."""

    said: Plain
    command: Plain | None = None


class Unread(Input, frozen=True, kw_only=True):
    """A list of installs that did not read: which and why, and what the owner does next."""

    why: Plain
    fix: Plain


class Offered(Input, frozen=True, kw_only=True):
    """The overlay's body: its head, the release it updates to and the digest of its plan (both
    only with a confirm), the notes of each newer release, newest first, the installs of the
    plugin behind when only they are, a line that says why the board runs no step, the lists
    that did not read, the words over the commands, the commands, the installs left, the steps
    by hand, and the words of the confirm (None: no confirm)."""

    head: Plain
    target: Plain | None = None
    plan: Plain | None = None
    notes: tuple[Note, ...] = ()
    behind: tuple[Plain, ...] = ()
    said: Plain | None = None
    unread: tuple[Unread, ...] = ()
    steps_said: Plain | None = None
    steps: tuple[Command, ...] = ()
    left: tuple[Kept, ...] = ()
    hand: tuple[ByHand, ...] = ()
    confirm: Plain | None = None
