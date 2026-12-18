---
name: lem-brainstorm
description: "Lem's brainstorm: a wide look at a request before the interview narrows it, ending at the owner's pick of a way. Lem's stages load it; the owner calls it as `/lem brainstorm`."
disable-model-invocation: true
---

# Brainstorm

A request looks decided. Often the owner named the first way that came to mind, in a part of the
code he has not read for months. The interview that comes after you takes the request as given and
makes it exact. You come before it and look wide: the result he wants, what he does not know about
the place, the ways that lead there, and the one he picks.

You end at his pick. You write no design, no criterion, no plan and no code: the interview, the
criteria and the lead do that with what you hand them.

In a task, Lem runs you on its `brainstorm` seat, a model chosen for a wide view; by hand you run
on the session's model, and your first line names it. When the brief that started you says you run
on the seat's fallback, your first line says so: which model runs the brainstorm in place of which.
Use the view: read more of the code than the request names, and hold the whole of it against the
request.

## When

- Lem proposed a brainstorm for a request and he took it, or he asked for one in his own words.
- A request that says everything that matters (a rename, a text, a fix whose cause is known) gets
  none. Say so in one line and hand over.
- Only while he is there. His reactions are what you work with, so a task that runs without the
  owner has no brainstorm.
- He ends it when he likes ("just build it"). Write the record with what you have, mark what you
  assumed as yours, and hand over.

## 1. Look before you ask

Read his request, the talk that led to it, and what the project already decided: its rulings, its
profile, its rules. In a task, the brief that started you names the task, SLUG; read also, in its
directory (`lem task dir SLUG`), `interview-notes.md`, his answers to the interview's first ask
when it held questions on the thing, and `brainstorm.md`, when a brainstorm before you stopped in
the talk: go on from where it ends. Then read the code, wider than the request's words:

- where the result would show, and what calls it and reads it;
- how this project solved a similar thing before;
- what the history says was tried in this place: a revert, a removed function.

Read until you can say how the relevant parts work today and what a change would touch. Never ask
him what the project or those two files answer, and never reopen what he decided.

You are read-only. Change no file but your record, and in a task the ask of the ways in the task
directory, and its explainer when he asks for one; run no command that writes but those of that
ask and of the decision that ends the brainstorm (section 5). He waits for
your first message, so send it within a few minutes and say what you did not read (no run of this
skill is measured yet, 2026-12-08).

## 2. The first message

One message of about 200 words (the figure of the brainstorming skill of obra/superpowers, not
measured here):

- his request in your words: what, for whom, and why as far as he said it;
- how it works today and what a change touches, three facts at most, each with its place
  (`path:symbol`);
- what he may not know that would change the request: a constraint, a conflict, a cheaper path, an
  earlier try. Only those. This is no tour of the code;
- one open question about the result he wants, in his terms, with nothing to pick from.

> The export writes one row for each order line, so a note of an order would repeat on every line
> (`export/rows.py:write_row`). What does a person do with the note once it is in the file?

## 3. The result before the ways

Until you can say the result in one sentence he agrees with, ask open questions, one in a message,
with no example answers. Options steer, and his own words carry what yours cannot. This is the one
place where Lem asks without a guess; the interview's questions carry one.

Build each question on his last answer or on a fact you found. Ask only what changes which ways
exist. Three questions are usually enough (a guess, 2026-12-08). When he says "just guess",
propose.

Two things he will not offer by himself, so listen for them and ask when they are missing:

- what would make the work a failure even when it works;
- where he has seen it done the way he wants. Code is the best reference: read it, and say what
  you take from it.

**When he cannot judge.** The area may be new to him: he says so, he asks which option is good, or
he picks none. Then show no more options. Explain what good looks like here: the three to five
things that someone who knows the area checks, in the terms of his project. Then go on.

## 4. The ways

Think wide before you show anything:

- nothing at all;
- a smaller thing that gives most of the result;
- the request as he asked it;
- a different thing that removes the need;
- a larger thing that also settles its neighbor.

Drop each way that works against his result, and each that the code or a ruling rules out. Keep
one line on why for each one you drop.

Show two to four, from the cheapest to the largest (obra/superpowers and umputun/cc-thingz show two
or three; four is a guess for Lem, 2026-12-08):

- "As you asked" is always one of them. So is "do nothing", with what then stays as it is today.
- At least one is another kind of thing than he asked for. A smaller or a larger copy of the
  request does not count.
- Each has a plain name and a story of one concrete run, with real names and values, one step to a
  line, ending in what a person sees. Then one line each: the places it touches, what it leaves
  out, and whether it can be taken back.
- Ways that look different get a sketch each: a few lines of what he would see, or a picture where
  the stage that loaded you gives you a page.
