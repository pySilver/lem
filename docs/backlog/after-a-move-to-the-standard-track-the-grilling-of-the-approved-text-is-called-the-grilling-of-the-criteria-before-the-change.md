---
worth: later
where: src/lem/model/criteria/grill_lines.py:told
added: 2026-12-18
---
# After a move to the standard track, the grilling of the approved text is called the grilling of the criteria before the change

In the task retro-waits-for-owner-reply on 2026-12-18, a request that started on the fast track
(size small) moved to the standard track (size full). The grilling read the criteria of digest
25af61270f40, the same text the personas read and the owner approved (approval 2, digest
25af61270f40). Yet `lem criteria grilled` added the line "These obstacles are of the criteria
before the change: nobody grilled the new text.", and `lem ask put --criteria` refused the Code
check line and the obstacle cards, so the owner's criteria page went out without the grilling's
obstacles. `grill_lines.told` compares the grilling's marks with the approval's as the pair of the
digest and the load, so a load that differs between the grilling and the approval after the move
is a likely cause; nobody confirmed it.
