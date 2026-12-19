---
name: lem-linear
description: "Lem's tracker skill for Linear: reads a ticket into a task, moves it and comments the landing. Lem's stages load it."
disable-model-invocation: true
---

# Linear, as Lem's tracker

A ticket is one more place an ask can come from, beside the owner's own words and a backlog
item. This skill reads it, and keeps the ticket true while Lem works: started when the work
starts, done and commented when it lands. Another tracker is
another skill of this shape and another value of `tracker.kind`.

The local backlog is a different thing, and this skill never touches it: a backlog item is never
mirrored to Linear, never needs a ticket, and no ticket is created from one unless the owner
asks for that ticket in his own words.

## The settings

`lem settings show` prints `tracker`. When it is null, the project has no tracker: say so and stop.
The one exception is "check" at onboarding, before the table is written. The table has one key,
`kind`, which is `linear` here. Everything else is read from the ticket and from Linear, never
from a setting: the team, the server and the status.

The team of a ticket is the letters of its id before the hyphen (`MBZ` in `MBZ-12`).

> **The status.** `list_issue_statuses` with the ticket's team, and the status whose type is
> `started` when the work starts, or `completed` when it lands. A team can have two or more of a
> type (a real team had "In Progress" and "In Review", both `started`, read on 2026-11-18). Then
> take the one whose name says that the work began, never one that names a later step (a review,
> a test, a release); for `completed`, the one that says done, never one that says cancelled or
> duplicate (Linear gives those types of their own). When the names do not settle it, move
> nothing, and tell the owner in one line, with the names. The step stays not written down.
>
> **A ticket that is already there.** A ticket whose status is already of the type it would get,
> or of a later one (`completed` is later than `started`; `canceled` and `duplicate` are later
> than both), is not moved, and the step is written down as done. So Lem and an automation of
> Linear that moves a ticket by its pull request never work against each other, and nothing in
> the settings says who moves.

## The server's tools

The Linear server gives these tools, and your agent shows them under its own prefix for the
server (the harness file says which, and whether a tool loads on its first use): `get_issue`,
`get_team`, `list_issue_statuses`, `list_comments`, `save_issue`, `save_comment`. The server is
the Linear MCP server connected in your agent, whatever its name. With more than one (one for each
workspace), use the one whose teams hold the ticket's team key: `get_team` with the key on each,
and the one that answers. When your session cannot call them, the server was added after the
session started, or it is not signed in: say that, name the part "Linear" of `docs/tickets.md`, and stop. Never fall
back to a guess of the ticket from its URL.

What follows about each tool's answer was read from the real server on 2026-11-15, with one
ticket of one team. The four procedures from "check" to "land" ran on that ticket the same day,
with the two status names in the settings of that day and a test of the workspace and the team
that is gone now; the status by its type, "drop" and "answer" have not run yet.

## check

Run it at onboarding, when the `[tracker]` table is added, and when the owner asks in words. It
is no command the owner has to know. It takes a team key: the one the repository shows, or the
letters of a ticket id the owner gives.

1. `get_team` with the key, on the server as above. An answer means that this connection sees the
   team; it returns the team's `id`, `key` and `name`. No answer from any server means that the
   connection is signed in to another workspace, or that the key is wrong: say so and stop.
2. `list_issue_statuses` with the team's `id`, and the status for `started` and for `completed`
   as above.
3. Say the result in two lines: the team by its key and name, with the server that sees it when
   there are two; the two statuses, each as found, absent, or not settled by the names (with the
   names). Ask nothing, write nothing to the settings, and change nothing in Linear.

## read

For an ask that is a ticket: an id (`MBZ-12`) or a `linear.app` URL, where the id is the part
after `/issue/`.

1. `get_issue` with the id. Give back, for `stages/new.md`: the `id` (`MBZ-12`, never the
   `uuid`), the URL, the title, the description as written, the status (`status` is its name,
   `statusType` its type), the labels, and `gitBranchName` when the ticket gives one.
   The parent is not in the default answer. When the ask needs its context, call `get_issue`
   again with `parentId` among its `fields`, and once more for the parent's title. For an ask that
   was a URL, the URL in the answer has the same workspace (`linear.app/WORKSPACE/`); when it has
   another, the connection is signed in to another workspace: say so and stop.
2. A ticket whose `statusType` is `completed`, `canceled` or `duplicate`: say so and ask the
   owner whether the work is wanted again. Do not start it by yourself.
3. The description is the ask. Do not improve it. When it is empty, the title is the ask, and
   `stages/request.md` decides whether that is clear enough. The discussion under the ticket is not
   part of the ask, and neither is an attachment or a picture: when the description points at
   one, say so to the owner, who says whether it counts.

Reading writes nothing to Linear.

## What was done to a ticket is written down

`lem task show SLUG` gives, for a task that came from a ticket, its ticket and the steps written
down: what Lem did to that ticket so far. Before a write, look there: a step that is listed was
done, and it is never done again. When `ticket.holder_unknown` there names records that do not
read, one of them may hold the ticket now: take no step, and tell the owner to restore those files.
After a write that the server took, write the step down at once:

```bash
lem task ticket SLUG started|commented|landed|dropped|answered
```

The same output says what an ended task's ticket still waits for: a later session sees there what
a session before it did not finish.

