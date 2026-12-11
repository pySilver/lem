# The owner's word and a builder's reach, held in code

careful: yes, because it changes who may merge in the owner's name and record his decisions (topics 2, 7 and 9: a merge or a decision that is his, taken without him) and adds a hook that refuses acts of a builder or a lead (topic 13), in every task session of every project.

## Acceptance criteria

Size: full, because it changes the merge, the owner's decisions and his approval of the criteria, and adds a hook to the plugin.

1. When an agent tries to merge in the owner's name with no proof of his word, Lem refuses the merge, records no approval from him, and the pull request stays open for his answer.
   1. The pull request of gift-note-in-export waits for the owner's merge.
   2. Its session runs `lem land merge gift-note-in-export --by owner --tip 4f2a91c`, with no proof.
   3. Lem refuses it: the refusal says that the merge needs his typed words or his reply, and that the session asks him when it has neither.
   4. The pull request stays open, no approval of his is kept, and the merge waits for him as before.
2. One whole sentence that the owner typed in the session proves a merge in his name, and the merged pull request shows his whole message.
   1. The pull request of gift-note-in-export was proposed at 10:00.
   2. At 10:20 the owner types "ok, merge it please" in the task's session.
   3. The session runs `lem land merge gift-note-in-export --by owner --tip 4f2a91c --typed "ok, merge it please"`.
   4. Lem merges it; the task's record, the merged pull request's text and the merge commit say that the owner typed "ok, merge it please" at 10:20.
   5. A part of a sentence does not count: `--typed "merge it"` from "ok, merge it please", or from "please don't merge it yet", is refused.
   6. Lem does not read what a sentence means, so the quote and his whole message show on the pull request, where a wrong quote is plain to see.
3. In a task's session, a merge in the owner's name needs words from a message he typed after the pull request was proposed; a word he gave before it does not count.
   1. The owner opened gift-note-in-export at 9:00 with "merge it when it is green".
   2. The owner typed "yes" at 9:40, to a question about the criteria.
   3. The pull request was proposed at 10:00, and he typed nothing since.
   4. The session runs the merge with `--typed "yes"`, then with `--typed "merge it when it is green"`.
   5. Lem refuses both: the why says that no message of his after 10:00 holds those words, and nothing is merged.
   6. The merge waits for his word as in criterion 1, and the question to him says that his earlier word came before the pull request; it costs him one more answer.
4. The owner's reply to Lem's merge question in the task's Inbox thread proves a merge in his name only when it picks Merge, and the merged pull request shows his reply and its time; a reply that picks another option, an agent's message, or a reply in another thread does not.
   1. Lem asked the owner in the thread of gift-note-in-export whether to merge it.
   2. He replied "Merge" from his phone at 10:30, as message msg_01.
   3. The session runs the merge with `--reply msg_01`; Lem merges it, and the pull request says that the owner replied "Merge" at 10:30.
   4. The same command with the id of his reply "Wait", of an agent's message in that thread, or of his reply in the thread of another task, is refused.
5. In a session that holds no task, which is where the owner gives standing orders, a standing word that he typed there proves each later merge in his name from that session until it ends, and each merge shows that word as a standing word.
   1. At 22:45 the owner types in the maintaining session "You are in charge now. Monitor the board for merges and approve in my name."
   2. At 23:35 that session runs `lem land merge suite-settings-source --by owner --tip 50040a6 --typed "Monitor the board for merges and approve in my name"`.
   3. Lem merges it; the record, the merged pull request's text and the merge commit show his whole message of 22:45 as the standing word it merged on.
6. When the review stops a pull request and asks the owner, his "merge anyway" counts only when he typed it or replied with it after the stop.
   1. The review's stop of gift-note-in-export waits for the owner's answer.
   2. `lem land answer gift-note-in-export --round 3 merge` with no proof, or with words he typed before the stop, is refused, and nothing is merged.
   3. With his typed or replied word it merges with the review's findings filed, as today, and the pull request shows his words.
7. When Lem stops a task for the owner's decision, the stop ends only with his words given after it, and the decision keeps those words.
   1. Lem's circuit breaker 1 stopped gift-note-in-export at 11:00 and waits for the owner's decision.
   2. The session runs `lem decisions log gift-note-in-export --by owner --breaker 1 --what "the export's column" --chose "drop the column"` with no proof: Lem refuses it, and the task stays stopped.
   3. The owner types "drop the column" at 11:10; the same command with `--typed "drop the column"` ends the stop, and the decision, in the pull request's list too, shows it as the owner's with his words.
   4. With words he typed at 10:50, before the stop, it is refused.
