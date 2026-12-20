# Recover the mockup question after a restart

careful: yes, because the change rewrites how Lem records the owner's answer on a mockup card, and a defect there reaches "A task's record is lost or wrong: its state, its decisions and its approved criteria" (task 1).

## Acceptance criteria

Size: full, because the change touches the take of the owner's answer, the list a new session reads, and the stage text that acts on it.

1. When the owner picks "Change it" with no note on a mockup card and the session stops right after Lem records that answer, the next session waits on no card he already closed, and Lem tells it to show him the same version again on one new card that says "Change it" needs a note.
   1. The version `mockup-2.html` of the task refund-confirm waits on its card in the owner's Inbox.
   2. The owner picks "Change it" and writes no note, and the Inbox closes the card.
   3. Lem records that his answer counts for nothing, and the session stops before its next step.
   4. A new session starts: nothing waits on the closed card, and Lem tells the session to show `mockup-2.html` again.
   5. The new card on `mockup-2.html` says that "Change it" needs a note of what to change.
2. When the session stops after Lem dropped the unanswered question on a mockup version and before it shows that version again, the next session is told to show that version again, and after that the owner's Inbox holds exactly one open card on it.
3. When the session restarts again after `mockup-2.html` was shown again, the owner still has only that one open card on it, Lem tells the session to show nothing again, and the session waits for his answer on that card.
4. A valid answer keeps its note and the rules of the base: "Change it" with the note "name the customer" on `mockup-2.html` is recorded with that note and the next version may be put; "It is right" and "Cancel the task", with or without a note, are recorded as on the base; and after none of them is the session told to put `mockup-2.html` again.
5. This branch deletes the two backlog items it fixes, `docs/backlog/a-restart-after-withdrawal-can-leave-the-owner-without-a-mockup-card.md` and `docs/backlog/a-restart-before-withdrawal-can-wait-on-a-closed-mockup-card.md`.

## How it works

The take and the withdrawal become one write, and the list a new session reads names the version to put again until a newer ask of that version exists.

```mermaid
flowchart TD
  A["The owner picks Change it with no note"] --> B["The Inbox closes the card"]
  B --> C["lem ask took: the question is withdrawn in the same write"]
  C --> D{"Does a newer ask of the same version exist?"}
  D -->|"no"| E["lem ask show names the version to put again"]
  E --> F["The session puts the version again"]
  F --> G["One open card on the version"]
  D -->|"yes"| H["lem ask show names nothing to put again"]
```

## Tasks

1. **The take withdraws, and the list names the version to put again** (criteria 1 to 5; tests after, because where the restart's check belongs depends on the shape the take and the list take). Files: `src/lem/app/asks/took_version.py`, `src/lem/app/asks/show.py`, the model they read (`src/lem/model/asks/mockup_end.py` or a module beside it), `skills/lem/stages/mockup.md` (step 1 and step 4), `skills/lem/harness/claude-code/ask-owner.md` ("A version of the mockup"), and the two backlog items, which the task removes.
   - When `lem ask took` reads a card answer that answers nothing on a version's ask (`took_version.unanswered`: "Change it" with no note, a skip, or words with no pick, each of which the Inbox closed the card at), it withdraws that question in the same write that keeps the reply as read, with the reason of the closed card. Its line to the session then says only to put the version again and to tell the owner where he answers.
   - `lem ask show` gives, for a version whose newest ask was withdrawn by that rule with no answer and with no later ask of the same version, the version to put again and one line that says so. A version withdrawn for another reason (the task was dropped or parked, a breaker, a move) is not named. After the version is put again, `show` names nothing.
   - The new put of the same version makes a new card in the Inbox and does not hand back the closed message: check the idempotency key of `lem ask put` and the `mockup-waits` check (`mockup_checks.read_first`) on the same file and version.
   - The card of every version says that "Change it" needs a note of what to change: one prose line in the ask's form of `stages/mockup.md` step 3, inside the one `:::question` block, which `mockup_end.form_fault` already lets through. The take's line and the line of `show` tell the session to add that line to the ask file when the file lacks it (an ask file written before this change).
   - `stages/mockup.md` step 1 gets the case: `lem ask show` names a version to show again, so step 3 puts it with its ask file, with the note line, and makes no new version. Step 4 and `ask-owner.md` say the take withdrew the card already.
   - Run the real recovery path on disposable fixtures, as the unit and contract levels fake the Inbox, never the owner's Inbox: the stop after the take (criterion 1), the stop after the withdrawal before the put (criterion 2), the restart after the put (criterion 3), and a valid "Change it" with a note (criterion 4). Keep each run's output in the task directory, `recovery-runs.md`.

## Decisions

- The take withdraws the question itself, so the window of criterion 1 (an open ask whose card the Inbox closed) is no longer a state that Lem writes. Rests on: `took_version.unanswered` already decides there that the answer answers nothing and the card is closed, and `close.closing` is the withdrawal a later `lem ask close` would write.
- A record that the release before wrote inside that window (an open version's ask whose closing reply a take already handled) is not repaired: it needs a fresh read of the Inbox on every `lem ask show` for a case that only an interactive mockup round meets in the minutes after an upgrade. Rests on: mockup rounds run only in a task that runs with the owner (`stages/mockup.md`, its opening paragraph).
- No new key of the task's record, if the withdrawal's reason can tell the closed card from the other withdrawals; when it cannot, a new key follows the two-release rule of `AGENTS.md`.

## What it will not verify

- The real Plannotator Inbox: the ask forbids a question to the owner, so the runs use the fake Inbox of the test levels.
