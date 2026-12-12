"""The version guard's hand-over (`lem.__main__`): which commands answer in a session whose
plugin is of another release than the app, and what the refusal tells a task's session.

Only the hand-over's commands answer, read by their place in the command: `session next` with its
flag `--update`, the close of the caller's own pane (`session close --session` with the pane's id,
so an old pane never closes the fresh one), the check of the handoff and the read of the record;
and `probe remove` of the session's own task, only while this pane still carries it
(`carries`), since only the old session knows what its probe holds: a pane that handed the task
over, a task whose cleanup ran, and a task whose files do not read get the refusal as for any
other command, so a replaced pane never removes the probe of the pane that took the task over.
`probe remove` reads no task record, so it answers where this release cannot read it. None
changes a landing. A task's session (`LEM_TASK`) that still carries its task is told the
hand-over step by step, with its phase and its exact close, in words that need no stage file: the
stage files it loaded are the old plugin's; when this release cannot read the task's record, it is
told that the refusal of `lem task show` is no stop there, and that the fresh session repairs the
record. One that handed its task over already is told so, and to stop. A task that ended and
whose cleanup ran already (the board's server cleans a landed task by itself, and wakes a live
session of it after) gets no hand-over: the session is told to close its own pane and stop. The
task's files are read only here, on the refusal's path (`app/sessions/guarded.py`): for the fix,
and for `probe remove` alone, whether it answers.
"""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

# The variables that name the pane of agterm a command runs in (`adapters/terminal_agterm.py`).
CALLERS = ("AGTERM_SESSION_ID", "AGT_SESSION_ID")
# The commands of the hand-over that take no condition beside their place.
READS = (["session", "handoff"], ["task", "show"])
# The command that answers only in the pane that still carries its task (`carries`).
PROBE_REMOVE = ("probe", "remove")
# The option of `probe remove` that takes a value, so that value is no slug.
PROBE = "--probe"
LAND = "land"
CLOSE = "lem session close {slug} --session {pane} --why handoff --when-unselected"
NEXT_LAND = (
    "Under `## Next step`, write `lem land next {slug}`, then the step it names, and what of "
    "the landing waits to be done."
)
NEXT_STEP = "Under `## Next step`, write the one step the fresh session takes first."
STEPS = (
    "this session loaded Lem's plugin of another release, so {slug} goes on in a fresh "
    "session of its phase ({phase}), which loads the plugin of this app. A builder or another "
    "subagent does none of this: it ends its work and says in its reply that `lem` refused "
    "for the version. The session's own agent takes these steps, in this order, and runs no "
    "other `lem` command; when one of them refuses with a fix that names another `lem` "
    "command, that command is the owner's: say it in one line, and stop. 1. Wait until each "
    "builder, subagent and test run that this session started has ended, or stop it, and "
    "start none. 2. Commit the finished work in the task's worktree; what is not finished "
    "goes into the handoff. 3. Write `handoff.md` in the task directory "
    "(`task directory:` in `session.md`), whole: the first line `task: {slug} · from "
    "{phase} · written: YYYY-MM-DDTHH:MMZ`, the time UTC now; then the headings `## Settled`, "
    "`## Open`, `## Next step`, `## Failed` and `## Changed files`, each with at least one line "
    "under it (`none` where there is nothing). Under `## Open`, one line for each span that "
    "`lem task show {slug}` gives with no `end`: its name and job, that its builder ended, and "
    "the commit it left; the fresh session ends it. {next} Under `## Changed files`, one line "
    "for each file not committed yet: a hyphen, its path in backticks, a colon and its "
    "status; then the committed work on one line by its commits, `- the committed work: SHA, "
    "SHA`; `none` when this session changed no file. 4. Run `lem probe remove {slug}` when "
    "this session made a probe; when it refuses, stop what holds the probe the way it was "
    "started, and run it again; when the probe still stays, say in one line what holds it, "
    "and stop. Then run `lem session next {slug} --update`; when it refuses, do what its fix "
    "says, then run it again: a refusal with the code `probe` is yours to fix, not the "
    "owner's, by `lem probe remove {slug}`. 5. Run `{close}` in "
    "the background, say the `say` of step 4 in one line, and stop."
)
UNREAD = (
    " This Lem cannot read the record of {slug}: `lem task show {slug}` refuses with "
    "`record-unread`, which is no stop here, so under `## Open` write the spans this session "
    "knows of from its own work; the fresh session repairs the record."
)
CLOSE_ENDED = "lem session close {slug} --session {pane} --why ended --when-unselected"
DONE = (
    "{slug} has ended, and its cleanup ran already: nothing of the task is left for this "
    "session or for a fresh one. Do nothing more for the task here: no step, no file and no "
    "`lem` command, but the close of this session, `{close}`, run in the background; then stop."
)
GONE = (
    "this session handed {slug} over already, and the task goes on in its session {carrier}. "
    "Do nothing more for the task here: no step, no file and no `lem` command, but the close "
    "of this session, `{close}`, run in the background; then stop."
)


