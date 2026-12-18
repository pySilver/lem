"""The rows of the agents this project's seats name, each by the path that starts its seat
(`seat_needs.py`).

A project that sets no seat gets the rows of `main`: Claude Code leads every task, and the parts
come as `tool_parts.py` and `machine_parts.py` list them. A seat on Codex adds the Codex program;
a Codex lead, planner or worker, or a Codex brainstorm that a file of the settings names, each of
which runs `lem`, the developer's rule that lets Codex run it; a Codex lead or planner, which run
in an agterm pane, Lem's plugin for Codex with each of its hooks, its Inbox tools and its skills;
and a Codex lead, planner or reviewer, which get pane mail, the Codex side of the mailbox recipe.
A Codex merge agent or expert alone adds the program only, and a Codex worker or brainstorm the
program and the rule: `codex exec` starts a worker with plugins and hooks off, and the
brainstorm's brief reads its skill from Lem's own folder. A Claude Code row comes only
while a seat names Claude, and the rows of a Claude Code session go when the task's session runs
on Codex. There the mailbox program keeps its row, required in every project, and a Claude Code
planner or reviewer, which gets pane mail, adds the row of the mailbox waiter in the Claude Code
user settings (`mailbox.hook_row`). Each row is required unless a stand-in covers every seat that
needs it, but for the rule that lets Codex run `lem`: a missing rule is none of the errors at
which a stand-in takes the seat, so the Codex seat starts and its `lem` is refused, and the rule
is required whatever the fallback. The rule is required too when the fallback is on Codex and a
file of the settings names the brainstorm's seat: a Codex companion that stands in for it runs
`lem` as the seat's own does. A settings file whose seats do not read is a row of its own,
and every other row still comes.
"""

from functools import partial
from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.cli.doctor import (
    claude_seats,
    codex,
    codex_mailbox,
    codex_plugin,
    codex_rule,
    mailbox,
    tool_words,
)
from lem.cli.doctor import seat_needs as seated
from lem.cli.doctor.plannotator_rows import plannotator_rows
from lem.cli.doctor.row import RECOMMENDED, REQUIRED, Row
from lem.kernel.errors import Refusal

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator, Mapping

    from lem.cli.doctor.look import Look
    from lem.cli.doctor.row import Need, Part


# What makes the parts of one agent from its part of `main`.
type AgentParts = Callable[[Part, seated.Needs], Iterator[Part]]
# The rows that only a task's session on Claude Code needs.
CLAUDE_SESSION = frozenset(
    (
        "permission mode",
        "lem plugin scope",
        "correction hook",
        "hook modules",
        "reads of Lem's files",
        "installed Lem",
        "Lem's versions",
        "hooks/run finds lem-hook",
    )
)
CODEX = seated.CODEX
CLAUDE = seated.CLAUDE
SKILL = " skill"


def parts(look: Look, common: tuple[Part, ...]) -> Iterator[Part]:
    """The parts of the agents the seats name, in the order of `common`."""
    try:
        needs = seated.needs(look)
    except Refusal as refused:
        yield ("configured seats", REQUIRED, partial(failed_seats, error=refused))
        needs = seated.LEMS
    for part in common:
        yield from role_parts(part, needs)


def role_parts(part: Part, needs: seated.Needs) -> Iterator[Part]:
    """One part as the seats need it."""
    agent_parts = AGENT_PARTS.get(part[0])
    if agent_parts is None:
        session_parts = SESSION_PARTS[needs.session == CLAUDE]
        yield from session_parts(part, needs)
    else:
        yield from agent_parts(part, needs)


def claude_session_parts(part: Part, needs: seated.Needs) -> Iterator[Part]:
    """One part of a task's session on Claude Code: the part of `main`."""
    yield part


