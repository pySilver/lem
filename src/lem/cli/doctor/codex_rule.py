"""The developer's Codex rule that lets Codex run `lem`.

A Codex lead, planner or worker runs `lem` outside its sandbox only through this rule: a
worker's `lem fence` inside the sandbox is refused as `worker-sandbox`, whose fix names a plain
`lem` call first, which the rule matches, and then this rule (`lem.adapters.seat_profile`). The
check reads the rule files of Codex's home without running
them, and Lem writes none of them: the row gives the line that adds the rule.
"""

import shlex
from typing import TYPE_CHECKING

from lem.cli.doctor import mailbox_rules
from lem.cli.doctor.codex_mailbox import codex_home
from lem.cli.doctor.row import Need, Row

if TYPE_CHECKING:
    from pathlib import Path

    from lem.cli.doctor.look import Look

NAME = "lem rule for Codex"
RULE = 'prefix_rule(pattern=["lem"], decision="allow")'
PATTERN = ("lem",)


def allows_lem(words: dict[str, object]) -> bool:
    """This declaration is the rule that allows every `lem` command."""
    if words.get("decision") != "allow":
        return False
    return words.get("pattern") == list(PATTERN)


def has_rule(rules: Path) -> bool:
    """One of Codex's rule files allows `lem`."""
    return any(
        name == "prefix_rule" and allows_lem(words)
        for path in rules.glob("*.rules")
        for name, words in mailbox_rules.declarations(path)
    )


def added(rules: Path) -> str:
    """The line that adds the rule to Codex's default rule file."""
    folder = shlex.quote(str(rules))
    target = shlex.quote(str(rules / "default.rules"))
    return f"mkdir -p {folder} && printf '%s\\n' {shlex.quote(RULE)} >> {target}"


def rule_row(look: Look, need: Need) -> Row:
    """Whether Codex lets its seats run `lem`."""
    rules = codex_home(look) / "rules"
    found = has_rule(rules)
    return Row(
        name=NAME,
        need=need,
        found=found,
        detail=f"{RULE} in {rules}" if found else f"no {RULE} in {rules}",
        used_for=(
            "a Codex lead, planner or worker runs lem: its task's moves, its tests through "
            "lem fence, its questions"
        ),
        without_it=(
            None
            if found
            else (
                "a Codex seat cannot run lem, and a Codex worker's lem fence is refused; "
                "the owner adds the rule with the line of this row"
            )
        ),
        line=None if found else added(rules),
    )
