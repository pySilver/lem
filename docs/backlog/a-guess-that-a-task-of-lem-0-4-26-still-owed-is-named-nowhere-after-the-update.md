---
worth: no
where: src/lem/records/asks.py:Question
added: 2026-12-09
---
# A guess that a task of Lem 0.4.26 still owed is named nowhere after the update

On Lem 0.4.26 a task's "go alone" withdrew each open question with no recommended option, marked
it `Question.went_alone`, and `lem task show` listed it under `guesses_due`
(`model/asks/guesses.py`) until the session logged its guess with `lem decisions log SLUG --by
lem`. This change removes `model/asks/guesses.py` and the row `guesses_due`, and no code of `src`
reads `Question.went_alone` now. A task that went alone on 0.4.26 with such a question still
unguessed at the update goes on autonomous, and nothing names the guess it owes, so its session
may build with that question never decided. Found by review 1 (should 5) and review 2 (should 5)
of the second landing of one-contract-autonomous-from-the-start.

Decided against: it reaches only a task that went alone on 0.4.26 and still owed a guess at the update, a window that closes when 0.4.29 drops the old form
