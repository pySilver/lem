"""The `corrections` hook: on the machine's yes, in a repository that uses Lem, the owner's message
is claimed for one judgment, written as one correction (`records.corrections.Correction`) into the
queue's folder of the state, and handed to `lem corrections worker PATH`, started detached. A hook
registered twice judges each message once. With no yes, in a folder of Lem 0.3, or from an app
that cannot start its worker, it writes no file at all: also no stamp of his last message
(`heard`), which went with the pick by time.

The worker here is the stand-in `lem` of `claude_code.stand_in`: it writes down its call and the
correction it was given.
"""

import json
import os
import subprocess
import time
from pathlib import Path

import msgspec

from hooks.claude_code import (
    ROOT,
    calls_of,
    claude_environ,
    files_of,
    hooked,
    launched,
    old_workspace,
    recorded,
    stand_in,
    workspace,
)
from lem.hooks import claims, versions
from lem.kernel import folders
from lem.records.corrections import Correction

PROMPT = "never push without asking"
# The agent's newest text holds a line separator of Unicode, which is no line end of the
# transcript.
NEWEST = "I pushed the branch.\u2028Next: the review."
# How old a pending try of a reload of the plugin is before the next message says its line
# (`WAIT_MS` of `lem.hooks.reloads`, written out: the branch before it has no such module).
RELOAD_WAIT_MS = 60_000


def yes_home(folder: Path) -> str:
    """A home folder of this Lem whose machine says yes to the queue; its XDG_CONFIG_HOME."""
    home = folder / "lem"
    home.mkdir(parents=True)
    (home / folders.MARKER).write_bytes(folders.FORM)
    (home / "machine.toml").write_text("[corrections]\ncollect = true\n")
    return str(folder)


def transcript(folder: Path) -> Path:
    """A Claude Code transcript whose agent spoke twice, the newest text last."""
    lines = [
        {
            "type": "assistant",
            "message": {"content": [{"type": "text", "text": "First."}]},
        },
        {"type": "user", "message": {"content": "go on"}},
        {
            "type": "assistant",
            "message": {
                "content": [
                    {"type": "text", "text": NEWEST},
                    {"type": "tool_use", "name": "Bash"},
                ]
            },
        },
        {
            "type": "assistant",
            "message": {"content": [{"type": "tool_use", "name": "Bash"}]},
        },
    ]
    path = folder / "c1.jsonl"
    path.write_text("".join(f"{json.dumps(line)}\n" for line in lines))
    return path


def typed(
    cwd: Path,
    session: str = "c1",
    prompt: str = PROMPT,
    talk: str = "",
    prompt_id: str | None = None,
) -> bytes:
    """A UserPromptSubmit event of the owner's message `prompt`, with the prompt's id when
    `prompt_id` names one."""
    event = {
        "hook_event_name": "UserPromptSubmit",
        "prompt": prompt,
        "cwd": str(cwd),
        "session_id": session,
        "transcript_path": talk,
    }
    if prompt_id is not None:
        event["prompt_id"] = prompt_id
    return json.dumps(event).encode()


def worker_calls(lines: list[str]) -> list[str]:
    """The calls of the worker among the lines the stand-in wrote."""
    return [line for line in lines if line[:1].isalpha()]


def test_a_hook_registered_twice_judges_each_message_once(tmp_path: Path) -> None:
    hook, calls = stand_in(tmp_path / "app")
    workspace(tmp_path / "repo")
    home = yes_home(tmp_path / "config")
    copies = [
        launched(
            "corrections",
            typed(tmp_path / "repo"),
            LEM_HOOK_BIN=str(hook),
            XDG_CONFIG_HOME=home,
        )
        for _ in range(2)
    ]
    assert [copy.wait(timeout=30) for copy in copies] == [0, 0]
    # the same words in another session are another message
    hooked(
        "corrections",
        typed(tmp_path / "repo", session="c2"),
        LEM_HOOK_BIN=str(hook),
        XDG_CONFIG_HOME=home,
    )
    assert len(worker_calls(calls_of(calls, 2))) == 2
    time.sleep(0.5)
    assert len(worker_calls(recorded(calls))) == 2
    waiting = tmp_path / "repo" / ".lem" / "state" / "corrections-waiting"
    sessions = sorted(
        json.loads(path.read_bytes())["session"] for path in waiting.iterdir()
    )
    assert sessions == ["c1", "c2"]


