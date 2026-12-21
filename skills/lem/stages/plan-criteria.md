# plan-criteria

Read this part when you are a task's lead and `lem criteria approved SLUG` gives no approved
criteria (step 1 of `stages/plan.md`); after it, take the next bullet of step 1 there.

- with no approved criteria (the standard track from a complete request), write them.
  A criterion is one business rule of the request in plain language with one concrete example,
  with real names and values: what a person of the project would see, never how the code does
  it, and a case or a chart where `prompts/writing.md`, "In the acceptance criteria", asks for
  one. Take them from the outcome and the "done when" of `task.md`, now that you have read the
  code. A rule you cannot write without guessing what the owner wants is not yours to guess:
  the criteria wait for him, as for a doubt of the personas below, with the criterion as you
  would guess it and each other reading beside it as a proposal. The first line of the section
  `## Acceptance criteria` is `Size: full`, with the reason after `because`, also for a plan of one criterion: a plan
  never puts a task on the fast track, and `lem criteria record` and the landing refuse a plan
  that says `Size: small`. When the code shows you that the change is one plain change with
  nothing careful, still write the plan, and say in the report that the fast track would have
  fit, for Lem's next call of a track.
  A large request (two or more outcomes, each one pull request a reviewer reads in one
  sitting) gets its criteria in groups, as "The criteria in groups" of `stages/feature.md`
  says, so that the page that waits for his yes opens with Lem's proposal. Write them with
  their headings into `criteria.md` in the task directory, with no test line;
- then the personas read the criteria you wrote. Here the read always runs, as the only
  approval of this path: its skip, when each criterion names only the developer, belongs to an
  interview (`stages/interview.md`, step 5), and the landing refuses one that comes after a
  lead started. The read is the persona panel's "Reading acceptance criteria" mode
  (`load-skill`), run while you write the rest of the plan. One family answers, the session's
  own (`stages/interview.md`, step 5): the panel's own persona agents, started the way the `lem-panel` skill starts a
  persona, never as a builder. Log its start as it starts,
  `lem --repo WORKTREE criteria read SLUG start --by lead`. Write the read the landing reads,
  in the form `stages/interview.md` gives (step 5), with `--by lead`, your one family, and the
  `digest` field of what `lem --repo WORKTREE criteria digest SLUG` prints for the plan's
  criteria. A persona agent that did not answer is named in a `--silent` with why. A read in
  which nobody answered is written down too, in the form `stages/interview.md` gives for it,
  and started once more; after a second one in a row, freeze the criteria as below, write the
  state line `the criteria were not read: nobody answered twice`, and build: the pull request
  is not green for it.
  Nobody confused, and your brief says `request by: someone else`: the criteria wait for his
  yes all the same, since nobody at the terminal read that request; stop as for a doubt,
  below, with the line `the criteria wait for the owner` and `nobody confused` beside it. In an
  autonomous task, as below, nothing waits: freeze them with
  `lem --repo WORKTREE criteria approve SLUG --file PLAN --alone`, and build.
  Nobody confused otherwise: freeze the criteria they read,
  `lem --repo WORKTREE criteria approve SLUG --read`, which takes the plan's criteria and
  refuses any other text than the one the read names. It freezes the task's first contract
  only, and is refused once the task has any approval: from then on a criterion the build
  changes has its record, and the track is his to change. It is never his yes. The build starts
  with no wait, and your next state block says `nobody confused, read by N personas, one model family`,
  where he sees it and can stop the task. The landing refuses a task on the standard track with
  no such event.
  A doubt: the first line of code waits. Write `report.md` with the criteria and the answers
  that flagged them on top, quoted, and the line `the criteria wait for the owner`; write the
  criteria into `criteria.md` in the task directory too, the plan's section with no test line,
  and the panel's `criteria-read.md` beside it. Move to `shaping`, then repeat the task's read
  with `--track full --then lead --wait criteria` to record the hold. Write the cards file and
  put them to him here, by steps 6 and 7 of `stages/interview.md`. A change of his there is no
  yes, and you stay the task's lead meanwhile. After his yes, move back to `building`. The
  plan's section takes the approved criteria word for word, as the first bullet of step 1 of
  `stages/plan.md` says of criteria approved at an interview, before `lem criteria record`, and
  you build on. Leave a flagged criterion as you wrote it, but for a persona's rewrite that keeps
  its rule (step 6 of `stages/interview.md`): what you would change goes beside it, as a
  proposal, and he decides.
  An autonomous task (`autonomous` is true in `lem --repo WORKTREE task show SLUG`: the key
  `--auto` or the night opened it) waits for nothing of this, a request somebody else wrote
  among it. No `criteria.md` waits for his first yes, and `lem criteria rewrite` reads only that
  file: it is not yours here. A flagged criterion for which a persona gives a rewrite that keeps
  its rule, you take yourself, by the ruling and with no level of the ladder: write the new
  sentence where the paragraph before put the criteria, the plan's section and, for criteria in
  groups, `criteria.md` in the task directory too, which "The split" of `stages/feature.md`
  reads after the freeze. Each other flagged criterion is a decision in doubt whose personas
  split: it climbs `stages/ladder.md` from the dialectic, level 3, and you write it as the level
  that settled it picked, into the same files. Each flagged criterion gets one decision, and one
  only, which gives its number and its original sentence, whole and word for word:
  `--what 'criterion N, which read "ORIGINAL", now reads' --chose 'NEW'` for a sentence that
  changed, `--what 'criterion N, which read "ORIGINAL"' --chose 'kept as written: the plan keeps
  the original sentence'` for one that stays, with the options `--option 'kept as written: the
  plan keeps the original sentence'` and `--option` the persona's sentence, which is what the
  plan reads after it, so that the board finds the pick among them. For a criterion that climbs
  the ladder, that sentence is the persona's rewrite, or, when the persona gave none, one
  sentence you write of the criterion as the persona expected it. Single
  quotes keep a code mark and let Lem's hook read the line; an apostrophe inside is `'\''`. Your
  take is `--by lead --why 'PATH, HEADING: When the personas flag a criterion and give a rewrite
  that keeps its rule, the rewrite is taken.'`, PATH being `paths.rulings` of `lem settings show`
  and HEADING the heading over the rule there, or `--why 'stages/interview.md, step 6: ...'`
  when that file does not hold it. A level logs with that level, as "A flagged criterion without
  him" of `stages/ladder.md` says, but with this `--what` and these options in place of its
  `--what "criterion N"` and its options. The experts' log, level 4's, takes its `--what` and
  options from their brief, so ask them `criterion N, which read "ORIGINAL"`, with ORIGINAL and
  NEW, that second sentence, both whole in `--context` beside each confirmed break, and the
  options `kept as written: the plan keeps the original sentence` and `changed: the plan reads
  the new sentence instead`. Their log takes the option they picked as `--chose`, word for word,
  and for a change gives NEW in `--why 'Criterion N now reads "NEW". REASON'`; the files take
  NEW. In a task off the night's path (the key opened it), when a pick or your take changed the
  text of a criterion, run the read again on the changed text and write its record before the
  freeze: `--alone` approves only the criteria whose digest the newest read recorded. A
  criterion that this read flags and that neither your take nor the ladder has settled yet takes
  the same two paths, a rewrite that keeps its rule first; one they settled keeps its pick. Then
  freeze the criteria with `lem --repo WORKTREE criteria approve SLUG --file PLAN --alone`, and
  build. The pull request is not green for it.
