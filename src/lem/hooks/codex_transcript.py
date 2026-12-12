"""Only the visible assistant text of the Codex transcript, for the correction worker."""

import io
import json
import os

from lem.hooks import transcript


def visible(payload: object) -> str:
    """Read only output_text blocks from an assistant message with a public phase."""
    if not isinstance(payload, dict) or payload.get("type") != "message":
        return ""
    if payload.get("role") != "assistant" or payload.get("phase") not in {
        None,
        "commentary",
        "final_answer",
    }:
        return ""
    blocks = payload.get("content")
    if not isinstance(blocks, list):
        return ""
    texts = (
        block.get("text")
        for block in blocks
        if isinstance(block, dict) and block.get("type") == "output_text"
    )
    return "\n".join(text for text in texts if isinstance(text, str)).strip()


def agent_text(line: str) -> str:
    """Ignore tool output, reasoning, user messages and unfinished frames."""
    try:
        entry = json.loads(line)
    except ValueError:
        return ""
    if isinstance(entry, dict) and entry.get("type") == "response_item":
        return visible(entry.get("payload"))
    return ""


def last_text(path: str) -> str:
    """Read the latest visible assistant text from the same bounded tail as Claude Code."""
    try:
        with io.FileIO(path) as stream:
            size = os.fstat(stream.fileno()).st_size
            stream.seek(max(0, size - transcript.TAIL))
            tail = stream.read().decode(errors="replace")
    except OSError:
        return ""
    texts = (agent_text(line) for line in reversed(tail.split("\n")))
    return next((words for words in texts if words), "")