8. The owner's yes to a task's criteria counts only when Lem asked him for it and he answered after it asked.
   1. Lem asked the owner at 12:00 to approve the criteria of gift-note-in-export.
   2. `lem criteria approve gift-note-in-export --file PLAN` with no proof is refused.
   3. He types "yes" at 12:05; the approval with `--typed "yes"` goes through.
   4. When Lem did not ask him, an approval in his name is refused whatever proof it gives, and the fix is to ask him first.
9. My No to the criteria, and my answer to any question of the task, need the same proof as my yes: with no proof Lem refuses them, and with my typed or replied word Lem records them.
10. Merges and approvals that Lem makes by its own rules need no proof of the owner's word and ask him nothing new, and a merged pull request and its merge commit say in plain words which rule merged it.
   1. The merge agent's merge, the server's merge of an approval the owner gave earlier, a merge Lem tries again after a first try whose answer from GitHub was lost, on the owner's word that stands, and the approvals Lem makes itself (after the personas' read, for a task that goes alone, and on the fast track) work as before, where the repository's settings let Lem merge.
   2. The merged pull request of such a task says, for example, "merged by Lem: the merge agent's read says merge", or "merged by Lem on the owner's approval: 'ok, merge it please', typed at 10:20 UTC".
11. In a task's session, no agent can push or merge on GitHub by itself, and Lem pushes the task's branch itself.
   1. A builder's or the lead's `git -C /repo/.lem/worktrees/gift-note-in-export push origin fix/gift-note`, `gh pr merge 412` or a `gh api` call that writes (a method `POST`, `PUT`, `PATCH` or `DELETE`, also the `POST` that `gh` takes for a REST call with a field, or a GraphQL `mutation`) is refused with a reason that names the act and says that Lem pushes and merges the task's branch itself; a read such as `gh api graphql -f query='query { viewer { login } }'` goes through.
   2. `lem land propose` still pushes the task's branch, also the commits of a repair after the review.
   3. The owner's own push from his own terminal, outside the agents of a task's session, is not checked.
12. In a task's session, no agent edits a file of the main checkout or of another task's worktree with an edit tool.
   1. The task gift-note-in-export has the worktree `/repo/.lem/worktrees/gift-note-in-export` and the task directory `/repo/.lem/state/tasks/gift-note-in-export`.
   2. An edit of `/repo/src/shop/export.py`, or of `/repo/.lem/worktrees/invoice-dates/a.py`, by Edit, Write, MultiEdit or NotebookEdit, is refused with a reason that names the file and the task's worktree.
   3. An edit of a file in its own worktree, in its own task directory, or outside the repository goes through, but for Lem's own records in the task directory: an edit of `/repo/.lem/state/tasks/gift-note-in-export/task.json`, of a `.jsonl` journal or of a `.lock` file there is refused, since only `lem` writes them.
   4. A file that a shell command writes (`sed -i`, `cat >`) is not checked, and the docs say so.
13. In a task's session, a git command that changes a repository runs only in the task's own worktree and only on the task's own branch, tag and worktree.
   1. A bare `git commit -m x` in the main checkout `/repo`, and `git -C /repo/.lem/worktrees/invoice-dates checkout main`, are refused.
   2. In the task's own worktree, `git -C /repo/.lem/worktrees/gift-note-in-export branch -D my-feature`, `branch -f main HEAD`, `tag -d v1.2` and `worktree remove /repo/.lem/worktrees/invoice-dates` are refused, since branches, tags and worktrees are shared with the main checkout.
   3. `git -C "$WT" commit -m x` is refused, since Lem cannot tell where it runs, and the refusal names the folder to write: `/repo/.lem/worktrees/gift-note-in-export`.
   4. `git -C /repo/.lem/worktrees/gift-note-in-export commit -m x`, `cd /repo/.lem/worktrees/gift-note-in-export && git commit -m x`, a bare `git commit -m x` when the shell already stands in that worktree, and `git -C /repo status` go through.
   5. `git -C /repo/.lem/worktrees/gift-note-in-export fetch origin` and `git -C /repo/.lem/worktrees/gift-note-in-export rebase origin/main`, which change only origin's copies and the task's own branch, go through.
   6. `git stash` in any form is refused, since every worktree shares one stash and a `stash pop` can take another task's changes; the refusal names a commit on the task's branch in its place.