def test_a_claim_older_than_its_time_gives_way(tmp_path: Path) -> None:
    hook, calls = stand_in(tmp_path / "app")
    workspace(tmp_path / "repo")
    held = tmp_path / "repo" / ".lem" / "state" / claims.CLAIMS
    held.mkdir()
    old = held / claims.name_of("c1", PROMPT)
    old.touch()
    then = time.time() - claims.CLAIM_SECONDS - 1
    os.utime(old, (then, then))
    hooked(
        "corrections",
        typed(tmp_path / "repo"),
        LEM_HOOK_BIN=str(hook),
        XDG_CONFIG_HOME=yes_home(tmp_path / "config"),
    )
    assert len(worker_calls(calls_of(calls, 1))) == 1
    assert old.stat().st_mtime > then


def test_claims_distinguish_the_session_and_prompt_and_skip_an_unknown_session(
    tmp_path: Path,
) -> None:
    hook, calls = stand_in(tmp_path / "app")
    repo = tmp_path / "repo"
    workspace(repo)
    home = yes_home(tmp_path / "config")
    other = "do not start a task without asking"
    messages = [("c1", PROMPT), ("c1", other), ("c2", PROMPT), ("", PROMPT)]
    for session, prompt in messages:
        ran = hooked(
            "corrections",
            typed(repo, session=session, prompt=prompt),
            LEM_HOOK_BIN=str(hook),
            XDG_CONFIG_HOME=home,
        )
        assert (ran.returncode, ran.stdout, ran.stderr) == (0, b"", b"")

    state = repo / ".lem" / "state"
    assert len(worker_calls(calls_of(calls, len(messages)))) == len(messages)
    bodies = (
        msgspec.json.decode(path.read_bytes(), type=Correction)
        for path in (state / "corrections-waiting").glob("*.json")
    )
    assert sorted((one.session, one.owner) for one in bodies) == sorted(messages)
    assert {path.name for path in (state / claims.CLAIMS).iterdir()} == {
        claims.name_of(session, prompt) for session, prompt in messages if session
    }


def test_nothing_is_handed_on_without_the_machines_yes_or_where_lem_0_3_keeps_its_files(
    tmp_path: Path,
) -> None:
    hook, calls = stand_in(tmp_path / "app")
    repo = tmp_path / "repo"
    workspace(repo)
    old = old_workspace(tmp_path / "old")
    plain = tmp_path / "plain"
    (plain / ".git").mkdir(parents=True)
    yes = yes_home(tmp_path / "yes")
    no = tmp_path / "no" / "lem"
    no.mkdir(parents=True)
    (no / folders.MARKER).write_bytes(folders.FORM)
    (no / "machine.toml").write_text("[corrections]\ncollect = false\n")
    old_home = tmp_path / "old-home" / "lem"
    old_home.mkdir(parents=True)
    (old_home / "machine.toml").write_text("[corrections]\ncollect = true\n")
    before = files_of(tmp_path)
    cases = (
        (typed(repo), str(tmp_path / "none")),
        (typed(repo), str(no.parent)),
        (typed(repo), str(old_home.parent)),
        (typed(repo), "relative"),
        (typed(old), yes),
        (typed(plain), yes),
        (typed(repo, prompt="/lem status"), yes),
        (typed(repo, prompt="<command-name>/cost</command-name>"), yes),
        (typed(repo, prompt="  "), yes),
    )
    for event, home in cases:
        ran = hooked("corrections", event, LEM_HOOK_BIN=str(hook), XDG_CONFIG_HOME=home)
        assert (ran.returncode, ran.stdout, ran.stderr) == (0, b"", b""), (event, home)
    assert files_of(tmp_path) == before
    # the one message that is handed on comes last: a hand-off above would be in the calls too
    hooked("corrections", typed(repo), LEM_HOOK_BIN=str(hook), XDG_CONFIG_HOME=yes)
    assert len(worker_calls(calls_of(calls, 1))) == 1
    time.sleep(0.5)
    assert len(worker_calls(recorded(calls))) == 1


