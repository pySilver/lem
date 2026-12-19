# A record that does not read

Read by the task's own session when a `lem` command for its task refuses with the code
`record-unread`, or when `session.md` has `record unread:` (`lem session open SLUG --why record`
opened it), and at no other time. A newer Lem may not read a value that an older one wrote. The
task does not stop for that: "No stop. When a command cannot read a record, the task's own session
repairs it and goes on" (the owner, 2026-12-08). The repair goes through `lem task repair`, never
through an edit of `task.json` by hand: the command takes the task's lock, writes the next
revision, keeps the old body and logs what it changed, and a hand edit does none of these.

## What the session reads

1. **The refusal**: the file (`task.json` in the task directory), the release the task began on,
   when the body still shows it, and msgspec's words, which name the place and what is wrong
   there (`Invalid enum value 'together' - at $.task.mode`). A body cut off in its middle gets
   msgspec's words only, with no place.
2. **The old body** itself, read and never changed. Its start holds `schema`, `release` and
   `revision`; the file of the repair names the last two and the slug.
3. **The current form**, where the refusal's words do not say it: a record of another task that
   this Lem reads, in `.lem/state/tasks/`.

## What the session may repair

Only a value that no choice of the owner's decides, and that the session can read from git or
from the record itself: an abbreviated commit, whose full id `git rev-parse` gives; a branch; a
key that this release names another way, with the value the old body holds. Each other value is a
loss: one that a choice of his decides (the way the task runs, his approval, his answer, his
review or careful mark), or a part of the record that is gone. A repair with a loss holds the task
`blocked` (below). Never guess a value for him.

## The repair

Write `repair.json` in the task directory, with the changes on the old body's JSON:

```json
{
  "task": "export-notes",
  "release": "0.4.25",
  "revision": 7,
  "changes": [
    {"at": "/landing/pushed", "to": "57b1fc8e0d4c2a9b3f6e1d7c8a5b4e2f1d0c9b8a"}
  ]
}
```

Each place is an RFC 6901 pointer into the old body's JSON (`/task/decisions/2/by` names an item
of a list; `~1` is `/` and `~0` is `~`), with `"to": VALUE` or `"remove": true`. Each value that no
change names stays as the old body holds it. Then:

```bash
lem task repair SLUG --file TASK_DIR/repair.json --why "WHY"
```

WHY says in plain words what was wrong and what it is now. The command writes the next revision,
keeps the old body as `task.json.unread-REVISION` in the task directory, which git ignores, and
logs a decision by `lem` with WHY and each change's old and new value; the pull request lists it.
Run the command that refused again, and go on from the record, as `prompts/session.md` says from
"Read, in this order", step 3.

Each refusal of the repair writes nothing. `repair-file`, `repair-unread`, `repair-other` and
`repair-whole`: correct the file as the fix says. `record-reads`: nothing is to repair.
`newer-release` and `record-form`: the owner updates Lem, as the fix says; mark this session as
waiting for him (`mark-waiting`) and say it in one line. `record-lost`: the body does not show its
form, release and revision at its start; mark this session as waiting and say the fix in one line.

## A repair with a loss

Add `--blocked LINE` to the repair. LINE names what is lost and what the owner does: he approves
the rebuilt criteria again, or he confirms or helps, or he drops the task. WHY names each decision
and approval that is lost, so that the pull request says so.

- **The old body's JSON parses**: give the changes the session can read, as above, and leave the
  rest as it is.
- **It does not parse** (the file ends in its middle): give the whole record as `record` in
  `repair.json`, with no `changes`, written from what the session could read, with the old body's
  slug, form (`schema`), release and revision, and with no approval of the criteria. A record of
  another form is refused with `repair-other`, and one with no `schema` is of form 1. Take the criteria's text from the plan on the task's branch, in the
  plans folder of the settings (`[paths] plans`), the file whose name holds the slug: `git -C
  WORKTREE show HEAD:PATH`, a read that commits nothing and rewrites nothing (`lem task plan-file`
  reads the record, and refuses until the repair). Copy the size, criteria, cases, charts and load, without the plan's test lines, to `criteria.md` in the
  task directory. Rebuilt criteria carry no approval, so the pull request is not green for them
  until he approves them again.

For example: `lem task repair export-notes --file TASK_DIR/repair.json --why "the file ends in the middle of
the criteria" --blocked "the approval of the criteria, the decisions and the journal are gone; the
criteria's text is rebuilt from the plan: the owner approves it again, or drops the task"`.

A task that ended (dropped, landed or answered) takes the repair too, and stays as it ended: it
takes no block, since it waits for nothing. Say the repair's line, and stop.

The task is then `blocked`, and "Waits for you" shows it with the fix "the owner confirms or helps
in the task's session, or drops it". Every move but a drop is refused (`repair-blocked`) until his
go on. When the criteria lost their approval, put the ask before waiting: follow `ask-owner`
with `lem ask put SLUG --criteria` on the rebuilt `TASK_DIR/criteria.md`, with its explainer
for a standard-track page, and with `--mockup mockup-N.html` when `directions.md` names an
approved version (its line `The approved mockup:`). The ask shows those bytes. Otherwise mark this
session as waiting for him (`mark-waiting`) and say the block's line.

- His yes to the rebuilt criteria: take the answer on that ask. For a typed yes, run
  `lem criteria approve SLUG --file TASK_DIR/criteria.md --typed "SENTENCE"`, with his whole
  sentence after the ask. For the Inbox or the page, take its answer as `ask-owner` says.
  After the approval, run `lem task repair SLUG --confirmed`. The approval leaves the block
  in place until that confirmation.
- His "go on", with no criteria lost: `lem task repair SLUG --confirmed`.
- His help: do what he says through `lem`, then `--confirmed` on his go on.
- His drop: `stages/correct.md`, "drop".

`--confirmed` lifts the block and writes his go on in the journal; the task goes on from its
record.
