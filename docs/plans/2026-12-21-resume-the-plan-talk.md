# Resume the plan talk after the owner answers the reviewer's prompt

careful: yes. Two topics are in reach: "A decision that is the owner's is taken without him", since the trust of Codex's hooks is his and task 1 holds a task while the reviewer's agent waits for that answer, and must never answer it; and "A task's record is lost or wrong", since task 1 puts a hold on the task and lifts it, and changes when `lem session wait` ends for a hold.

## Acceptance criteria

Size: full, because the change adds a command that holds a task and reads a pane, changes when a wait ends, and changes four stage texts that the plan talk follows.

1. When the reviewer of a plan talk stops at its own agent's prompt that only the owner can answer, "Waits for you" (and his Inbox, when it is on) shows one row that names the task, the pane and the prompt, and Lem sends him no other notice about it while the row stands.
   1. The defender of keep-the-experts-answers opens the Codex reviewer in the right pane of the session "keep-the-experts-answers · plan talk".
   2. Codex shows its prompt "Hooks need review: 4 hooks are new or changed".
   3. "Waits for you" shows one row for keep-the-experts-answers: the reviewer waits at its agent's prompt "Hooks need review" in the right pane of "keep-the-experts-answers · plan talk", and the owner answers it there himself. With the Inbox on, the same row is a note in his Inbox.
   4. The lead writes no line about it, and Lem sends no status wake to the lead while the row stands.
2. After the owner answers the prompt and the reviewer is ready, the same talk goes on by itself, with no word from the owner to the defender or to the lead.
   1. At 08:21 the owner picks an option of the prompt in that right pane.
   2. The prompt's words leave the pane's screen.
   3. The row leaves "Waits for you", and the defender sends the reviewer its first message with the plan.
   4. The lead's wait goes on, and ends only when the talk ends.
3. While the reviewer's prompt waits for the owner, Lem does not answer it, hide it or replace the reviewer, and it changes no trust setting and no agent settings file, wherever that file is, the repository's own included.
4. A reviewer that is still working gets no row and the talk waits for it; a reviewer whose program closed loses its row and Lem starts it again in the same pane; and a prompt that still waits for the owner keeps its row for as long as it waits.
   1. A reviewer that works slowly and shows no prompt gets no row and no error, and the talk waits for it.
   2. A reviewer whose agent stopped loses its row, and the defender opens the same seat once more, as for any reviewer whose agent ended.
   3. A prompt that still waits keeps its row, however long it waits.
5. A task that has no plan review runs no new step, so nothing reads a terminal's screen or holds the task to wait for a reviewer's question.
6. When the night run waits on a task and that task stops to wait for the owner's answer, including a reviewer's question in its plan review, the night leaves that task and its branch as they are and moves to its next item.
7. The backlog report the-plan-talk-s-codex-reviewer-waits-for-hours-at-codex-s-prompt-on-new-or-changed-hooks.md is gone from the base after the merge.

## How it works

The defender's side of the talk, from the reviewer's open:

```mermaid
flowchart TD
  A["The defender opens the reviewer in the right pane"] --> B{"Does the pane show a prompt that only the owner answers?"}
  B -->|"no"| C["The talk goes on: a slow reviewer is no error"]
  B -->|"yes"| D["The task holds for the owner's step: one row in Waits for you"]
  D --> E["The defender waits in the background and types nothing"]
  E --> F{"What changed in the pane?"}
  F -->|"the prompt's words are gone"| G["The hold goes, and the defender sends the first message"]
  F -->|"the reviewer's agent stopped"| H["The hold goes, and the defender opens the same seat once more"]
  F -->|"nothing"| E
  H --> B
```

## Where the wait stopped (the evidence)

The three talks of 2026-12-21, read in the transcripts of their leads and their defenders:

