"""The `reach` hook: what an agent of a task's session may reach, and the load fence, in one
process before each Bash and edit tool's call (`PreToolUse`, matcher
`Bash|Edit|Write|MultiEdit|NotebookEdit` in Claude Code, `^(Bash|apply_patch)$` in Lem's Codex
hooks, `hooks/codex.json`).

It holds only a task's session (`LEM_TASK`; `hooks/run` starts no app without it or the file of
a here shape) and every agent of it, the lead and every agent it starts alike. Claude Code marks a
subagent with the event's `agent_id`; `agent_type` is no such mark, since `claude --agent NAME`
gives it to the session's own agent too (its hooks reference, read 2026-12-12; a probe of
2026-12-11 with Claude Code 2.1.345 found `agent_id` in a subagent's event, and none in the
session's own). In this order:

1. A command in the owner's name from an agent the session started, of any type, is refused
   (`reach_owner`): only the session's own agent runs his word.
2. A Bash line (`reach_bash`): no `git push`, `gh pr merge` or `gh api` write (`reach_gh`), no
   `git stash`, and a git command that changes a repository only in the task's worktree and on
   its own branch (`reach_git`, `reach_refs`, `reach_rebase`).
3. An edit tool's file, or each file of a Codex patch (`reach_edit`): the task's worktree, its
   folder but for Lem's records, or outside the repository.
4. The load fence (`load_fence`), for a Bash call that goes through: a failure of its own says
   nothing, as before.

It always prints one JSON object, `{}` for a call that goes through, so that `hooks/run` takes an
empty output for a fault. Its rule runs whole whatever the versions of the plugin and the app (the
plan live-sessions-take-a-new-release-without-a-stop, task 1). When the rule fails (an exception
after it read the event), it answers as `hooks/run` answers a fault: the text match of
`reach_owner.matched` refuses a subagent's command in the owner's name, and every other call goes
through with a warning, `systemMessage` for the person and `additionalContext` for the agent.

The owner's own session while a task's shape runs there has no `LEM_TASK` (`hooks/run` starts the
app for it by the file of a here shape): the rule above is not his, and only the load fence holds
its calls, with `{}` for every other call and on any failure (`shaped`).
"""

from lem.hooks import (
    load_fence,
    raw,
    reach_bash,
    reach_edit,
    reach_owner,
    reach_place,
    where,
)
from lem.hooks.main import FAILURES

TYPE_CHECKING = False
if TYPE_CHECKING:
    from collections.abc import Mapping

EVENT = "PreToolUse"
BASH = "Bash"
PASSED = "{}"
OWNER = (
    "Lem refused this command: it acts in the owner's name, and only the task's session runs "
    "his word, with his typed words or his reply as proof. Say in your report what the command "
    "was for, and leave it to the session."
)


def answer(environ: Mapping[str, str], behind: str | None) -> str:
    """Claude Code's answer to the call of the event on stdin: a deny with its reason, the
    load fence's deny, a warning when the guard did not run, or `{}`. `behind`, the older
    app's line, which only `session-start` is given, changes nothing here."""
    received = raw.received()
    if where.slug_of(environ) is None:
        return shaped(received, environ)
    try:
        return ruled(received, environ)
    except FAILURES as error:
        return faulted(received, f"{type(error).__name__}: {error}")


def shaped(received: bytes, environ: Mapping[str, str]) -> str:
    """The answer in the owner's own session while a task's shape runs there: the load
    fence's deny of a test run, else `{}`, and `{}` for an event that is no JSON."""
    found = raw.parsed(received)
    held = "" if found is None else fenced(found, environ)
    return held or PASSED


def ruled(received: bytes, environ: Mapping[str, str]) -> str:
    """The answer of the rule to the event `received`; ValueError for an event that is no
    JSON."""
    found = raw.parsed(received)
    if found is None:
        raise ValueError("the hook's event is no whole JSON")
    said = refusal(found, environ)
    if said:
        return denied(said)
    return fenced(found, environ) or PASSED


def refusal(found: raw.Event, environ: Mapping[str, str]) -> str | None:
    """Why the call of the event `found` is refused; None when it goes through."""
    tool = raw.text(found, "tool_name")
    if tool == BASH:
        return bash_refusal(found, environ)
    if tool not in reach_edit.EDITS:
        return None
    task = reach_place.task_of(found, environ)
    return reach_edit.refusal(found, task) if task else None


def bash_refusal(found: raw.Event, environ: Mapping[str, str]) -> str | None:
    """Why the Bash call of the event `found` is refused: a command in the owner's name from an
    agent the session started first, then the line's reach; None when it goes through."""
    given = found.get("tool_input")
    line = raw.text(given, "command") if isinstance(given, dict) else ""
    started = bool(raw.text(found, "agent_id"))
    if started and reach_bash.in_his_name(line):
        return OWNER
    task = reach_place.task_of(found, environ)
    return reach_bash.refusal(line, raw.text(found, "cwd") or None, task, environ)


def fenced(found: raw.Event, environ: Mapping[str, str]) -> str:
    """The load fence's deny of a test run; nothing for any other call, and when the fence
    fails."""
    try:
        return load_fence.held(found, environ)
    except FAILURES:
        return ""


def faulted(received: bytes, why: str) -> str:
    """The answer when the guard did not run: a command in the owner's name from an agent the
    session started is refused by the text match, and every other call goes through with a
    warning."""
    import json

    if reach_owner.matched(received.decode(errors="replace")):
        return denied(
            f"Lem's guard failed ({why}), and this call comes from an agent the session started "
            "and names a command in the owner's name, so Lem refused it: only the task's "
            "session runs his word. When the command is only quoted, as in a commit message, "
            "write the message in a file and run `git commit -F FILE`."
        )
    warning = f"lem: the reach guard of this task's session did not run ({why})."
    context = (
        f"{warning} Lem did not check this call. Keep to the task's worktree and its branch, "
        "push nothing, and run no command in the owner's name."
    )
    specific = {"hookEventName": EVENT, "additionalContext": context}
    return json.dumps(
        {"systemMessage": warning, "hookSpecificOutput": specific}, ensure_ascii=False
    )


def denied(reason: str) -> str:
    """Claude Code's deny of the call, whose reason the agent reads."""
    import json

    decision = {
        "hookEventName": EVENT,
        "permissionDecision": "deny",
        "permissionDecisionReason": reason,
    }
    return json.dumps({"hookSpecificOutput": decision}, ensure_ascii=False)