def pane_of(environ: Mapping[str, str]) -> str | None:
    """The pane of agterm the command runs in; None outside agterm."""
    named = (environ.get(name, "").strip() for name in CALLERS)
    return next((one for one in named if one), None)


def session_named(options: list[str]) -> str | None:
    """The value of `--session` among the words `options`."""
    for at, word in enumerate(options):
        if word.startswith("--session="):
            return word.partition("=")[2]
        if word == "--session" and at + 1 < len(options):
            return options[at + 1]
    return None


def options_of(words: list[str]) -> list[str]:
    """The options of the command of `words`: the words after its verb and before a `--`."""
    options = words[2:]
    if "--" in options:
        return options[: options.index("--")]
    return options


def answers(words: list[str], pane: str | None) -> bool:
    """Whether the command of `words`, past `--repo`, is one of the hand-over; its options
    are the words after its verb and before a `--`."""
    head, options = words[:2], options_of(words)
    if head == ["session", "next"]:
        return "--update" in options
    if head == ["session", "close"]:
        return own_close(options, pane)
    return head in READS


def slug_named(options: list[str]) -> str | None:
    """The slug that `probe remove` names among the words `options`: the first that is no
    option and no value of `--probe`."""
    skip = False
    for word in options:
        if skip:
            skip = False
        elif word == PROBE:
            skip = True
        elif not word.startswith("-"):
            return word
    return None


def carries(
    words: list[str],
    start: Path,
    slug: str | None,
    environ: Mapping[str, str],
) -> bool:
    """Whether `words`, past `--repo`, are `probe remove` of the session's own task `slug`
    while this pane still carries it; outside a task's session, or for a task whose files do
    not read, they are not: fail closed."""
    from lem.app.sessions import guarded

    if slug is None or tuple(words[:2]) != PROBE_REMOVE:
        return False
    if slug_named(options_of(words)) != slug:
        return False
    found = guarded.seen(start, slug, pane_of(environ))
    return found is not None and not found.done and found.carried_by is None


def own_close(options: list[str], pane: str | None) -> bool:
    """Whether the close of `options` names the caller's own pane, `pane`, by `--session`."""
    named = session_named(options)
    if not pane or not named:
        return False
    return named.upper() == pane.upper()


def done(slug: str, pane: str | None) -> str:
    """The fix for a session of a task that ended and whose cleanup ran: the close of its own
    pane, and the stop."""
    close = CLOSE_ENDED.format(slug=slug, pane=pane) if pane else "its close"
    return DONE.format(slug=slug, close=close)


def fix(start: Path, slug: str, environ: Mapping[str, str]) -> str:
    """The refusal's fix in a session of the task `slug`: the hand-over with the task's phase
    and this pane's close, or, after the hand-over, the stop."""
    from lem.app.sessions import guarded

    pane = pane_of(environ)
    found = guarded.seen(start, slug, pane)
    if found is not None and found.done:
        return done(slug, pane)
    close = (
        CLOSE.format(slug=slug, pane=pane) if pane else "the `close` that step 4 gives"
    )
    if found is not None and found.carried_by is not None:
        return GONE.format(slug=slug, carrier=found.carried_by, close=close)
    if found is None:
        return steps_of(slug, "PHASE", close, unread=False)
    return steps_of(slug, found.phase or "PHASE", close, unread=found.unread)


def steps_of(slug: str, phase: str, close: str, *, unread: bool) -> str:
    """The steps of the hand-over in the phase `phase`, and the word on a record that this
    release cannot read when `unread`."""
    then = NEXT_LAND if phase == LAND else NEXT_STEP
    steps = STEPS.format(
        slug=slug, phase=phase, next=then.format(slug=slug), close=close
    )
    return steps + UNREAD.format(slug=slug) if unread else steps