14. A builder can never merge or decide in the owner's name, even when it gives his words as proof, and also when the guard has an error of its own; the one case it cannot cover is Claude Code's time limit of criterion 15: a builder's `lem land merge gift-note-in-export --by owner --tip 4f2a91c --typed "ok, merge it please"` is refused.
15. When nothing needs a check, the owner sees no change, and when the guard itself fails, a call that is not a builder's command in the owner's name goes through and Lem shows a warning.
   1. A Bash call in a task's session starts one hook process, as today, and a session that holds no task starts none.
   2. The reach check of a builder's call fails with an error of its own.
   3. The call runs, and the owner and the agent see a warning that the guard did not run.
   4. When Claude Code stops the hook at its time limit, no warning shows, since Claude Code ends the hook before it can answer; that is the one case where a builder's command in the owner's name is not refused, and the docs say so.
16. A hook of Lem imports only the standard library and Lem's hook package, and a check fails when one imports more.
17. The stage texts and the builder's rules tell each agent which proof a command in the owner's name takes and what the hook refuses, and each refusal says in plain words what was refused and what to do next.

## How it works

The owner's word on a command in his name:

```mermaid
flowchart TD
  A["A command acts in the owner's name"] --> B{"Run by a builder?"}
  B -->|"yes"| R1["Refused by the hook, also on its own error"]
  B -->|"no"| C{"Lem's own rule, or an approval he gave earlier?"}
  C -->|"yes"| OK["It goes on, and the pull request names the rule"]
  C -->|"no"| D{"Which proof?"}
  D -->|"none"| R2["Refused: it names his typed sentence, his reply, or a question to him"]
  D -->|"his reply"| E{"His reply in this task's thread that picks the option?"}
  E -->|"yes"| K["It goes on, and the pull request shows his words and their time"]
  E -->|"no"| R3["Refused: whose reply, which thread, which pick"]
  D -->|"his typed sentence"| F{"A session that holds a task?"}
  F -->|"yes"| G{"A whole sentence of a message he typed after Lem put it to him?"}
  F -->|"no"| H{"A whole sentence of a message he typed in this session?"}
  G -->|"yes"| K
  G -->|"no"| R4["Refused: what was searched and since when"]
  H -->|"yes"| K
  H -->|"no"| R4
```

A builder's or a lead's reach in a task's session:

```mermaid
flowchart TD
  A["An agent of a task's session calls a tool"] --> B{"Which tool?"}
  B -->|"an edit tool"| C{"A file of the main checkout or another worktree, or Lem's record in the task directory?"}
  C -->|"yes"| R1["Refused: the file and the task's worktree"]
  C -->|"no"| OK["It goes through"]
  B -->|"Bash"| D{"A git push, a gh merge or a gh write?"}
  D -->|"yes"| R2["Refused: Lem pushes and merges the branch itself"]
  D -->|"no"| E{"A git command that changes a repository?"}
  E -->|"yes"| F{"In the task's worktree, on its own branch, and no stash?"}
  F -->|"yes"| L["The load fence, as today"]
  F -->|"no, or not known"| R3["Refused: it names the worktree's folder or the safe step"]
  E -->|"no"| G{"A builder runs a command in the owner's name?"}
  G -->|"yes"| R4["Refused: only the session runs his word"]
  G -->|"no"| L
```

## Tasks

