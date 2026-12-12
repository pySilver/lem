"""A real Claude Code loads the checkout as Lem's plugin: one prompt with `--plugin-dir` at the
checkout, in a home folder of the test, against a model on loopback. The session lists each
skill and the builder as `lem:NAME`, its hooks fire (`serve` and `session-start` on its start,
`corrections` on the prompt, each for the same session), and Lem's own readers read the
transcript it wrote: the first prompt (`claude_transcript`), the end of the turn
(`claude_turns`) and the tokens of a reply of two blocks, counted once (`claude_tokens`).

The hooks run through a script of the test (`LEM_HOOK_BIN`) that keeps each selector's event in a
file of its own, so no hook starts Lem's app. The model on loopback answers every request with
one message of two text blocks: Claude Code writes one record a block, each with the message's
id and its usage (`claude_tokens`' docstring).

The program is Claude Code itself at `~/.local/bin/claude` of the user's home as `pwd` gives it,
the native installer's place, and only then `claude` on the `PATH`: a `claude` on the `PATH` may
be a wrapper that reads `$HOME`, which cannot start under the test's home (one exited with 126 on
2026-12-08). A machine with neither, or a program that cannot start under the test's home
(`claude --version` before the case), is a fault of the machine with its fix ("A release" in
AGENTS.md), never a plugin that failed.
"""

import itertools
import json
import os
import pwd
import shutil
import subprocess
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

from lem.adapters import claude_tokens, claude_transcript, claude_turns
from lem.ports.harness import Tokens, Transcript

ROOT = Path(__file__).resolve().parents[2]
INSTALL = "curl -fsSL https://claude.ai/install.sh | bash"
MISSING = f"Claude Code is missing. Run {INSTALL}, then run the journeys level again."
SLUG = "plugin-load"
# The selectors whose events the case reads: the two SessionStart groups and the prompt's.
FIRED = ("serve", "session-start", "corrections")
# What the model on loopback spent on its one reply.
INPUT, OUTPUT = 7, 3
# A guess with room: the run took a few seconds on 2.1.345 (the lead's map, 2026-12-11).
TIME_LIMIT = 120


class LocalModel(BaseHTTPRequestHandler):
    """Answer each request on loopback with one message of two text blocks, in the stream
    format the client asked for. Each request's message has an id of its own, so that a reply
    the transcript keeps counts as one reply."""

    replies = itertools.count()

    def do_POST(self) -> None:
        request = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        usage = {"input_tokens": INPUT, "output_tokens": OUTPUT}
        message = {
            "id": f"msg_fixture_{next(self.replies)}",
            "type": "message",
            "role": "assistant",
            "model": request.get("model", "fixture"),
            "content": [],
            "stop_reason": None,
            "stop_sequence": None,
            "usage": usage,
        }
        blocks = [
            {"type": "text", "text": "fixture"},
            {"type": "text", "text": "reply"},
        ]
        delta = {"stop_reason": "end_turn", "stop_sequence": None}
        if request.get("stream"):
            events: list[tuple[str, dict[str, object]]] = [
                ("message_start", {"message": message})
            ]
            # a block's text comes in its delta: a text at the block's start is not shown,
            # and Claude Code asks again for a reply with no visible output (2.1.345)
            for index, block in enumerate(blocks):
                start: dict[str, object] = {
                    "index": index,
                    "content_block": {**block, "text": ""},
                }
                text: dict[str, object] = {"type": "text_delta", "text": block["text"]}
                events.append(("content_block_start", start))
                events.append(("content_block_delta", {"index": index, "delta": text}))
                events.append(("content_block_stop", {"index": index}))
            events.append(
                ("message_delta", {"delta": delta, "usage": {"output_tokens": OUTPUT}})
            )
            events.append(("message_stop", {}))
            content_type = "text/event-stream"
            body = "".join(
                f"event: {kind}\ndata: {json.dumps({'type': kind, **fields})}\n\n"
                for kind, fields in events
            )
        else:
            content_type = "application/json"
            body = json.dumps({**message, **delta, "content": blocks})
        encoded = body.encode()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)


def claude_program(home: Path, path: str) -> str:
    """Claude Code's program in `home`'s native place, else `claude` on `path`, else the fault of
    the machine."""
    native = home / ".local" / "bin" / "claude"
    if native.is_file() and os.access(native, os.X_OK):
        return str(native)
    found = shutil.which("claude", path=path)
    if found is None:
        pytest.fail(MISSING)
    return found