1. Each defender opened the Codex reviewer (00:58Z, 01:46Z and 02:51Z), read "Hooks need review" on the right pane, marked its session waiting, wrote "answer it, then tell me here" in its own pane, and ended its turn, as `prompts/defender.md`, step 5, says: "go on when he says it is done".
2. Each lead's `lem session wait --until planned,held,blocked --companion ID --quiet talk-turns.md` ended on `quiet` every 45 minutes. Each lead read both screens, found no seat error, wrote the owner a line in its own pane, and waited again. Two leads then dropped `--quiet` to stop the empty wakes (keep-the-experts-answers at 03:14Z, show-the-original-criterion at 05:07Z). Lem's guard sent the lead of keep-each-merge-issue `lem: keep-each-merge-issue status` five times (04:01Z to 07:04Z), and each turn answered "Nothing has changed".
3. The owner answered the three prompts at about 07:21Z. Two reviewers were ready (`receiver: codex`). The reviewer of show-the-original-criterion had ended at the owner's answer and its pane showed a failed `codex resume`.
4. Nothing woke the defenders: their turns had ended, and a ready reviewer sends nothing. At 07:25:59Z a maintainer's session told each lead, each lead sent its defender agterm mail, and each talk went on at 07:26Z. The defender of show-the-original-criterion opened the same seat once more.

So the wait stopped at the defender, which waited for a word of the owner's that the stage asked for, and the owner learned of it in two panes of each task (the defender's and the lead's), with a new line from the lead at each wake. The 4 hooks are Lem's own Codex hooks (`hooks/codex.json`: two of SessionStart, one of UserPromptSubmit, one of PreToolUse), so Codex can ask again after an update of Lem.

## Rules and their places