def codex_session_parts(part: Part, needs: seated.Needs) -> Iterator[Part]:
    """One part of a task's session on Codex: the mailbox's program, with the Claude Code hook
    as a row of its own for a Claude Code seat that gets pane mail, Plannotator's Inbox in
    Codex, each skill in Codex, and no part of a Claude Code session."""
    name, need, _ = part
    if name == tool_words.MAILBOX.name:
        yield from codex_mailbox_parts(need, needs)
    elif name == "plannotator":
        yield (name, need, partial(plannotator_rows, session=needs.session))
    elif name.endswith(SKILL):
        skill = name.removesuffix(SKILL)
        yield (name, need, partial(codex.skill, name=skill, need=need))
    elif name not in CLAUDE_SESSION:
        yield part


def codex_mailbox_parts(need: Need, needs: seated.Needs) -> Iterator[Part]:
    """The mailbox program beside a task's session on Codex, required in every project; and
    the Claude Code mailbox hook while a planner or a reviewer on Claude Code gets pane mail,
    required unless the fallback on another agent stands in for each of them on this Mac."""
    yield (tool_words.MAILBOX.name, need, mailbox.program_row)
    hook = needs.need(CLAUDE, seated.GETS_MAIL)
    if hook is not None:
        jobs = needs.on(CLAUDE, seated.GETS_MAIL)
        yield (
            mailbox.HOOK_NAME,
            hook,
            partial(mailbox.hook_row, need=hook, jobs=jobs, fallback=needs.fallback),
        )


def claude_parts(part: Part, needs: seated.Needs) -> Iterator[Part]:
    """Claude Code with Lem's agents for a session on it, the program alone for another job on
    it, and a recommendation for an expert or the fallback on it."""
    need = needs.need(CLAUDE)
    defaults = needs.by_default(CLAUDE)
    if needs.session == CLAUDE:
        yield part
    elif need is not None:
        yield (
            CLAUDE,
            need,
            partial(claude_seats.program_row, need=need, defaults=defaults),
        )
    elif CLAUDE in needs.optional:
        yield (CLAUDE, RECOMMENDED, partial(claude_seats.optional_row, agent=CLAUDE))


def codex_parts(part: Part, needs: seated.Needs) -> Iterator[Part]:
    """Codex as each of its seats needs it, and the row of `main` while no job sits on it;
    the rule that lets Codex run `lem` too while a Codex fallback stands in for a brainstorm
    that counts (`seated.Needs.runs_lem`)."""
    need = needs.need(CODEX)
    rule = (codex_rule.NAME, REQUIRED, partial(codex_rule.rule_row, need=REQUIRED))
    if need is None:
        yield part
        if needs.runs_lem(CODEX):
            yield rule
        return
    yield (CODEX, need, partial(codex.program, need=need))
    if needs.runs_lem(CODEX):
        yield rule
    in_a_pane = needs.need(CODEX, seated.IN_A_PANE)
    if in_a_pane is not None:
        yield (
            codex_plugin.NAME,
            in_a_pane,
            partial(codex_plugin.plugin_row, need=in_a_pane),
        )
        yield (
            f"{codex_plugin.NAME} hooks",
            in_a_pane,
            partial(codex_plugin.hook_rows, need=in_a_pane),
        )


def mailbox_parts(part: Part, needs: seated.Needs) -> Iterator[Part]:
    """The Codex side of the mailbox recipe, for a Codex seat that gets pane mail; the part of
    `main`, with no row, while none does."""
    need = needs.need(CODEX, seated.GETS_MAIL)
    if need is None:
        yield part
    else:
        yield (
            codex_mailbox.NAME,
            need,
            partial(codex_mailbox.mailbox_rows, need=need),
        )


# The parts of the agents themselves, each as the seats need it.
AGENT_PARTS: Mapping[str, AgentParts] = MappingProxyType(
    {CLAUDE: claude_parts, CODEX: codex_parts, codex_mailbox.NAME: mailbox_parts}
)

# The parts of the task's session, on Claude Code (True) or on Codex (False).
SESSION_PARTS: Mapping[bool, AgentParts] = MappingProxyType(
    {True: claude_session_parts, False: codex_session_parts}
)


def failed_seats(look: Look, error: Refusal) -> Row:
    """The settings' refusal, beside the rows that do not need the seats."""
    return Row(
        name="configured seats",
        need=REQUIRED,
        found=False,
        detail=error.why,
        used_for="select the agents the owner's project requires",
        without_it=error.fix,
    )
