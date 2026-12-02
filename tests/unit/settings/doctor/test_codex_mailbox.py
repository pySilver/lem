"""The setup a Codex plan reviewer needs to receive mail and answer it."""

import shlex
from pathlib import Path

import pytest

from lem.cli.doctor import codex_mailbox, mailbox_hooks
from lem.cli.doctor.rows import gathered
from unit.settings.doctor.stage import Stage, named

ROW = "Codex reviewer mailbox"
REVIEWER = '[seats]\nreviewer = "codex/gpt-6.2-sol:high"\n'
START = """[[hooks.SessionStart]]
[[hooks.SessionStart.hooks]]
type = "command"
command = "mailbox-chat.py codex-hook"
"""
# What Codex writes beside the events once the owner trusts a hook in its `/hooks` dialog.
TRUSTED = """
[hooks.state]

[hooks.state."/home/.codex/config.toml:session_start:0:0"]
trusted_hash = "sha256:21f9"
"""


@pytest.mark.parametrize("missing", ["", "config.toml", "default.rules", "hooks.conf"])
def test_doctor_checks_the_codex_reviewers_mailbox(
    tmp_path: Path, missing: str
) -> None:
    stage = Stage(tmp_path)
    repo = stage.repository()
    stage.write("repo/.lem/settings.local.toml", REVIEWER)
    program = stage.tool("mailbox-chat.py")
    files = {
        "config.toml": ("home/.codex/config.toml", START),
        "default.rules": (
            "home/.codex/rules/default.rules",
            (
                f'host_executable(name="mailbox-chat.py", paths=["{program}"])\n'
                'prefix_rule(pattern=["mailbox-chat.py", "say", "--file"], decision="allow")\n'
            ),
        ),
        "hooks.conf": (
            "home/.config/agterm/hooks.conf",
            f"on message {shlex.quote(str(program))} agterm-hook --codex '{NPM_CODEX}'\n",
        ),
    }
    for name, (path, body) in files.items():
        if name != missing:
            stage.write(path, body)

    tree = stage.worktree(repo, "a-task")
    row = named(gathered(stage.look(tree)), ROW)
    assert row.found is (not missing)
    assert row.need == "required"
    if missing:
        assert row.detail and missing in row.detail
        assert row.guide and "two-agent-mailbox-chat#setup" in row.guide


def test_doctor_omits_the_codex_mailbox_check_for_a_claude_reviewer(
    tmp_path: Path,
) -> None:
    stage = Stage(tmp_path)
    repo = stage.repository()
    assert ROW not in {row.name for row in gathered(stage.look(repo))}


SCRIPT = "/Users/someone/.local/bin/mailbox-chat.py"
NPM_CODEX = (
    "/opt/homebrew/lib/node_modules/@openai/codex/node_modules/@openai/codex-darwin-arm64"
    "/vendor/aarch64-apple-darwin/bin/codex"
)


@pytest.mark.parametrize(
    ("line", "found"),
    [
        # The recipe's line of agterm 4d49ef55, Setup step 6, and the owner's own of 2026-12-02.
        (f"on message '{SCRIPT}' agterm-hook --codex '{NPM_CODEX}'", True),
        (f"on message {SCRIPT} agterm-hook --codex /usr/local/bin/codex", True),
        (f"on message '{SCRIPT}' agterm-hook --codex='{NPM_CODEX}'", True),
        (f"on message '{SCRIPT}' agterm-hook", True),
        (f"on message {SCRIPT} agterm-hook  # hands mail to Codex", True),
        (f"on message '{SCRIPT}' codex-hook --codex '{NPM_CODEX}'", False),
        (
            f"on message '/Users/someone/bin/other.py' agterm-hook --codex '{NPM_CODEX}'",
            False,
        ),
        (f"on message 'mailbox-chat.py' agterm-hook --codex '{NPM_CODEX}'", False),
        (f"on message '{SCRIPT}' agterm-hook --codex", False),
        (f"on message '{SCRIPT}' agterm-hook --codex=", False),
        (f"on message '{SCRIPT}' agterm-hook --codex --pane x", False),
        (f"on message '{SCRIPT}' agterm-hook --pane x", False),
        (f"on message '{SCRIPT}' agterm-hook --cod '{NPM_CODEX}'", False),
        (f"on message '{SCRIPT}' agterm-hook --codex '{NPM_CODEX}' extra", False),
        (f"on message '{SCRIPT}' agterm-hook extra", False),
        (f"on message '{SCRIPT} agterm-hook", False),
    ],
)
def test_agterms_message_hook_is_the_recipes_line(
    tmp_path: Path, line: str, *, found: bool
) -> None:
    hooks = tmp_path / "hooks.conf"
    hooks.write_text(f"on stop '/elsewhere/notify'\n{line}\n")
    assert mailbox_hooks.message_hook(hooks, Path(SCRIPT)) is found


@pytest.mark.parametrize(
    ("command", "found"),
    [
        ("mailbox-chat.py codex-hook", True),
        (f"'{SCRIPT}' codex-hook", True),
        (f"mailbox-chat.py codex-hook --codex '{NPM_CODEX}'", False),
        ("mailbox-chat.py agterm-hook", False),
    ],
)
def test_codexs_start_hook_takes_no_option(
    tmp_path: Path, command: str, *, found: bool
) -> None:
    config = tmp_path / "config.toml"
    config.write_text(START.replace("mailbox-chat.py codex-hook", command))
    assert mailbox_hooks.start_hook(config, Path(SCRIPT)) is found


def test_the_fix_gives_the_recipes_message_hook() -> None:
    assert (
        "on message '/full/path/to/mailbox-chat.py' agterm-hook --codex '/full/path/to/codex'"
        in codex_mailbox.FIX
    )
    assert "temporary" not in codex_mailbox.FIX


def test_a_hook_the_owner_trusted_in_codex_is_still_found(tmp_path: Path) -> None:
    """Codex keeps the hooks he trusted in `hooks.state`, a table beside the events: the
    doctor's own advice makes it, and the hook is there all the same."""
    config = tmp_path / "config.toml"
    config.write_text(START + TRUSTED)
    program = tmp_path / "mailbox-chat.py"
    assert mailbox_hooks.start_hook(config, program) is True
    config.write_text(TRUSTED)
    assert mailbox_hooks.start_hook(config, program) is False
