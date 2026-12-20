# Show the criteria as they stand now

careful: yes. The change touches how the Criteria overview and the pull request read the same changes of the criteria, and which grilling the owner's criteria page and the pull request show: a wrong rule here reaches "A pull request says green when it should not" and "a decision taken for him is missing from the pull request he reads".

## Acceptance criteria

Size: full, because three defects in two places (the grilling's marks, and the Criteria overview) each need a replay and a rule shared with the pull request.

1. After a task moves from the fast track to the standard track, the check against the code of its new criteria stays current while those criteria wait for the owner's yes and after he approves the same text and load: `lem criteria grilled`, the criteria page and the pull request show its obstacles, with no note that they belong to the criteria before the change.
   1. Task T starts on the fast track with one criterion, which Lem approves (approval 1), and moves to the standard track.
   2. The check against the code reads its 3 new criteria and their load, and finds 2 obstacles.
   3. While the 3 criteria wait for the owner's yes, `lem criteria grilled T` gives the 2 obstacles with no note "These obstacles are of the criteria before the change: nobody grilled the new text.", and the criteria page takes the Code check line and the 2 obstacle cards.
   4. He approves the same 3 criteria with the same load (approval 2). The pull request shows the 2 obstacles with no such note.
2. When the text or the load part of the criteria that wait for the owner's yes, or that he approved, differs from what the check against the code read, Lem still says that its obstacles belong to the criteria before the change, and the criteria page shows Lem's own line `Code check: none of this text (the criteria changed after it)` and no obstacle card: one more word of his in criterion 1 gives that note, and so does a changed load part with the same text. A persona's rewrite that Lem took since the check is no change of the text.
3. After the owner says No to a change of a criterion that his help on a breaker (a stop of the build that asks his help) made, the Criteria overview names the answer that waits for him next, Lem's question of what the criterion should say instead, and no longer his Yes or No on the change he refused.
   1. The build stops on breaker 1, and his help changes criterion 2. Lem asks his Yes or No on the new text.
   2. The overview says "Your Yes or No on criterion 2 waits".
   3. He answers No. Lem puts criterion 2 back, and asks what it should say instead.
   4. The overview says that this question waits, and not "Your Yes or No on criterion 2 waits".
   5. He answers with new words. Lem records them as a new change of criterion 2 and asks his Yes or No on it, and the overview says that this Yes or No waits.
4. The Criteria overview says "the pull request is not green for it" of a change of a criterion exactly when the pull request's own green names that change: a change his Yes confirmed, a change he refused with his No together with the change back that Lem recorded, and a change that a later approval of his took over get no such line; a change by an agent, and a change of his whose Yes or No still waits or whose question Lem withdrew with no answer of his, keep it. Lem's question after his No, of what the criterion should say, is no wait of his Yes or No.
   1. The agent changes criterion 3 during the build: the overview and the pull request both say not green for it.
   2. His help on breaker 1 changes criterion 2, and he answers Yes: neither says not green for it.
   3. His help on breaker 2 changes criterion 4, and he answers No: Lem records criterion 4 back and asks what it should say; while that question waits, neither says not green for the change or for its change back.
5. The three backlog items of the ask are gone from the branch once their defects are fixed and checked.

## How it works

```mermaid
flowchart TD
  A["A criterion changed during the build"] --> B{"Who changed it?"}
  B -->|"an agent"| N["Not green for it, on the overview and in the pull request"]
  B -->|"his help on a breaker"| C{"His answer to the Yes or No"}
  C -->|"waits or withdrawn"| N
  C -->|"Yes"| G["No line: the change is his"]
  C -->|"No"| D["The change goes back: no line"]
  D --> Q["The overview says: Lem's question of what it should say waits"]
  Q -->|"he answers with new words"| E["A new change: his Yes or No on it waits"]
```

## Rules and their places

- **A grilling holds the criteria it read while the text and the load it read are the ones shown; a move between tracks changes neither.** Search: `grill_lines.told`, `approved_marks`, `rewrites.grilled`, `grilling.holds`, "before the change", `BEFORE`, `load` of an approval and of a grilling. Places: `src/lem/model/criteria/grill_lines.py` (`told`, `approved_marks`), its readers `src/lem/app/criteria/grilled.py`, `src/lem/app/criteria/grilled_words.py`, `src/lem/app/landing/pr_tests.py`, `src/lem/app/criteria/grilled.py` (`marks_now`), and the second comparison of the criteria page, `src/lem/app/asks/criteria_parts.py` (`grilled_of`), which gives the Code check line or `Code check: none of this text` and lets the obstacle cards through or refuses them (`src/lem/model/asks/verdict_needs.py`). Task 1 owns each.
- **The overview flags a change as not green by the one rule the pull request's green uses.** Search: `change_flags`, `green.changed`, `taken_over_by`, `taken_over`, `owners_change`, `backs_of`, `unconfirmed`. Places: `src/lem/board/views/criteria/flags.py` (`change_flags`, used by `flags_of` and by `glance.kept_of`), `src/lem/model/landing/green.py` (`changed`, which stays the rule). Task 2 owns each.
- **The Yes or No on a change waits only while an ask of that Yes or No is open; Lem's question after his No is a wait of its own.** Search: `change_answer.waits`, `answer_waits`, `waits_of`, `change_follow.drafted`, `asks_of`, `asked_change.changeable`, `made.waiting`. Places: `src/lem/board/views/criteria/glance.py` (`answer_waits`, `waits_of`), `src/lem/model/asks/change_answer.py` (`waits`, `unconfirmed`, `asks_of`). Task 2 owns each. `green.changed_words` and `asked_change.changeable` read `waits` too: their behavior after his No stays as it is today unless the builder shows that it is the same defect, and says so in its report.

## Tasks

1. **The grilling stays current across a move between tracks** (criteria 1, 2, 5 for the first item). Replay, in a throwaway repository and a throwaway task, the move from the fast track to the standard track before the second approval, as the task `retro-waits-for-owner-reply` ran it on 2026-12-18 (approval 2, digest 25af61270f40), and confirm the cause the experts found (decision 3): while the new criteria wait for approval 2, `marks_now` takes the newest approval's marks, approval 1 of the fast track, in place of the waiting criteria of `criteria.md`; the load is the item's own guess, which the replay confirms or refutes. Fix the cause where it is, so that only a true change of the text or of the load part gives the line `BEFORE`, `Code check: none of this text` and the refusal of the page's obstacle cards, and a persona's taken rewrite stays no change. Remove `docs/backlog/after-a-move-to-the-standard-track-the-grilling-of-the-approved-text-is-called-the-grilling-of-the-criteria-before-the-change.md`. Files expected: `src/lem/app/criteria/grilled.py`, maybe `src/lem/model/criteria/grill_lines.py`. Tests after: the cause decides where the test belongs.
2. **The Criteria overview reads the changes as the pull request does** (criteria 3, 4, 5 for the other two items). `change_flags` flags only the changes `green.changed` counts, by one shared rule and not a copy (both records of a reversed change, a change a later approval took over, one flag for each change). The verdict's wait after his No names Lem's question of what the criterion should say, his Yes or No waits only while an ask of that Yes or No is open, and Lem's question after his No, which carries the change's id (`change_follow.drafted`), is no such ask. After his answer to that question, the new change's own Yes or No waits again. Check each of the four ends with throwaway records: his first No, Lem's follow question, his Yes that confirms, his No that reverses. Remove `docs/backlog/after-the-owner-s-no-on-a-changed-criterion-the-criteria-overview-still-says.md` and `docs/backlog/the-criteria-overview-says-the-pull-request-is-not-green-for-a-change-the-owner.md`. Files expected: `src/lem/board/views/criteria/glance.py`, `src/lem/board/views/criteria/flags.py`, maybe `src/lem/model/asks/change_answer.py`. Tests first: the four ends are fixed inputs, and a red case tells the builder what to make.

## Decisions of the plan

- The overview takes green's rule and does not keep its own, because the ask says the overview must match the pull request's check, and two copies of one rule are what drifted here.
- Green's own reasons stay as they are: no item says the pull request is wrong, so the overview moves to it, not the other way.
- No documentation task: the guides describe what the overview shows in words that stay true (the polish pass checks it).

## What it will not verify

- The live pages in the branches `fix/reply-proof` and `fix/later-review`: the maintainers check this result with them at integration.