def test_the_repositorys_team_and_local_yes_do_not_start_the_hook_worker(
    tmp_path: Path,
) -> None:
    hook, calls = stand_in(tmp_path / "app")
    repo = tmp_path / "repo"
    workspace(repo)
    for name in ("settings.toml", "settings.local.toml"):
        (repo / ".lem" / name).write_text("[corrections]\ncollect = true\n")
    config = tmp_path / "config"
    home = config / "lem"
    home.mkdir(parents=True)
    (home / folders.MARKER).write_bytes(folders.FORM)
    (home / "machine.toml").write_text("")

    ran = hooked(
        "corrections", typed(repo), LEM_HOOK_BIN=str(hook), XDG_CONFIG_HOME=str(config)
    )

    assert (ran.returncode, ran.stdout, ran.stderr) == (0, b"", b"")
    assert not (repo / ".lem" / "state" / "corrections-waiting").exists()
    assert not calls.exists()


def test_a_worker_that_cannot_start_leaves_no_words_and_no_claim(
    tmp_path: Path,
) -> None:
    hook, calls = stand_in(tmp_path / "app")
    # a `lem` that may be run but does not start: no line of a shell, no format of a program
    (tmp_path / "app" / "bin" / "lem").write_bytes(b"\x00\x01 not a program\n")
    workspace(tmp_path / "repo")
    state = tmp_path / "repo" / ".lem" / "state"
    ran = hooked(
        "corrections",
        typed(tmp_path / "repo"),
        LEM_HOOK_BIN=str(hook),
        XDG_CONFIG_HOME=yes_home(tmp_path / "config"),
    )
    assert (ran.returncode, ran.stdout, ran.stderr) == (0, b"", b"")
    assert list((state / "corrections-waiting").iterdir()) == []
    assert list((state / claims.CLAIMS).iterdir()) == []
    (line,) = (state / "corrections.log").read_text().splitlines()
    assert json.loads(line)["error"] == "the hook could not hand the message on"
    assert PROMPT not in (state / "corrections.log").read_text()
    assert not calls.exists()


def test_with_no_command_of_the_app_nothing_is_claimed_or_written(
    tmp_path: Path,
) -> None:
    hook, calls = stand_in(tmp_path / "app")
    (tmp_path / "app" / "bin" / "lem").unlink()
    workspace(tmp_path / "repo")
    home = yes_home(tmp_path / "config")
    before = files_of(tmp_path)
    ran = hooked(
        "corrections",
        typed(tmp_path / "repo"),
        LEM_HOOK_BIN=str(hook),
        XDG_CONFIG_HOME=home,
    )
    assert (ran.returncode, ran.stdout, ran.stderr) == (0, b"", b"")
    assert files_of(tmp_path) == before
    assert not calls.exists()


def test_a_machine_file_main_would_refuse_says_no(tmp_path: Path) -> None:
    hook, calls = stand_in(tmp_path / "app")
    workspace(tmp_path / "repo")
    for text in (
        "[corrections]\ncollect = true\nsend = true\n",
        "[corrections]\ncollect = true\n[nonsense]\nx = 1\n",
    ):
        home = tmp_path / "config" / text.split("\n")[-2].replace(" ", "")[:8] / "lem"
        home.mkdir(parents=True)
        (home / folders.MARKER).write_bytes(folders.FORM)
        (home / "machine.toml").write_text(text)
        hooked(
            "corrections",
            typed(tmp_path / "repo"),
            LEM_HOOK_BIN=str(hook),
            XDG_CONFIG_HOME=str(home.parent),
        )
    time.sleep(0.5)
    assert not worker_calls(recorded(calls))
    assert not (tmp_path / "repo" / ".lem" / "state" / "corrections-waiting").exists()


def codex_plugin(folder: Path) -> Path:
    """Lem's plugin as Codex loads it: this checkout's hooks, and a Codex manifest of the app's
    own version, so that no release of the app's manifest alone stops the hook."""
    folder.mkdir()
    (folder / "hooks").symlink_to(ROOT / "hooks")
    manifest = json.loads((ROOT / versions.CODEX_MANIFEST).read_text())
    manifest["version"] = versions.version_of(str(ROOT))
    path = folder / versions.CODEX_MANIFEST
    path.parent.mkdir()
    path.write_text(json.dumps(manifest))
    return folder


