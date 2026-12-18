# !369, revision of 2026-12-18: the answer to the maintainer's second review

The review is `../review-20261210-maintainer-second-review.md`. **Nothing is pushed or posted.**

Two commits on gvfs master `926dd3cd` (the patch files here):
1. `cdda: Fix leaks on failure paths`: the leak fixes alone, as he asked, plus the busy error in `do_unmount()`,
   found while splitting.
2. `cdda: Refuse to open invalid and non-audio tracks`: the pushed commit `5b722652` with `has_pregap()` taking the
   sector values and file info answering for Track 0 on a disc with a pregap.

Built and tested in containers on 2026-12-18 (simulated drives and a disc image; no real drive; the leak paths are
not exercised by any test). Results, limits, the texts to post and a draft report for libcdio are in the review
request `../../../reviews/2026-12-18T0454Z-gvfs-369-second-maintainer-review-revision-round7-selfcontained.md`.
The working clone and the test output are on the machine only (the work area `gvfs-369-r7`).

**After review round 7 (2026-12-18):** the second commit's message now says that an earlier revision ran on the real
disc; same code (`4084db05`, the tree of the tested `b1bd6824`). The libcdio draft of the request is withdrawn: the two
`…from-reviewer-6-UNVERIFIED…` files here are an outside reviewer's rewrite and patch, to be reproduced by us before
anything is filed. Findings: `../../../reviews/2026-12-18T0700Z-gvfs-369-round7-findings-and-checks.md`.
