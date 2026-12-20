# A miss of `lem session talk` shows the owner's first words with their quotation marks

careful: no. The change touches only the refusal of `lem session talk` when no owner turn starts
with the words given; it writes no record, runs no check, merges and pushes nothing, and keeps
the exact match, so no topic of `flow.topics` is in reach.

## Acceptance criteria

Size: full, because an autonomous task takes the standard track; the code shows one plain change, and the fast track would have fit.

1. When `--from` finds no turn of the owner only because the shell removed his quotation marks, Lem copies nothing and refuses with `talk-from`, and the fix shows the first words of the newest such turn exactly as he typed them, with their quotation marks, apostrophes and punctuation, quoted so that the shell passes them unchanged, for the session to run again.
   1. The owner typed `"Repair" the stop, then land it` in a task's session.
   2. The session runs `lem session talk demo-task --from "Repair the stop"`, and the shell passes `Repair the stop`.
   3. Lem copies nothing and refuses with `talk-from`: no turn of the owner starts with `Repair the stop`.
   4. The refusal's fix names `--from '"Repair" the stop,'`: as many of his words as the session gave, as he typed them, so the comma after `stop` stays.
   5. For a turn `"Don't" stop`, the fix names `--from '"Don'"'"'t" stop'`, the shell's form of those same words with the apostrophe kept.
   - no test: loud: `lem session talk` refuses with `talk-from` before and after the change, and only the fix's words for a person change; a fix that names no words, or wrong ones, shows in that refusal, and the talk is copied by no path the change adds, so no topic is in reach
2. The retry with the words the refusal shows copies the talk from that turn, and a turn still matches only when it begins with exactly the words given.
   1. The transcript holds an older owner turn `Repair the old check` and the newer turn `"Repair" the stop, then land it`.
   2. `--from '"Repair" the stop,'` copies from the newer turn.
   3. `--from 'Repair the'` copies from the older turn: the newer turn begins with a quotation mark, so it does not match.
   - no test: the change keeps the match: `starts`, `owner_turns` and the paths of `from_start` and `leaving` that find a turn are as on the base, so each lookup takes the base's turn; a retry with words that miss is loud, a second `talk-from` refusal
3. `--leave`, which names a later turn of the owner on another topic to leave out of the copy, gets the same fix: when it finds no turn of the owner only because the shell removed his quotation marks, Lem copies nothing and refuses with `talk-leave`, and the fix shows `--leave` with that turn's own first words, quotation marks intact, quoted so that the shell passes them unchanged.
   1. The copy runs from the owner's turn `Add a gift note`, and a later turn of his reads `"Lunch" is at noon`.
   2. The session runs `--leave "Lunch is at noon"`, and the shell passes `Lunch is at noon`.
   3. Lem copies nothing and refuses with `talk-leave`.
   4. The refusal's fix names `--leave '"Lunch" is at noon'`.
   - no test: loud: `lem session talk` refuses with `talk-leave` before and after the change, and only the fix's words for a person change; no path the change adds copies or leaves out a turn, so no topic is in reach

## How it works

```mermaid
flowchart TD
  A["The session runs lem session talk with --from WORDS"] --> B{"An owner turn starts with WORDS, exactly?"}
  B -->|"yes"| C["The copy runs from the newest such turn"]
  B -->|"no"| D{"An owner turn starts with WORDS once quotation marks are left out of both?"}
  D -->|"yes"| E["Refused: the fix shows --from with that turn's exact first words, quoted for the shell"]
  D -->|"no"| F["Refused as today: give his first words as he typed them"]
  E --> G["The session runs the command again with those words"]
  G --> C
```

## Tasks

1. **The refusal shows the exact first words** (criteria 1, 2 and 3; tests after: no criterion
   takes a test by rule 2 of "The rules of a test", since the miss is a refusal and the match does
   not change, and the tester's run 2 writes their lines). Files: `src/lem/app/sessions/talking.py`,
   `src/lem/app/sessions/talk_words.py`.
   - Keep `starts` and `owner_turns` exact: a lookup that matches today matches the same turn.
   - On a miss in `from_start` and in `leaving`, look for the newest owner turn (its text or a
     slash command's arguments, as `starts` reads both) that the words start once quotation marks
     are left out of both: straight and curly double and single quotes, guillemets and backticks,
     which a shell takes away or reads as a substitution. When one is found, the refusal's fix
     names the option (`--from` or `--leave`) with the shortest run of that turn's own first words,
     as `flat` gives them, that still starts with the words given once its quotation marks are left
     out; quote it with `shlex.quote`, so the shell passes it as it is. That run is a prefix of the
     turn's text, so the retry matches by `starts` exactly. When none is found, the refusal stays
     as it is.
   - The `why` of each refusal stays as it is, with its code.
   - Check it on a disposable transcript, made of `Turn` records in a script under the task
     directory and never committed, with the examples of criteria 1 and 2 (made-up words only, no
     words of the owner's): the miss shows the fix of criterion 1, the retry with that fix's words
     copies from the quoted turn, `--from 'Repair the'` copies from the unquoted one, and the same
     for `--leave`. Put the script's output in the report, and remove the script after.

## Decisions

- The fix shows the words; it does not take the turn by itself. The ask keeps the match exact,
  and a match that drops quotation marks could take another turn than the one the session meant.
- Backticks count with the quotation marks: a shell inside double quotes reads a backtick as a
  command, so the same miss comes from a turn that starts with one.

## Not verified

- A turn that the exact match takes while the session meant a newer turn with quotation marks
  (`--from Repair` with both `Repair …` and `"Repair" …` in the transcript) is copied as today, with
  no word of the other: no miss happens, so no refusal can show it. The copy runs from the matched
  turn to the newest turn, so it holds the newer turn too, and the head of `talk.md` names the turn
  it copied from (the pick of criterion 2, decision 10).
- The reverse, an older quoted turn meant while a newer unquoted turn begins with the same words,
  copies from the newer turn and leaves the older one out. Any two turns with the same first words
  have that newest-wins rule today, and this task does not change it.
