---
worth: no
where: tests/fakes/git.py:ModelGit.fast_forward
added: 2026-12-11
---
# The fake git fast-forwards a checkout that is on another branch

`ModelGit.fast_forward(checkout, "origin/main")` in `tests/fakes/git.py` moves whatever branch the
checkout is on to `origin/main`'s commit, when that branch's head is an ancestor of it. The real
adapter, `Branches.fast_forward` of `src/lem/adapters/git_cli_acts.py`, first refuses a checkout
on another branch or a detached head ("the checkout is on feature/x, not on main"). A unit case
that runs `lem land merged` on the fake with the main checkout on `feature/x` sees the checkout
follow, where real git leaves it and Lem writes its "did not follow" line.

Decided against: only a reader of the code meets it; the contract case `tests/contract/test_git_acts.py::test_a_fast_forward_refuses_a_checkout_it_cannot_follow` holds the real adapter's refusal.
