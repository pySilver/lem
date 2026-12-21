# A decision in doubt: the ladder

Read by a lead or a plan talk's defender at a decision in doubt, and at a criterion the personas
flagged in an autonomous task, by its session in the shape and by its lead in a plan ("A flagged
criterion without him", below). A decision is
in doubt when it changes a criterion or a direction, or when its options each cost a person
something and nothing you read answers it. Every other decision is yours: decide it from the
code, the settings and the rulings, log it with `--by lead` and `--undo`, and go on.

A decision in doubt climbs, one level at a time, and a level runs only when the one before left
it open. It always ends in a pick, which is taken at once: nothing of a build waits for him. A count decides each level, not a model, and you apply it, since you read the code: the
owner's "Next level follows if no clear consensus reached" (2026-11-18). Each log below is

```bash
lem --repo WORKTREE decisions log SLUG --what TEXT --chose OPTION --why TEXT --by LEVEL --option TEXT --option TEXT [--level NAME=ANSWER ...] [--case STEPS --case-was reproduced|derived --cause TEXT] [--chart FILE]
```

with each option, and a `--level` for each level that ran with what it answered, so that the
record shows later which level changes picks and which never does. The experts' log is level
4's: `--experts FOLDER` in place of `--what` and the `--option`s. In the shape, run these
commands from the main checkout without `--repo WORKTREE`.

0. **The gate.** The `lem-gate` skill (`load-skill`) asks its judge. It settles the decision when
   a ruling of the owner's answers it (a bullet of the rulings list, `lem path rulings`,
   or a line of the project's agent document), when a test or a rule answers it, or when a wrong
   pick is cheap to reverse and nobody would notice it meanwhile: `--by gate`, with the cite in
   `--why`, for a ruling the list, the group's heading and the bullet's bold sentence ("docs/rulings.md,
   Invoices: A refund never makes an invoice negative."). `held` goes on.
1. **You** write the options, each as what a person would see and what it costs, your pick, and
   the facts it rests on, each with its file and line.

   Before you write your pick, name the contradiction: what the choice makes better and what it
   makes worse (a stop after each plan: the owner reads each design, so the quality gets better
   and his attention gets worse). Look once for a way that keeps both, by a separation in time
   (one side now, the other later), in place (one side in one part, the other in another) or by
   condition (one side only when a case you can state holds). A way you find is a third option,
   with its own cost beside it as the others have; when it adds a mechanism, it names the four
   things of the plan talk (`stages/talk.md`, "An addition names four things or is refused"):
   the failure it prevents, the input that produces that failure, whether that input is
   realistic here, and what breaks without it. When you find none, your options stay the ones
   you had. The look is yours alone: it starts no agent, waits for nothing and asks the owner
   nothing.
2. **The personas.** The persona panel (`lem-panel`, `load-skill`), "In the ladder", with the
   personas the decision concerns. Each persona's answer in one model family is one vote. Two
   votes or more, all for your pick: settled, `--by personas` with a `--vote "PERSONA,
   FAMILY=OPTION"` for each; the script refuses fewer, or one for another option. An answer with
   no clear pick, or one you cannot read, blocks the stop: ask that persona once more, and when
   it still has none, the level is open. Never drop an answer.
3. **The dialectic**, when the personas split or one blocked: the `lem-dialectic` skill, "In the
   ladder", two read-only agents of yours (`fan-out`), one for the option with the most votes and one
   against it. The one against ends with `no break`, or names each break with its file and line.
   Open each cite yourself. No break you can confirm: settled, `--by dialectic`. A confirmed break
   is a fact, and it goes to the experts with the question.
4. **The experts.** The `lem-ask-expert` skill with the question in words (`lem --repo WORKTREE
   experts brief --task SLUG --question TEXT --context TEXT --option TEXT ...`, with each confirmed
   break in the context, so that the question's folder is in the task's own folder), then `record
   --folder FOLDER --expert NAME --agent AGENT --task SLUG` for each answer, which prints whether
   they agree.
   Both for one option: settled, `lem decisions log SLUG --by experts --experts FOLDER --chose
   OPTION --why TEXT`, with no `--what` and no `--option`: the log takes the question and the
   options from the experts' record, keeps each answer with the model family of the agent that
   gave it, and refuses a `--chose` that is not the option every expert picked, exactly as the
   brief gave it. One brief feeds one decision: a second decision briefs the experts again. On a machine with
   one of their agents (no Codex), one expert answers alone, and its pick settles the same way,
   which the record and the pull request name as one expert. Two seats of one lab in
   `seats.experts` are experts of one family, logged the same way. Experts that split settle
   nothing: the next level.
5. **Else your pick stands**: `--by lead --unsettled`.

## The end

- **The log is the end**, and the work goes on. An answer whose agent was not its seat's counts
  for no family, so answers of no known family settle nothing.
- **The story.** A decision that the dialectic, the experts or no level settled is important, and
  carries its story (`prompts/writing.md`) in `--case`, `--case-was` and `--cause`; the log refuses
  one without. Its chart, when it branches, is a file you write and name with `--chart FILE`. Each
  `--option` is "LABEL: what the person sees after it".
- **The breaker, not a pick**: when the pick is a step that a later "no" cannot reverse, or no
  option keeps the rule of an approved criterion, log nothing and trip the breaker
  (`stages/breaker.md`), with what each level said in its document.

A question the plan talk left open, and a design choice of it, climb the same way.

## A flagged criterion without him

In an autonomous task (`autonomous` is true in `lem task show SLUG`: the key `--auto` or the
night opened it), a criterion a persona's read called unexpected, confusing or wrong, or one on
which the two families split, is settled here, with no question to him: in the shape
(`stages/interview.md`, "Without him", step 4, and `stages/fast.md`, step 1) and in a lead's plan
(`stages/plan-criteria.md`). The caller names FILE, the files that hold its criteria, and TAKER:
`--by lead` for a lead, `--by lem` otherwise, the two roles of "The split" of `stages/feature.md`.
No `criteria.md` waits for his first yes, and `lem criteria rewrite` reads only that file: it is
not yours here. Nothing waits for him either: the pull request is not green in any case, since he
did not approve the criteria.

1. **A repeat keeps its decision.** A flag is a repeat when a decision of `lem decisions list
   SLUG` names that criterion's sentence, as the original in its `--what` or as the new sentence
   it took (its `--chose`, or the experts' `--why`), whatever number the criterion has now: a
   fast-track task that grows numbers its criteria again (`stages/fast.md`, step 3). A repeat, of
   a decision that left it unsettled too, logs nothing, and its sentence stays as that decision
   left it. Every other flag is new, also one on a later read.
2. **A rewrite that keeps its rule**, which a persona gives for a new flag, you take yourself, by
   the ruling and with no level of the ladder: write the new sentence into FILE, and log it with
   TAKER and `--why 'PATH, HEADING: When the personas flag a criterion and give a rewrite that
   keeps its rule, the rewrite is taken.'`, PATH being `paths.rulings` of `lem settings show` and
   HEADING the heading over the rule there, or `--why 'stages/interview.md, step 6: ...'` when
   that file does not hold it.
3. **Each other new flag climbs** as a decision in doubt whose personas split: from the
   dialectic, level 3, and to the experts, level 4, when the dialectic finds a break. Its options
   are `kept as written: the criterion keeps its original sentence` and one for each distinct
   sentence a flagging persona wants: its rewrite, or, when it gave none, one sentence you write
   of the criterion as that persona expected it. A persona of the read answers a criterion and
   votes on no option (`lem-panel`, "Criteria read"), so count one vote for each persona that
   answered criterion N, for the option it wants, as "In the ladder" of `lem-panel` counts: one
   that did not flag it votes for "kept as written", one that flagged it for its own sentence,
   never for another persona's. The dialectic tests the option with the most votes, and on a tie
   your own pick of level 1. Write the criterion into FILE as the level that settled it picked.
4. **The one decision** of a new flag gives its number and its original sentence, whole and word
   for word: `--what 'criterion N, which read "ORIGINAL", now reads' --chose 'NEW'` for a sentence
   that changed, `--what 'criterion N, which read "ORIGINAL"' --chose 'kept as written: the
   criterion keeps its original sentence'` for one that stayed, and each option of step 3 as an
   `--option`, so that the board finds the pick among them. The take of step 2 has the same
   `--what` and the two options of its one sentence. The dialectic logs `--by dialectic --level
   'personas=WHAT THEY SAID'`. The experts' log, level 4's, takes its `--what` and options from
   their brief, so ask them `criterion N, which read "ORIGINAL"`, with ORIGINAL and each sentence
   of step 3 whole in `--context` beside each confirmed break, and with one short line for each
   option, since an expert's saved pick is one line: `kept as written: the criterion keeps its
   original sentence` and `changed: the criterion reads the new sentence instead`, or, for two
   sentences, a `changed:` line for each that names whose it is (`changed: the criterion reads the
   developer's sentence instead`). Their log takes the option they picked as `--chose`, word for
   word, and for a change gives NEW in `--why 'Criterion N now reads "NEW" because
   REASON.'`; FILE takes NEW. When no level settles it, it stays as written: `--by lead
   --unsettled`, for every TAKER, since the log takes `--unsettled` only with `--by lead`, with the
   brief's question as `--what`, its options as the `--option`s and `--chose 'kept as written: the
   criterion keeps its original sentence'`. The dialectic's, the experts' and the unsettled
   decision each carry their story ("The end").
   Single quotes keep a code mark and let Lem's hook read the line; an apostrophe inside is `'\''`.
   In a `--why` and a `--level` answer, put no period after a quoted sentence: one that ends with
   a period would show as `"... resume.".`. End the `--why` with a word and a period, and each
   `--level` answer with a word alone, never with a quote: the pull request's line puts `Each
   level:` after the `--why`, and a period after the last answer.
5. **The read again.** Each new flag of a read gets its decision before anything else. When one
   of them changed a sentence, run the read again on the whole set, with its record, and take
   this part again from step 1, in a night's task too; in a task the key opened, `lem criteria
   approve --alone` approves only the criteria whose digest the newest read recorded. A read
   whose new flags changed no sentence, or that has no new flag, ends the reads, and the caller
   freezes the criteria it read. A sentence changes only at its one decision, so N criteria take
   N + 1 answered reads at most; a read that nobody answered runs once more, as the caller says,
   and is not in that count.
