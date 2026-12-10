"""The Codex program, its trusted Lem plugin, and its connection to Plannotator."""

from typing import TYPE_CHECKING

import msgspec

from lem.adapters import codex_inventory, codex_plugins
from lem.cli.doctor import plannotator_words, tool_words
from lem.cli.doctor.row import REQUIRED, Need, Row
from lem.cli.doctor.tools import tool_row
from lem.hooks import versions
from lem.kernel import paths
from lem.kernel.errors import Refusal

if TYPE_CHECKING:
    from lem.cli.doctor.look import Look


def program(look: Look) -> Row:
    """Codex as a configured seat."""
    row = tool_row(look, tool_words.CODEX)
    return msgspec.structs.replace(
        row,
        need=REQUIRED,
        used_for="the Codex seats of this project",
        without_it="the owner installs Codex or chooses an available agent for each seat",
    )


def plugin(look: Look) -> Row:
    """Whether the session can launch the trusted plugin."""
    try:
        detail, fix = release_status(look)
    except Refusal as refused:
        detail, fix = refused.why, refused.fix
    return Row(
        name="Lem for Codex",
        need=REQUIRED,
        found=fix is None,
        detail=detail,
        used_for="record the native thread of each task",
        without_it=fix,
    )


def inbox(look: Look, *, running: bool) -> Row:
    """Only contact an Inbox that already runs. Ask for its tools, with no message."""
    detail = "the Plannotator Inbox does not run"
    linked = False
    if running:
        try:
            linked = codex_inventory.inbox(look.folder, look.environ)
        except Refusal as refused:
            detail = refused.why
        else:
            detail = (
                "send_message and read_thread available"
                if linked
                else "missing Inbox tools"
            )
    return Row(
        name="Plannotator Inbox for Codex",
        need=REQUIRED,
        found=linked,
        detail=detail,
        used_for="ask a question and read the owner's reply through this Codex connection",
        without_it="the owner connects Plannotator Inbox to Codex and starts a fresh session",
        guide="https://plannotator.ai/inbox/",
    )


def skill(look: Look, name: str, need: Need) -> Row:
    """Only Codex's own enabled inventory can prove that the configured lead can load a skill."""
    folder = look.codex_skills.get(name)
    if name == plannotator_words.SKILL_NAME:
        return msgspec.structs.replace(
            plannotator_words.EXPLAINER,
            found=folder is not None,
            detail=folder,
            without_it="the owner installs or enables the explainer skill in Codex",
            line=None,
        )
    return Row(
        name=f"{name} skill",
        need=need,
        found=folder is not None,
        detail=folder,
        used_for=f"load the {name} instructions in the Codex session",
        without_it=f"the owner installs or enables the {name} skill in Codex",
    )


def release_status(look: Look) -> tuple[str, str | None]:
    """An enabled plugin of another release still prevents the task from starting."""
    folder = codex_plugins.installed(look.folder, look.environ)
    release = codex_plugins.version(folder)
    detail = f"{folder}, Lem {release}"
    expected = versions.version_of(str(paths.root()))
    fix = (
        None
        if release == expected
        else f"the owner installs lem@lem {expected} for this app"
    )
    return detail, fix