def started_version(claude: str, env: dict[str, str], cwd: Path) -> str:
    """What `claude --version` prints under `env`; fail as a fault of the machine, with the
    install line, when the program cannot start there."""
    try:
        done = subprocess.run(
            [claude, "--version"],
            env=env,
            cwd=cwd,
            capture_output=True,
            text=True,
            timeout=TIME_LIMIT,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        why, output = str(error), ""
    else:
        output = (done.stdout + done.stderr).strip()
        if done.returncode == 0:
            return output
        why = f"`claude --version` exited with {done.returncode}"
    pytest.fail(
        f"Claude Code at {claude} cannot start under the test's home folder: {why}.\n"
        f"Run {INSTALL}, which puts Claude Code itself at ~/.local/bin/claude, then run the "
        f"journeys level again.\n{output}"
    )


def closed_environment(
    home: Path, tmp_path: Path, port: int, hook: Path
) -> dict[str, str]:
    """The environment of the case's Claude Code: the test's home, no key but the fixture's, the
    model on loopback, and every proxy at a closed port."""
    return {
        "HOME": str(home),
        "TMPDIR": str(tmp_path),
        "PATH": "/usr/bin:/bin",
        "CLAUDE_CONFIG_DIR": str(home / ".claude"),
        "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1",
        "DISABLE_AUTOUPDATER": "1",
        "ANTHROPIC_BASE_URL": f"http://127.0.0.1:{port}",
        "ANTHROPIC_API_KEY": "local-fixture",
        "HTTP_PROXY": "http://127.0.0.1:1",
        "HTTPS_PROXY": "http://127.0.0.1:1",
        "NO_PROXY": "127.0.0.1",
        "LEM_HOOK_BIN": str(hook),
    }


def prompted(claude: str, prompt: str, cwd: Path, env: dict[str, str]) -> list[dict]:
    """Run one prompt with the checkout as the plugin; the events of its stream."""
    version = started_version(claude, env, cwd)
    run = subprocess.run(
        [
            claude,
            "-p",
            "--verbose",
            "--output-format",
            "stream-json",
            "--plugin-dir",
            str(ROOT),
            "--tools",
            "",
            "--strict-mcp-config",
            "--setting-sources",
            "",
            prompt,
        ],
        check=False,
        cwd=cwd,
        capture_output=True,
        text=True,
        timeout=TIME_LIMIT,
        env=env,
    )
    assert run.returncode == 0, (claude, version, run.stderr, run.stdout)
    return [json.loads(line) for line in run.stdout.splitlines() if line.strip()]


def test_the_plugin_loads_its_skills_and_builder_its_hooks_fire_and_lem_reads_the_transcript(
    tmp_path: Path,
) -> None:
    claude = claude_program(
        Path(pwd.getpwuid(os.getuid()).pw_dir), os.environ.get("PATH", "")
    )
    checkout, home = tmp_path / "repo", tmp_path / "home"
    checkout.mkdir()
    home.mkdir()
    hook = tmp_path / "hook"
    hook.write_text('#!/bin/sh\ncat > "$HOME/event-$1.json"\n')
    hook.chmod(0o755)
    prompt = f"Read {checkout}/.lem/state/tasks/{SLUG}/session.md and follow it."
    with ThreadingHTTPServer(("127.0.0.1", 0), LocalModel) as server:
        thread = threading.Thread(target=server.serve_forever)
        thread.start()
        try:
            env = closed_environment(home, tmp_path, server.server_port, hook)
            events = prompted(claude, prompt, checkout, env)
        finally:
            server.shutdown()
            thread.join()
    init = next(event for event in events if event.get("subtype") == "init")
    skills = {
        f"lem:{path.parent.name}" for path in (ROOT / "skills").glob("*/SKILL.md")
    }
    agents = {f"lem:{path.stem}" for path in (ROOT / "agents").glob("*.md")}
    assert skills - set(init["skills"]) == set()
    assert agents - set(init["agents"]) == set()
    events_of = {selector: home / f"event-{selector}.json" for selector in FIRED}
    assert [name for name, path in events_of.items() if not path.is_file()] == []
    fired = {
        selector: json.loads(path.read_text()) for selector, path in events_of.items()
    }
    assert fired["corrections"]["prompt"] == prompt
    session = fired["session-start"]["session_id"]
    assert {each["session_id"] for each in fired.values()} == {session}
    transcript = Path(fired["corrections"]["transcript_path"])
    assert transcript.is_relative_to(home)
    # Lem's own readers on the transcript Claude Code wrote
    assert claude_transcript.task_named(transcript) == SLUG
    newest_first = list(claude_transcript.entries(transcript.read_bytes().splitlines()))
    turn = claude_turns.turn_of(reversed(newest_first))
    assert turn is not None
    assert turn[0] == "ended"
    assert turn[1] is not None
    spent = claude_tokens.tokens_of((Transcript(path=str(transcript), claude=session),))
    assert spent == Tokens(input=INPUT, output=OUTPUT, sessions=1)