- **Nothing of Lem types into the reviewer's pane while its agent's prompt waits, and nothing of Lem changes the agent's trust or settings.** Search: "session type", "type --stdin", "restart --pane", "tell(", "trust" in `src/lem` and `skills/lem`, one layer up (the defender's and the lead's texts that open the reviewer). Places:
  - `lem seat prompt` (task 1): reads the pane's screen and the session tree, and calls no verb of the terminal that writes into a pane.
  - `skills/lem/prompts/defender.md`, step 5; `skills/lem/stages/talk.md`, "A seat that fails"; `skills/lem/harness/claude-code/second-opinion.md`, steps 1 and 2 (the read of the pane before any open, a type or a restart, also at a defender's start again; the bullet "Trust this folder?"); `skills/lem/harness/claude-code/owner-steps.md` (task 2).
- **The reviewer is the pane of its stable token, never a side.** Search: "--pane right", "pane right", "--pane split", "paneID", "pane_id", "slot(" in `src/lem` and `skills/lem`. Places:
  - `lem seat prompt` and its terminal verb, by `--pane-id` and `Held.tokens` (task 1).
  - `skills/lem/prompts/defender.md`, step 5, and `skills/lem/harness/claude-code/second-opinion.md`, steps 1 and 2, which pass the token (task 2). The open's own `--pane right` of the launch and the lead's read of both screens in `skills/lem/harness/claude-code/plan-talk.md`, step 3, read an error, not the prompt, and stay.
- **Each look of the prompt's wait ends in at most one way, in the order cleared, gone, ready; a first look with no prompt is the same end with no hold.** Search: "ready", "gone", "cleared", "agent_runs" in `src/lem/app/sessions` and `src/lem/app/seats`. Places:
  - the looks of `lem seat prompt` (task 1);
  - `skills/lem/prompts/defender.md`, step 5, which takes each end, a second prompt after `ready` too (task 2).
- **Only `lem seat prompt` puts and lifts the prompt hold, its own only, under the task's lock, and never on an ended task; a move or a drop clears it as any hold, and the command then lifts nothing.** Search: "waits_for.put", "stepped(", "of_step", "update_held", "applied(", "ENDED" in `src/lem`. Places:
  - `model/landing/waits_for.py` (`prompt_of`) and the command's writes through `store/tasks.applied` (task 1);
  - `model/task/holds.moved` and `left`, which keep clearing every hold but the release stop on a move or a drop, and stay;
  - `skills/lem/prompts/defender.md`, step 5 (`cleared` on an ended task stops) (task 2).
- **The prompt hold's one notice is the row of "Waits for you" and its Inbox note, which name the pane and no answer in a session.** Search: "say go on", "What should the session", "held_where", "turn(", "wait_of", "or type your answer here" in `src/lem` and `skills/lem`. Places:
  - `addons/inbox/source.wait_of` and `addons/inbox/note.py`, `board/views/panel/answer.turn`, `app/owner/said.held_where`, and the command's `say` (task 1);
  - `skills/lem/harness/claude-code/ask-owner.md`, "Who sends"; `skills/lem/prompts/defender.md`, step 5 (no mark, no line); `skills/lem/stages/plan.md`, step 4.3 (the lead writes no line) (task 2).
  - `addons/inbox/body.common` ("What should the session of SLUG do?") is reached only for a row that asks, and stays; `model/owner/inbox_line.TYPED` ("or type your answer here") is not used by the command's `say`; `addons/inbox/note.py`'s "to say go on" for a task with no session is replaced for `prompt_of` by the pane (task 1).
  - The other step holds (`app/landing/review_archive.STEP`, `app/landing/checks_criteria.GIT_STEP`) keep "say go on", and stay.
- **A hold of the owner's step does not end a wait that names `blocked`, and stops the quiet end of a wait while it stands.** Search: "hold_word", "--until", "blocked" in `src/lem/app/sessions` and `src/lem/cli/session`, and each `lem session wait ... --until` of the stage texts. Places:
  - `hold_word` and `looked` of `src/lem/app/sessions/waits.py`, `HOLDS` of `src/lem/cli/session/wait.py`, `quiet_end` of `src/lem/app/sessions/wait_ends.py` (the quiet counts from the last look that saw the hold) (task 1).
  - `skills/lem/stages/talk.md`, "The turns go into talk-turns.md", which states the 45 minutes (task 2).
  - `skills/lem/stages/plan.md`, step 4.3, and `skills/lem/harness/claude-code/plan-talk.md`, step 2 (the lead's wait, which keeps its words); `skills/lem/stages/night.md`, step 4 (the night's wait, which adds `step`) (task 2).
  - `skills/lem/stages/land-repair.md` (`--until landed,dropped,answered`) and `skills/lem/stages/brainstorm.md` (`--event decision`) name no hold, and stay.

## Tasks

1. **The command, the hold's surfaces and the wait** (tests first for the wait, through `lem session wait`'s entry, which exists; tests after for `lem seat prompt`, a new command whose shape decides where its cases belong). Serves criteria 1 to 6.
   - `lem seat prompt SLUG reviewer --pane-id TOKEN --said "WORDS"`, run in the pair's session. `TOKEN` is the reviewer pane's stable token (`AGTERM_PANE_ID` of that pane, which `mailbox-chat.py status` prints as `peerPane` and agterm's tree as the split surface's `paneID`), so a swap of the panes moves nothing: the token follows its terminal (`adapters/agterm_tree.Node.slot`, as `app/sessions/seen.side_of` reads it). It reads that pane's visible screen through a new read-only verb of the terminal port (`ports/terminal.py` and its agterm adapter: `agtermctl session text --target SESSION --pane-id TOKEN`, with no `--all`, so a prompt left in the scrollback counts as gone), and that pane's program from the tree (`Held.tokens`). It refuses with a role other than `reviewer` and on an ended task (`landed`, `dropped`, `answered`). When its first look shows no WORDS, or no agent in that pane, it ends at once as below with no hold put, so a prompt that cleared between the defender's read and the command's first look is no refusal.
   - It puts the hold of the owner's step (`model/landing/waits_for.py`): a `Blocked` hold whose `why` opens with `STEP` and then the reviewer's prompt form, `the reviewer's agent waits at its prompt "WORDS" in pane TOKEN of "SESSION NAME":`, told apart by a new `waits_for.prompt_of(task)`. So `step_of`, `held`, `due`, the row of "Waits for you" (`model/owner/held.blocked_rows`), `addons/inbox/source.kept` and the guard's `watched` (no hold, no watch) read it as a step hold with no new key in the record. An older release reads it as any step hold. The fix says that the owner answers the prompt in that pane, and that the talk goes on by itself with nothing to type in a session.
   - The hold's surfaces name the pane and no answer in a session, for `prompt_of` alone: `addons/inbox/source.wait_of` makes its row a note (`asks` false, no session), whose words come from `addons/inbox/note.py`; `board/views/panel/answer.turn` and `app/owner/said.held_where` say "answer the prompt in that pane; the talk goes on by itself", in place of "say go on there". The command's `say` names the task, the pane and the prompt, with no "or type your answer here".
   - Who puts and lifts it: only `lem seat prompt`, each write under the task's lock (`store/tasks.applied`), and only its own hold: the change reads the hold under the lock and writes nothing when the task holds another hold, holds none, or has ended. A task that holds a prompt hold of the same TOKEN already is adopted (no second row, its `since` kept), so a defender that starts again takes over the wait of the one before; any other hold refuses (`waits_for.put` keeps a hold that stands).
   - It looks every 10 seconds (a guess, as `lem session wait`), and each look ends in at most one way, read in this order: (1) the task's hold is no longer a prompt hold of TOKEN: `cleared`, with the task's status, and it lifts nothing; (2) no pane of the session holds TOKEN, or its program is a shell (`app/sessions/agents.agent_runs` false): `gone`; (3) WORDS no longer on the visible screen while the agent runs: `ready`; else it looks again. `gone` comes before `ready`, so a shell with no prompt's words is `gone`, never both. On `ready` and `gone` it lifts its own hold, as above, with a move to the task's status, a line that says why, and the journal entry of that move. A look at a terminal that does not answer is taken again at the next look.
   - `lem session wait`: `hold_word` gives `step` for a hold of the owner's step (`waits_for.step_of`), `step` joins `HOLDS`, `quiet_end` gives no end while such a hold stands, and each look that sees such a hold moves the quiet's start to that look (`app/sessions/waits.looked` passes it to `quiet_end`), so a hold lifted after hours does not end the lead's wait at its next look: the 45 minutes count again from the lift.
   - Files: `src/lem/cli/seat/prompt.py` (new), `src/lem/cli/seat/verbs.py`, an app module for the hold and the looks under `src/lem/app/seats/` or `src/lem/app/sessions/`, `src/lem/ports/terminal.py` and its agterm adapter, `src/lem/model/landing/waits_for.py`, `src/lem/addons/inbox/source.py`, `src/lem/addons/inbox/note.py`, `src/lem/board/views/panel/answer.py`, `src/lem/app/owner/said.py`, `src/lem/app/sessions/waits.py`, `src/lem/app/sessions/wait_ends.py`, `src/lem/cli/session/wait.py`.
   - The cases that prove it, on stand-ins only: (a) a stand-in terminal whose pane TOKEN shows "Hooks need review" and then a Codex screen (`ready`), one whose pane shows a shell with no prompt (`gone`, not `ready`), one whose panes swap during the wait (still `ready` by TOKEN), and one whose task was dropped during the wait (`cleared`, no write); (b) `lem session wait` on a task record with a prompt hold: `--until planned,held,blocked` and `--quiet` on a file older than 45 minutes go on while the hold stands and for 45 minutes after its lift, and the night's `--until open,held,blocked,step,...` ends on `step` (criterion 6); (c) the Inbox's `wait_of` and the board's `turn` on that record: a note with no session, and the pane in place of "say go on".