1. **The proof of his word.** One app module answers "does this proof hold for this task, since this moment": `--typed SENTENCE` read in the calling session's transcript (`CLAUDE_CODE_SESSION_ID`, as `claude_talk.own_transcript` finds it), counting only turns `claude_prompts.by_person` calls typed and leaving out Lem's own launch and brief lines; `--reply ID` read back with `Messages.thread` from the task's thread: the message ID has `author.kind == "person"`, and it sent the answer of one question block (state `sent`, `sent_reply_id` equal to ID, as `ports/plannotator_threads.py` reads it) whose pick is the option the command acts on, in a message that Lem sent for this very act. For a merge, that message is the `sent.message_id` of an `Entry` of the board's Inbox record (`addons/inbox/records.py`) of kind `merge` for the task, whose `wait.tip` is the call's tip; for the review stop, kind `stop` with `wait.stop_round` equal to the call's `--round`; for a breaker, kind `breaker`; for the criteria and a talk's question, the receipt of an ask of `Task.asks` bound to that question. A reply to another tip, round, act or task is refused, and the refusal names which. The read of the board's Inbox record is the add-on's (`src/lem/addons/inbox/`), which the command line passes to the app, since `app` imports no add-on (`[tool.importlinter]`); the quote must equal one whole sentence of the turn (split on `.`, `!`, `?` and line ends), folded for case, spaces and the end mark. The task a session holds is read from Lem's own record, never from `LEM_TASK`, which a command can clear: the task whose `sessions.jsonl` names the calling session's Claude id. A session that holds a task proves only an act on that task (another SLUG is refused, so his "merge it" in the session of gift-note-in-export merges no other open request), and only with a turn after the act's moment. A session that no task's record names is a session with no task: there a turn of his before the act counts for a merge only (criterion 5, decision 5); the review stop's answer, a breaker's decision, the criteria and a talk's answer take the act's moment in every session (criteria 6 to 9). It returns the words to keep, or a refusal with what it searched. The merge and decision records keep the words in a new optional key beside the old ones (the two-release rule). Take from the Codex candidate (tag `archive/portable-lem`, commits 1b1bba6bb, a859fae76, 81561fb7) only what fits: `cli/owner_evidence.py`, the Claude path of `app/owner/typed_word.py`, `app/criteria/owner_answer.py`, `tests/fakes/owner_turn.py`; drop `decision_words`, `belongs` and every Codex path. Serves 2, 3, 4, 5. Files: `src/lem/app/owner/` (new), `src/lem/adapters/claude_prompts.py`, `src/lem/adapters/claude_talk.py`, `src/lem/ports/plannotator_messages.py`, `src/lem/records/` (the key), `tests/unit/owner/`, `tests/fakes/`. Tests first: the cases of 3 and 4 fail on the base, where no module reads a proof.
2. **The merge and the stop's answer take the proof.** `lem land merge --by owner` and `lem land answer` take `--typed` and `--reply`, and the check runs under the merge lock before `merge_word.heard`, before any standing approval is kept (`merge_standing.kept`), and before `stop_grant`. Every `--by owner` call takes the proof but one: `--standing`, which carries out an approval on record (`merge_approval.stands` finds its `Standing`, which only a proven word wrote). A flag the caller types is no approval on record: `--via server` with `--by owner` and no `--standing` is refused (the server's own run, `board/duties/merge_run.py`, `started`, always passes `--standing` with `--by owner`), and `--checked`, his new word for a new call after his check of GitHub (`merge_word.explicit`), takes the proof as any other word. The reconcile of a kept intent that makes no new call (`app/landing/merge.py`, `locked`) needs none, since it carries out the call his proven word made. `--by merger` stays. The moment of a merge is the proposal's time or a later refusal or intent; of the stop, the stop's time. His words travel in one record of task 1's form (the source, the quoted sentence, his whole message, its time, standing or not, the message id of a reply), a new optional key on each record that carries an approval from the call to the merge, each written by the one writer that writes that record today: the `StopAnswer` that `lem land answer` writes, which `stop_grant.granted` copies into the `Standing` it gives; the `Standing` that `merge_standing.kept` writes through `merge_approval.granted`; the `MergeIntent` of the call, from the proof or from the `Standing` it carries out, also on the server's run after the session ended; the `MergeAccepted` that `reconcile_queue.accepted` makes from the intent; and the `Merged` that `reconcile.made` makes. A record of `BEFORE` has no key: an approval that stands from before this release merges as today, and its line says "merged by Lem on the owner's approval of TIME, given before Lem kept his words". After the merge, one line names who gave the word and how: the quoted sentence and his whole message (the turn or the reply that held it) with its time in UTC, marked as a standing word in a session with no task, or the rule Lem merged by. It goes into the pull request's text by `merge_notes` (the edit `merged.py` already runs after every merge) and into the squash body beside the decisions (`merge_decided.py`) whenever the merge squashes (`feature.squashes`, so a feature's one commit has it under `branch.history = "keep"` too). A rebase (`branch.history = "keep"`, no feature) lands the branch's own commits and writes no commit of Lem's (`merge_call.merging` sends no body), so the pull request's text is the one place there; the merge commit that criteria 2, 5 and 10 name is the one Lem writes. Serves 1, 2, 3, 4, 5, 6, 10. Files: `src/lem/cli/land/merge.py`, `src/lem/cli/land/answer.py`, `src/lem/app/landing/merge.py`, `src/lem/app/landing/stop_answer.py`, `src/lem/model/landing/merge_standing.py`, `src/lem/app/landing/merge_notes.py`, `src/lem/model/landing/merge_decided.py`, `src/lem/records/landing/merge.py`, `src/lem/records/landing/propose.py`, `src/lem/model/landing/merge_approval.py`, `src/lem/model/landing/stop_grant.py`, `src/lem/model/landing/reconcile_queue.py`, `src/lem/model/landing/reconcile.py`, `tests/unit/landing/`, `tests/journeys/landing/test_review_stop.py`, `tests/unit/cli/tree.json`. Tests first: criterion 1's case passes `--by owner` with no proof on the base, so it fails there.
3. **The owner's decisions and his criteria take the proof.** `lem decisions log --by owner` (with `--breaker`, the moment is the breaker's; with `--reply`, `--chose` must be the label he picked, one of the options of the breaker's stored question, `model/task/breaker_question.py`, so his pick and the decision are one; a pick of Help names no choice and ends no hold, and the decision of the talk that follows takes his typed proof; with `--typed`, Lem does not read whether his sentence means `--chose`, as for a merge (criterion 2.6, decision 15): the decision keeps his whole message beside `--chose`, and the pull request's list of decisions shows both, where a wrong pairing is plain to see), `lem criteria approve` by the owner (the criteria must wait for his yes, `waits.hold_of`; the moment is the `asked` of the newest ask bound to that wait, `Ask.criteria.question` equal to the wait's question id, and the hold's `since` only when no ask was put, as for a line the session put in the terminal; the digest the approval writes is that ask's `criteria.shown`, else today's `--shown`; a Yes typed between the hold and the ask is refused, and its refusal names the ask's time), `lem criteria change` and `lem ask took --typed` take `--typed` and `--reply`. `--read`, `--alone`, `--small` stay. A page's answer is proof only when Lem read it in its own process: `lem ask page` reads the end of the page it ran and takes it there (`page.py` calls `took_page.took`), so that path stays as it is. The form `lem ask took SLUG --ask ID --page N --end FILE` takes the decision from a file the caller names, and no stage or harness text runs it (a grep of `skills/` and `agents/` on 2026-12-11 finds no caller); it is refused for any answer of the owner's, with the fix `lem ask page SLUG ID`, and its test shows that a file that says Yes approves nothing. Serves 7, 8, 9, 10. Files: `src/lem/cli/decisions/log.py`, `src/lem/model/decisions/log.py`, `src/lem/cli/criteria/approve.py`, `src/lem/model/criteria/approve.py`, `src/lem/cli/criteria/change.py`, `src/lem/cli/ask/took.py`, `tests/unit/decisions/`, `tests/unit/criteria/`, `tests/journeys/landing/test_review.py`, `tests/unit/cli/tree.json`. Tests first.
4. **The reach hook.** The PreToolUse entry of `hooks/hooks.json` matches `Bash|Edit|Write|MultiEdit|NotebookEdit` and runs one selector, which runs the load fence and the reach rule in one process; `hooks/run` still starts no Python outside a task's session. The reach rule (standard library only) reads `tool_name`, `tool_input`, `cwd` and `agent_type`, finds the main checkout from the session's project, `CLAUDE_PROJECT_DIR` (the folder `lem session open` started the session in, the same for its builders), and from the event's `cwd` only when that is not set, the reverse of `where.checkout_here`'s order (so a Bash call from `/tmp` that names the main checkout with `git -C` still has a known worktree to compare with); the task's worktree as `MAIN/.lem/worktrees/$LEM_TASK` and its task directory as `MAIN/.lem/state/tasks/$LEM_TASK`, and denies a push, an edit outside, an edit of Lem's records in the task directory (`task.json`, a `.jsonl` or a `.lock` file), a git change whose place is not the worktree or cannot be told, a git change of a branch, a tag or a worktree that is not the task's own wherever it runs (`branch -d/-D/-f/-m/-M`, `tag`, `update-ref`, `worktree add/remove/move/prune`, `checkout -B` or `switch -C` of another branch; the hook reads the task's branch, `branch` of the task's record, from `MAIN/.lem/state/tasks/$LEM_TASK/task.json` with the standard library, since a hook runs no `lem` command), a `gh pr merge` and a `gh api` call that writes, any `git stash`, and, for `agent_type` `lem:lem-builder` or `lem-builder`, a command in the owner's name. A `git fetch` and a change of the task's own branch in its worktree pass; the place of a bare git command is the hook input's `cwd`. The refusal of a builder's command in the owner's name runs first and fails closed (criterion 14, decision 19). `hooks/run` reads the event once into a shell variable and gives that copy to the app on standard input, so the wrapper still holds the event when the app fails. For the PreToolUse selector the app always prints one JSON answer, `{}` when it lets the call through, so an empty output is a fault and never a pass. The app answers its own faults: an exception after it read the event, and a plugin and app of two versions (`main.run` returns no answer for `behind` today; for this selector it answers). `hooks/run` answers the rest: no app found, an exit that is not 0, or an output that is not one JSON object. In each fault case the answer is the same: the plain text match refuses a call whose event names a builder's `agent_type` (`lem:lem-builder` or `lem-builder`, with any JSON spacing) and one of `lem land merge`, `lem land answer`, `lem decisions log`, `lem criteria approve`, `lem criteria change` or `lem ask took` with `--by owner`, `--typed` or `--reply`; every other call goes through with a warning, `systemMessage` for the person and `additionalContext` for the agent (decision 10). The match cannot tell a command from a quote of it, so on a fault it also refuses a builder's `git commit -m` whose message quotes such a command; its reason says that the guard failed and names `git commit -F FILE`. That costs a retry only on a fault of the guard. Bring back `tests/unit/core/test_hooks_imports.py` from 2b0b24b0c, which `pyproject.toml` names. Before the code, run one probe with a real `claude -p` and a subagent that logs its PreToolUse input on this machine, and write in the report whether `agent_type` arrives and its value. Serves 11, 12, 13, 14, 15, 16. Files: `hooks/hooks.json`, `hooks/run`, `src/lem/hooks/` (a new `reach.py`, `main.py`, `load_fence.py`), `tests/unit/hooks/`, `tests/unit/core/test_hooks_imports.py`. Tests first: the rule is a function of the hook's input.
5. **The texts.** The stage texts and harness files that run these commands name the proof: `skills/lem/stages/land-owner.md`, `land.md`, `breaker.md`, `interview.md`, `correct.md`, `skills/lem/prompts/lead.md` (rule 5), `skills/lem/harness/claude-code/ask-owner.md`; `agents/lem-builder.md` says what the hook refuses; the docs page that tells the merge and the plugin's hooks (the writer finds it under `docs/`). Serves 17.

## Decisions of the plan

The decisions 4 to 21 of `lem decisions list owner-word-and-builder-reach-held-in-code` hold the design; eight reads of the criteria by three personas changed it at decisions 12, 13, 14, 16, 17, 18 and 19, and change 21 fixed the words of criterion 14 after the freeze. The first five set: the two proofs and the quote kept, the time rule and the session with no task, the hook and no compare, the commands in scope, and whom the rules hold. The personas' read changed three of them: decision 9 (an edit outside the repository goes through, by the dialectic), decision 10 (a fault of the hook shows a warning, by the dialectic, in place of decision 8's silent pass) and decision 11 (the merged pull request and its commit show his words or Lem's rule, the lead's pick when the experts split). The other flags were rewrites that keep each rule, taken. Each assumes:

- The plugin's PreToolUse hook runs inside a subagent and gets `agent_type` (Claude Code's hooks reference, read 2026-12-11 through the guide agent); task 4's probe checks it on this machine before code rests on it.
- A subagent's shell carries its session's `CLAUDE_CODE_SESSION_ID` (a probe on 2026-12-11 printed the parent's id in a subagent), so the transcript check cannot tell a builder from its session and the hook must.
- Text typed into a session with `agtermctl session type` reads as typed (`claude_prompts.py`, facts.md part 2); lem-coord speaks for him by his word of 2026-12-08, so its typed words count.

## Not verified

- An agent that writes a false transcript, sets another session's id, or edits a file of the main checkout from Bash by a redirect or `sed -i`: the record keeps his quoted words where he reads them, and no hook parses a shell's file writes.
- Whether a hook's deny holds in every permission mode: the docs say PreToolUse runs before every tool call and do not say it for `bypassPermissions`.
- The Codex driver's own transcript: out of scope (decision 2).

## Where it meets other work

The feature branch `feature/new-suite-from-the-merged-list` has `tests/journeys/landing/test_merge_line.py` and `tests/unit/landing/test_merge_calls.py`, which run a merge in the owner's name with no proof; whichever lands second takes the rebase. The suite parts `suite-criteria-and-decisions` and `suite-hooks-and-load-fence` (queued) write tests of the same commands and of the load fence.