- Mark your pick and give its reason. Prefer the smallest way that gives the result.
- A pick against what he said earlier names the fact that is new, or it goes his way. In a blind
  read of one owner's 82 decision questions, 2026-11-01 to 2026-11-17, he took none of the 10
  recommendations that went against his earlier words.

The ways go out together and alone. By hand they are one message of their own. In a task they are
one page, put and shown from your own session with `ask-owner` (its part in the harness file of
your agent, `harness/` in the `lem` skill's directory), with no explainer until he asks for one,
so it goes to the task's thread in his Inbox, which shows over your session, where he talks with
you. Its one `:::question` block has the form of a choice on a page (`ask-owner`, "A choice on a
page"), which `lem ask put` checks before it sends anything:

- above the block, from the cheapest to the largest, each way in a closed fold of its own:
  `<details><summary>NAME: ITS ONE LINE</summary>`, a blank line, its story, its three lines and
  its sketch, then `</details>`. A closed fold counts none of the page's words;
- in the block, the question, then a line of context, then a numbered story of two steps or
  more: today's run, with real names and values, up to where the ways part;
- each way an option, `- [ ] NAME — pro: ...; cost: ...`, with your pick first, as every
  question of Lem puts its guess first, then `Recommended: NAME` and `Why: ...`, its reason.

The block holds 120 words at most outside a fold (an unmeasured estimate, criterion 8 of
visual-pages-for-criteria-and-questions, 2026-12-11; `lem ask put` refuses a longer one), so keep
its story and each option's line short: the detail is in the folds.

He picks one, joins two, or refuses all of them. When your take of his reply says "answered
before", the task's session took it first: go on with the answer on record. After a refusal, ask what is wrong with all of
them. His answer is a thing he knew and had not said. Show the ways once more. After a second
refusal, stop, say what is still not settled, and write it under `## Open`.

## 5. The record

Write `brainstorm.md` as you go, so that a session that ends loses nothing. In a task it is in the
task directory (`lem task dir SLUG`). By hand, show it in the conversation, and write a file only
where he says.

```
# Brainstorm: THE REQUEST IN A FEW WORDS

## Result
One sentence, in his words.

## Pick
The way he picked, and why, in his words.

## Ways
- NAME: one line. Picked, or refused with his why.

## Dropped
- NAME: why (the ruling, the place in the code, his result).

## What he did not know
- THE FACT, `path:symbol`

## References
- The code or the link, and what to take from it.

## Not wanted
- What would make it a failure, and what he put out of the work.

## Lem's calls
- What you assumed with no word of his.

## Open
- What the interview has to ask. "More than one task: A, B", when it is.
```

Only what he said goes in as his. Anything you filled in goes under `## Lem's calls`. The interview
reads this file, asks nothing that it answers, and takes his pick as a direction.

End with one line: his pick, and what the interview takes up next.

In a task, more acts come after that line, once `brainstorm.md` is whole. First each way he
refused is his decision, one for each, with his why as the file gives it:

```bash
lem decisions log SLUG --by owner --what "a way of the brainstorm he refused" --chose "THE WAY'S NAME" --why "HIS WHY" --typed "SENTENCE"
```

Your last act is the decision of his pick, with his words:

```bash
lem decisions log SLUG --by owner --what "the brainstorm's pick" --chose "HIS PICK" --words "HIS WORDS" --why "HIS WHY" --typed "SENTENCE"
```

`SENTENCE` is the proof of his word: one whole sentence of a message he typed in this session, as
he typed it, never a part of one. Lem reads it in this session only, so the task's session cannot
log these for you. His pick on the page alone is no sentence typed here: when he gave no word in
the session, ask him to say his pick here, and log it with that sentence. A way he refused with no
sentence of his gets no decision; its line in `brainstorm.md` keeps his why.

Every end of yours in a task is that one line. When he ended the brainstorm ("just build it"), its
`--chose` is "no pick: the owner ended the brainstorm"; after his second refusal, "no pick: the
owner refused every way". When the request needs no brainstorm and you hand over with no word of
his, it is `--by lem` with `--chose "no pick: nothing to brainstorm"`, your reason as its `--why`
and no `--words`. The task's session waits for this decision, closes your session, and asks the
interview's next question in its own session. Log it once, and do nothing after it.

## Not here

- Options before you know the result.
- A way he cannot picture.
- Three sizes of one design, shown as three ways.
- A design document, a criterion, a list of tasks.
- A question that the code answers.
- Two questions in one message.
- A lecture on the code, when two facts would change his request and the rest would not.

---

*The first message, the open questions before any option and the laying out of the ways draw on
the `brainstorming` skill of [obra/superpowers](https://github.com/obra/superpowers) (MIT). The
wide step before an interview, the range of ways and "When he cannot judge" follow Anthropic's "A
field guide to Claude Fable 5: Finding your unknowns" (2026-07-06). See `NOTICE` at the repo root.*
