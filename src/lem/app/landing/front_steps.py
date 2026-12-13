"""The two steps that the board server's run at the front of the merge line takes after its
checks, beside `start`, `base` and `checks` (`fixed_run.py`;
`docs/plans/2026-12-13-server-takes-the-front-of-the-merge-line.md`, task 3), each under its step
lock with the rule of `fixed.py` asked again there:

- `explainer` (`explained`): first the judgment of the proposal (`propose.decided`, then
  `front_judge.py`), which stops the run unless the new proposal keeps the authority of its run;
  then the page of the tip proposed before, copied under the tip now when it stands
  (`explainer_end.run`, whose authority carries, so that no look of the owner stops it). A page
  that does not stand is refused: a new page is the session's;
- `propose` (`proposed`): `lem land propose` with the title of the last proposal (`Pull.title`)
  and the task's `notes.md`, as `stages/conflict.md` gives them, which judges the proposal again
  before its push.
"""

from typing import TYPE_CHECKING

from lem.app.landing import explainer_end, explainer_files, explainer_inputs, propose
from lem.kernel.errors import Refusal
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.app.landing.frame import Context
    from lem.app.landing.propose_made import Made

CODE = "front-step"


def explained(context: Context) -> str:
    """Judge the proposal of the tip, then copy the page of the tip proposed before under it;
    give the tip. Refused when the proposal does not keep the authority of the run, and when
    no page stood to copy."""
    judge(context)
    explainer_end.run(context.workspace, context.record, None, None, carries=True)
    return copied(context)


def judge(context: Context) -> None:
    """Refuse the run when the proposal of the tip now does not keep its authority."""
    title, notes = title_of(context), notes_of(context)
    proposal, _, _ = propose.decided(context, title, notes)
    propose.judged(context, proposal)


def copied(context: Context) -> str:
    """The tip, once the page of the tip proposed before is copied under it in the landing's
    round; refused when it is not."""
    tip = context.world.tip or ""
    page = explainer_files.page_of(context.folder, tip, context.world.now)
    landing_round = (context.record.landing or Landing()).round
    if (
        page is not None
        and page.copied_from is not None
        and page.round == landing_round
    ):
        return tip
    slug = context.record.task.slug
    raise Refusal(
        CODE,
        f"the merge page of the tip proposed before does not stand for {tip}, so a new page "
        "is due, which the board's server does not make",
        f"lem land next {slug} names the builder of the page",
    )


def proposed(context: Context) -> Made:
    """`lem land propose` with the title of the last proposal and the task's notes, the
    proposal judged again before its push."""
    title, notes = title_of(context), notes_of(context)
    return propose.act(context, title=title, notes=notes, front=True)


def title_of(context: Context) -> str:
    """The title of the last proposal's pull request; refused when none is on record."""
    pull = (context.record.landing or Landing()).pull
    if pull is None:
        slug = context.record.task.slug
        raise Refusal(
            CODE,
            f"no pull request of {slug} is on record, so the board's server has no title",
            f"lem land next {slug} names the session's step",
        )
    return pull.title


def notes_of(context: Context) -> str:
    """The path of the task's `notes.md`, which the last proposal took."""
    return str(context.folder / explainer_inputs.NOTES)