2. **The texts and the report** (no tests: stage texts; criterion 6's wait is proved in task 1). Serves criteria 1 to 7.
   - `skills/lem/prompts/defender.md`, step 5: a prompt of the reviewer's agent that only the owner answers is no step that waits for his word in this pane: run `lem seat prompt SLUG reviewer --pane-id TOKEN --said "WORDS"` with `run-in-background`, set no waiting mark and write the owner no line (the hold's row is the one notice), and end the turn with a plain statement of the wait. Its end wakes the defender: `ready`, read the pane again, and when it shows another prompt that only the owner answers, run the command again with its words, else send the first message (or, in a talk that goes on, the message of "A talk that goes on"); `gone`, the same seat once more (`second-opinion`); `cleared` on an ended task, stop; `cleared` on any other, read the pane again and take it as at the open. A step that the defender's own agent refuses keeps the old rule.
   - `skills/lem/stages/talk.md`, a bullet beside "A seat that fails": the reviewer's prompt, which is no seat that fails and gets no stand-in; and in "The turns go into talk-turns.md", that the 45 minutes count from the lift of a prompt hold too.
   - `skills/lem/harness/claude-code/second-opinion.md`, steps 1 and 2: before any open, also at a defender's start again, read the right pane by its token: a prompt of the agent that only the owner answers is the command above, never an open, a type or a restart; an agent that runs with no prompt while `mailbox-chat.py status` says `none` is a slow start, waited for; only a shell, or no split, is opened; a pane gone or a shell after an agent ran is the "once more" of an agent that ended, or the error kinds of `lem seat failed`. The bullet "Trust this folder?" names every prompt of the reviewer's agent that only the owner answers, "Hooks need review" too, and the command; and the three cases of criterion 4 beside "A slow reviewer is no error".
   - `skills/lem/harness/claude-code/ask-owner.md`, "Who sends": the prompt hold's message is a note that names the pane, answered there, and its `say` has no "or type your answer here".
   - `skills/lem/harness/claude-code/owner-steps.md`: a bullet for the review of hooks of Codex, kept in his Codex configuration.
   - `skills/lem/stages/plan.md`, step 4.3: the lead's wait does not end while the reviewer waits at its prompt, and the lead writes no line about it.
   - `skills/lem/stages/night.md`, step 4: `step` joins the night's `--until`.
   - `docs/backlog/the-plan-talk-s-codex-reviewer-waits-for-hours-at-codex-s-prompt-on-new-or-changed-hooks.md`: removed with `git rm`.