def test_a_codex_lead_hands_on_its_turn_id_and_agent_for_the_rollouts_read(
    tmp_path: Path,
) -> None:
    hook, calls = stand_in(tmp_path / "app")
    workspace(tmp_path / "repo")
    rollout = ROOT / "tests/fixtures/codex/rollout-typed-and-queued.jsonl"
    turn = "019b0d1e-5b10-78f0-ac83-0000000000b2"
    # the UserPromptSubmit event of codex-cli 0.176.0 (its schema, `user-prompt-submit.command
    # .input`): the turn's id, and no prompt id
    event = {
        "hook_event_name": "UserPromptSubmit",
        "prompt": PROMPT,
        "cwd": str(tmp_path / "repo"),
        "session_id": "019b0d1e-5a00-7d81-b2f6-0000000000a1",
        "transcript_path": str(rollout),
        "turn_id": turn,
        "model": "gpt-6.2-sol",
        "permission_mode": "default",
    }
    plugin = json.loads((ROOT / "hooks/codex.json").read_text())
    (prompt_hook,) = plugin["hooks"]["UserPromptSubmit"][0]["hooks"]
    ran = subprocess.run(
        ["/bin/sh", "-c", prompt_hook["command"]],
        input=json.dumps(event).encode(),
        env=claude_environ(
            {
                "PLUGIN_ROOT": str(codex_plugin(tmp_path / "plugin")),
                "LEM_HOOK_BIN": str(hook),
                "XDG_CONFIG_HOME": yes_home(tmp_path / "config"),
            }
        ),
        cwd=tmp_path,
        capture_output=True,
        timeout=30,
        check=False,
    )
    assert (ran.returncode, ran.stdout, ran.stderr) == (0, b"", b"")
    (call,) = worker_calls(calls_of(calls, 1))
    written = json.loads(Path(call.rpartition(" ")[2]).read_bytes())
    turn_keys = {key: written.get(key) for key in ("agent", "transcript", "prompt_id")}
    assert turn_keys == {
        "agent": "codex",
        "transcript": str(rollout),
        "prompt_id": turn,
    }
    assert written["previous"] == "The landing starts now."


def test_criterion_3_a_reload_that_did_not_take_says_its_line_once_and_the_message_still_queues(
    tmp_path: Path,
) -> None:
    """The plan live-sessions-take-a-new-release-without-a-stop, criterion 3: a reload whose try
    in Lem's home is still pending after its wait loaded no module that checked in, so the
    owner's next message gets the try's one line as a `systemMessage`, once, and the try says
    `did_not_take`; the message goes to the queue all the same, also beside a try that a write
    cut short."""
    hook, calls = stand_in(tmp_path / "app")
    workspace(tmp_path / "repo")
    home = yes_home(tmp_path / "config")
    tries = Path(home) / "lem" / "reloads"
    tries.mkdir()
    line = (
        "Lem 0.4.34 is installed, and the reload of this session did not take: "
        "run /reload-plugins to load it."
    )
    pending = {
        "v": 1,
        "session": "c1",
        "from": "0.4.33",
        "target": "0.4.34",
        "at": int(time.time() * 1000) - 2 * RELOAD_WAIT_MS,
        "status": "pending",
        "line": line,
        "tried": ["0.4.34"],
    }
    (tries / "c1.json").write_text(json.dumps(pending))
    said = [
        hooked(
            "corrections",
            typed(tmp_path / "repo", prompt=prompt),
            LEM_HOOK_BIN=str(hook),
            XDG_CONFIG_HOME=home,
        ).stdout
        for prompt in (PROMPT, "and never force it")
    ]
    assert [json.loads(words)["systemMessage"] for words in said if words] == [line]
    assert said[1] == b""
    assert json.loads((tries / "c1.json").read_bytes())["status"] == "did_not_take"
    (tries / "c2.json").write_text(json.dumps({**pending, "session": "c2"})[:40])
    cut = hooked(
        "corrections",
        typed(tmp_path / "repo", session="c2"),
        LEM_HOOK_BIN=str(hook),
        XDG_CONFIG_HOME=home,
    )
    assert cut.stdout == b""
    assert len(worker_calls(calls_of(calls, 3))) == 3
