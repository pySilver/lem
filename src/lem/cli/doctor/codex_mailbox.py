"""The Codex side of the mailbox recipe, for a Codex lead, planner or reviewer, which get
agterm's pane mail: Lem's lines to a lead, and the plan talk's messages.

Each declaration the recipe asks of Codex and agterm is a row of its own with the line that adds
it: Codex's SessionStart hook that registers the pane's thread, trusted in Codex's `/hooks` view
(a step only Codex's interface takes), the send rule in Codex's rules, and agterm's `on message`
hook. Codex says which hooks it runs and their trust (`Look.codex_hooks`), wherever the owner
declared them. Lem writes none of these files.

A path that a rule or a hook names counts by the file it reaches: a link on the PATH to that
file is the same program, and agterm's row gives no line that adds a second
`on message` hook for that file, which would deliver each mail twice.
"""

import shlex
from pathlib import Path
from typing import TYPE_CHECKING

import msgspec

from lem.cli.doctor import mailbox_hooks, mailbox_rules, tool_words
from lem.cli.doctor.codex_plugin import RUNS
from lem.cli.doctor.row import Need, Row

if TYPE_CHECKING:
    from lem.cli.doctor.look import Look

NAME = "Codex mailbox"
USED_FOR = (
    "a Codex lead hears Lem's lines with no typing into its box, and a Codex planner or "
    "reviewer gets the plan talk's messages and sends its replies"
)
WITHOUT = (
    "Lem's mail does not reach the Codex pane: the owner runs the line of this row"
)
# When agterm's PATH cannot run the owner's Codex (an npm or nvm install), the message hook
# names the native binary with `--codex PATH`, as the recipe says.
NATIVE = (
    " Where agterm's PATH cannot run the owner's Codex, as for an npm or nvm install, the "
    "owner adds `--codex PATH` to that hook, with the native binary that "
    '`ps -o comm= -p "$(pgrep -nx codex)"` prints.'
)


def codex_home(look: Look) -> Path:
    """The Codex configuration home of the session."""
    named = look.environ.get("CODEX_HOME")
    return Path(named) if named else look.home / ".codex"


def appended(path: Path, *lines: str) -> str:
    """The line that appends `lines` to the file `path`, its folder made first."""
    folder = shlex.quote(str(path.parent))
    target = shlex.quote(str(path))
    said = " ".join(map(shlex.quote, lines))
    return f"mkdir -p {folder} && printf '%s\\n' {said} >> {target}"


def unneeded(look: Look) -> tuple[Row, ...]:
    """No row while no Codex seat gets pane mail: `active.py` puts `mailbox_rows` in this
    part's place for one that does."""
    return ()


def mailbox_rows(look: Look, need: Need) -> tuple[Row, ...]:
    """The program, then each declaration the recipe needs of Codex and agterm."""
    program = look.which(mailbox_rules.PROGRAM)
    row = Row(
        name=NAME,
        need=need,
        found=False,
        detail=None,
        used_for=USED_FOR,
        without_it=WITHOUT,
        guide=tool_words.MAILBOX.guide,
        recipe=tool_words.MAILBOX.recipe,
    )
    if program is None:
        return (
            msgspec.structs.replace(
                row,
                detail=f"{mailbox_rules.PROGRAM} is not on PATH",
                without_it="the owner installs agterm's two-agent mailbox chat recipe",
            ),
        )
    program = program.absolute()
    return (
        start_row(look, row, program),
        rule_row(look, row, program),
        message_row(look, row, program),
    )


def start_row(look: Look, row: Row, program: Path) -> Row:
    """Codex runs the recipe's SessionStart hook, trusted and on."""
    row = msgspec.structs.replace(row, name=f"{NAME}: SessionStart hook")
    hooks = [
        hook
        for hook in look.codex_hooks
        if hook.event_name == "sessionStart"
        and mailbox_hooks.matches(
            hook.command, "codex-hook", {program.name, mailbox_rules.real(str(program))}
        )
    ]
    if not hooks:
        config = codex_home(look) / "config.toml"
        declared = (
            "[[hooks.SessionStart]]",
            "[[hooks.SessionStart.hooks]]",
            'type = "command"',
            f'command = "{mailbox_rules.PROGRAM} codex-hook"',
        )
        return msgspec.structs.replace(
            row,
            detail=f"Codex runs no `{mailbox_rules.PROGRAM} codex-hook` at SessionStart",
            line=appended(config, *declared),
            without_it=f"{WITHOUT}, then trusts the hook in Codex's /hooks view",
        )
    if any(hook.enabled and hook.trust_status in RUNS for hook in hooks):
        return msgspec.structs.replace(row, found=True, detail=hooks[0].source_path)
    return msgspec.structs.replace(
        row,
        detail=f"{hooks[0].source_path}, {hooks[0].trust_status}",
        without_it=(
            "Codex skips the hook: the owner opens /hooks in Codex, and trusts and turns on "
            f"the `{mailbox_rules.PROGRAM} codex-hook` SessionStart hook there"
        ),
    )


def rule_row(look: Look, row: Row, program: Path) -> Row:
    """Codex's rules pin the recipe's program and let it send a reply."""
    rules = codex_home(look) / "rules"
    row = msgspec.structs.replace(row, name=f"{NAME}: send rule")
    if mailbox_rules.configured(rules, program):
        return msgspec.structs.replace(row, found=True, detail=str(rules))
    pinned = f'host_executable(name="{mailbox_rules.PROGRAM}", paths=["{program}"])'
    send = ", ".join(f'"{word}"' for word in mailbox_rules.SEND)
    allowed = f'prefix_rule(pattern=[{send}], decision="allow")'
    return msgspec.structs.replace(
        row,
        detail=f"no send rule for {program} in {rules}",
        line=appended(rules / "default.rules", pinned, allowed),
    )


def message_row(look: Look, row: Row, program: Path) -> Row:
    """agterm hands pane mail to the recipe."""
    hooks = look.home / ".config" / "agterm" / "hooks.conf"
    row = msgspec.structs.replace(row, name=f"{NAME}: agterm's message hook")
    if mailbox_hooks.message_hook(hooks, program):
        return msgspec.structs.replace(row, found=True, detail=str(hooks))
    if mailbox_hooks.runs_file(hooks, program):
        return msgspec.structs.replace(
            row,
            detail=f"the `on message` hook for {program} in {hooks} is not the recipe's line",
            without_it=(
                "Lem's mail does not reach the Codex pane: the owner makes that hook "
                f"`{program} agterm-hook` in {hooks}, and adds no second one, which would "
                f"deliver each mail twice.{NATIVE}"
            ),
        )
    said = f"on message {shlex.quote(str(program))} agterm-hook"
    return msgspec.structs.replace(
        row,
        detail=f"no `on message` hook for {program} in {hooks}",
        without_it=f"{WITHOUT}.{NATIVE}",
        line=f"{appended(hooks, said)} && agtermctl hooks reload",
    )