## Plan talk

Who argued the plan:

- The reviewer: Codex, GPT 6.3 Astra at high (its pane's status line), the seat `codex/gpt-6.3-astra:high` from `.lem/settings.local.toml`. It was the one reviewer that sat.
- The defender: Claude Code, Opus 5.5 at high (its pane's status line). Two families.

The talk had six turns for seven questions (bound 30). Both say-back paragraphs agreed with the criteria and the code, so there was no question 1. Each question below was repaired once in commit edc4f32ed, which changed Task 1, Task 2, "Rules and their places" and "Decisions".

2. **A second launch into a live prompt** (second-opinion.md, steps 1 and 2). Settled, closed at the cause: the defender reads the pane by its token before any open, type or restart, also at a start again. A prompt goes to `lem seat prompt`, a running agent with no prompt is a slow start, and only a shell or no split is opened. Settled by the two, not checked by the review.
3. **The reviewer's pane through a swap** (`adapters/agterm_tree.Node.slot`, `app/sessions/seen.side_of`). A design choice. The repair, a root change of the decision "The defender waits, by a read of the pane's visible screen", reads the prompt's pane by its stable token. The reviewer: after a swap during the wait and an answer that closes Codex, `gone` sends the defender to the "once more" of second-opinion.md step 2, whose launch types into `--pane right`, now the defender's own pane; criterion 4 asks for the same pane. The defender: that launch and `waiting.gone_companion`'s left read are base behavior. It held twice, so it goes to `stages/plan.md`, step 5.
4. **One notice in one place with a live lead** (`addons/inbox/source.wait_of`, `board/views/panel/answer.turn`, `app/owner/said.held_where`, `model/owner/verbs.held_step`). A design choice. The repair: a prompt form of the step hold (`waits_for.prompt_of`) whose row is a note naming the pane, and no mark or line from the defender. The reviewer: the `why` names "pane TOKEN", while criterion 1, case 3 names "the right pane of" the pair's session, and `held_step` prints `why` and `fix` as written. The defender refuted the part about the text that ends the turn (sent nowhere), and not the part about the side. Decision named: "The notice is the hold of the owner's step" (cite: `lem ask put` refuses every ask in an autonomous task; `held.blocked_rows`, `source.kept`).
5. **The ends of the prompt's wait** (`app/sessions/agents.agent_runs`, second-opinion.md steps 2 and 3). A design choice. The repair: one end per look in the order cleared, gone, ready, and a first look with no prompt ends with no hold. The reviewer: after `ready`, task 2 sends the first message on any screen but another prompt, a shell too, which skips criterion 4.2's "once more"; and "cleared first" wins on a look before any put. Not refuted.
6. **The lead's quiet after a long hold** (`app/sessions/wait_ends.quiet_end`, `app/sessions/waits.looked`). Settled, closed at the cause: each look that sees a step hold moves the quiet's start to that look. talk.md's 45 minutes join the places. Settled by the two, not checked by the review.
7. **Who owns the hold after a start again or a drop** (`model/task/holds.moved`, `store/tasks.applied`, `waits_for.put`). A design choice, on the same decision as 4. The repair: only `lem seat prompt` puts and lifts its own hold under the task's lock, never on an ended task, and adopts a prompt hold of its token. The reviewer: after a move clears the first hold and a new defender puts one of the same token, an older command takes the new hold as its own.
8. **Tests first** (`docs/rulings/rulings.md`, "The plan, the build and the tests"; `agents/lem-tester.md`, rule 1). A design choice. The repair marked the wait tests first and the new command tests after. The reviewer: the ruling "Protect their tests before the code" and rule 1's import failure of a new unit cover the command's acceptance cases too. Not refuted.

Mechanisms the repairs added:

- The prompt form of the step hold and its three surfaces (question 4): a layer over "The notice is the hold of the owner's step", cited above, whose question closed as a design choice.
- The put and lift under the lock, by the command alone, with adoption (question 7): a layer over the same decision, a design choice.
- The quiet's start moved by each look that sees a step hold (question 6): at the cause, on "No quiet end while the step hold stands".
- The order of the ends (question 5): at the cause, on the plan's three ends, a design choice.

Raised, not argued: task 2 ends the defender's turn for a background command, and `skills/lem/harness/codex.md`, "run-in-background", gives a Codex defender no completion notice (its place: task 2 and `defender.md`, step 5). "What it will not verify" keeps a defender on Codex as not run yet.

Refused as unpriced: none.

What changed in the plan, by question and by task: Task 1 took the stable token (3), the prompt form and its surfaces (4), the end order and the first look (5), the quiet's start (6), the owner of the hold (7), and its marks and named stand-in cases with criterion 6 (8). Task 2 took the open order (2), the defender's ends and no mark or line (4, 5, 7), talk.md's 45 minutes (6), and ask-owner.md "Who sends" (4). "Rules and their places" took four rules (3, 4, 5, 7) and talk.md (6). "Decisions" took the token read (3), the quiet from the lift (6) and the prompt form (4).

## Decisions

- **The notice is the hold of the owner's step, not an ask.** `lem ask put` refuses every ask in an autonomous task, and the hold's row and Inbox note already reach him in one place in every task (`model/owner/held.blocked_rows`, `addons/inbox/source.kept`). A hold also keeps Lem's guard from the task (`SKILL.md`, "The board's server"), which removes the five status wakes of keep-each-merge-issue.
- **The defender waits, by a read of the pane's visible screen.** The defender is the agent whose turn the evidence shows stuck, and the pane's screen is the one place that shows the prompt. The mailbox's `receiver` read `none` both at the prompt and after the reviewer ended (show-the-original-criterion, 02:51Z and 07:27Z), so it cannot tell the two apart; the screen and the pane's program can. The pane is read by its stable token, not by its side, since agterm's swap moves the sides (`adapters/agterm_tree.Node.slot`).
- **A hold of the owner's step is `step` to `lem session wait`, not `blocked`.** With `blocked`, the lead's wait would end and the lead would close the pair (`stages/plan.md`, step 4.3), which ends the talk the owner is about to free. No stage text waits with `--until blocked` for a step hold but the night's, which adds `step`.
- **No quiet end while the step hold stands, and the quiet counts again from its lift.** The 45-minute end only woke the leads to read screens that showed the same prompt (eight empty wakes in the three tasks), and the row tells the owner already. Counted from the wait's start, a hold lifted after hours would end the lead's wait at its next look, before the reviewer's first turn.
- **The prompt hold is a form of the step hold, told apart by its `why`.** Every reader of a step hold (the row, the Inbox's `kept`, the guard, `due`, an older release) takes it with no new key in the record; only the three surfaces that tell the owner where to answer read `prompt_of`, so that they name the pane and no "say go on".
- **An answer that closes the reviewer brings it back once.** When the owner's pick ends Codex (show-the-original-criterion, 07:27Z), `lem seat prompt` ends `gone`, and the defender opens the same seat once more, as `second-opinion` says for any agent that ended; when the prompt shows again (he declined the trust), the row comes back for his answer, and after a second end the defender marks its session waiting and says it in one line, as today. The personas asked whether they would see the same question twice (decision 11): at most twice, and only when his own answer closed the reviewer.

## What it will not verify

A real Codex prompt: the checks use stand-ins only, with no change to real settings, sessions or trust. What Codex does after the option that refuses the hooks: the plan reads only whether the prompt's words left the screen and whether the agent still runs, and each of those ends is handled. A defender on Codex stays "not run yet".