A session can also be cut off between the two: the server took a comment, and the step was not
written down yet. So each comment of Lem's ends with a line of its own, `lem: SLUG landed`,
`lem: SLUG dropped` or `lem: SLUG answered`, and before a comment is posted, `list_comments` on the ticket is read for
that line. When it is there, the comment was posted: write the step down and post nothing. A
comment that ends with `lem: SLUG landed` counts only when it also names this task's pull request
or landed range ("land", step 1). A status change needs no such line, because a ticket that
already has the status is left as it is.

## start

When the task's lead starts (`stages/start.md`).

1. The status of the type `started`, as above. A ticket already there or later is left as it
   is: write the step `started` down and stop.
2. `save_issue` on the ticket with that status. Nothing else: not the assignee, not the labels,
   not the description. Then write the step `started` down.

## land

After the task's state is `landed` (`stages/land.md`), which the landing writes when the pull
request is merged or the ready branch is on the base branch, and not before.

1. Unless `commented` is written down, or a comment on the ticket ends with `lem: SLUG landed`
   and names the pull request's address or the landed range that this comment gives:
   `save_comment` on the ticket, in plain words: what the owner gets, the pull request's
   address or the landed range, the base branch, and the last line of each gate command. A
   decision Lem took alone is written as Lem's ("decided without the owner: ..."), never as
   his. Its last line is `lem: SLUG landed`. Then write the step `commented` down. A comment
   that ends with that line and names another pull request or range is the comment of an
   earlier task of the same slug, which the prune deleted after `state.keep_days`: it does not
   count.
2. Unless `landed` is written down: the status of the type `completed`, as above. A ticket
   already there (an automation of Linear moves it when its pull request merges) is left as it
   is; otherwise `save_issue` with that status. Then write the step `landed` down.

A landed task's ticket is finished when `lem task show SLUG` says it owes nothing. Until then the
landing still owes the ticket this procedure, and each step of it skips what is done.

## drop

When a task that came from a ticket is dropped (`stages/correct.md`, "drop").

1. Unless `dropped` is written down, or a comment on the ticket ends with `lem: SLUG dropped`:
   `save_comment` that says the task was dropped, and why in one line. Its last line is
   `lem: SLUG dropped`. Then write the step `dropped` down.
2. No status change. Tell the owner which status the ticket has now: where a ticket goes when
   its work is not done is his call, and he moves it.

## answer

When a task that came from a ticket ends as `answered`: its investigation found that the bug is
not one, or answered the question, and nothing is merged (`stages/investigate.md`). A drop's comment would tell the people who read the ticket that the work was
not wanted, while the task has a finding for them; so an answer has its own comment.

1. Unless `answered` is written down, or a comment on the ticket ends with `lem: SLUG answered`:
   `save_comment` with the answer as the task's record gives it in one line (its investigation, as
   `lem task investigated` wrote it: the `line`, and the `where` when it has one), and, while
   the task's directory holds the report (`investigation.md`), that it is there, not on the
   ticket. Its last line is `lem: SLUG answered`.
   Then write the step `answered` down.
2. No status change, as for a drop. Tell the owner which status the ticket has now: whether an
   answer closes the ticket is his call, and he moves it.

## tick

For a feature in parts only: a task that a part names as its feature (`part_of` in
`lem task show PART`). A part has no ticket; the feature's ticket holds the plan of its parts, in
one comment of Lem's own. Run it after the split, after each part lands, and after the feature's
own "land".

1. The comment's text comes from the records, never from the ticket. One line for each part:
   first the tasks of the feature's `after` (`lem task show NAME`) whose `part_of` is NAME, in
   that order, then any other task whose `part_of` is NAME (`lem task list --ended`). A part that
   landed is `- [x] PART: WHAT IT DOES`, and every other part is `- [ ] PART: WHAT IT DOES`, with
   ` (dropped)` or ` (answered)` at its end when it ended so. What it does is the first line of
   the part's ask. Then an empty line, and the last line `lem: NAME parts`.
2. Read the ticket's comments. A comment counts only when its last line is `lem: NAME parts` and
   it was made at or after the feature opened (`task.opened` in
   `.lem/state/tasks/NAME/task.json`): an earlier one is the comment of an earlier feature of the
   same slug, which the prune deleted after `state.keep_days`. With no such comment, post the
   text as a comment. With one, edit the first such comment to the text, and only when its text
   differs; when it is the same, write nothing. An edit replaces what was there, a change a
   person made by hand too: tell the owner that the comment was written again from the records.
   A hand edit that removed the last line leaves no comment to find, so the next tick posts a
   second one.
3. Write no step down. The same records give the same text, so a tick run again sets no box
   twice, and a box that a stop lost comes back at the next tick.

`lem issue tick NAME` does the same for an issue of GitHub, and its text is the one to match.
Whether Linear draws the boxes of a comment is not yet read from the real server.

The connection is a person's, so Linear shows that person as the author of the comment and of
the status changes. The comment's last line is what says that Lem wrote it; never leave it out.

## What this skill never does

- It writes to no ticket but the one a task came from.
- It creates no ticket, closes no ticket by another way than "land", and deletes nothing.
- It does not change the team's statuses, labels or settings.
- It does not answer a comment on the ticket: what a person writes there is for the owner.
