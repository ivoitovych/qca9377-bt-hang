# gvfs !369, round 7: findings and checks

Six outside reviewers (1, 2, 3, 6, 8, 9; reviewer 7 was not available) answered the request
`2026-12-18T0454Z-gvfs-369-second-maintainer-review-revision-round7-selfcontained.md`. Their full texts are kept
privately. They are opinions we weighed; where we follow one, the reason is given. Nothing is pushed or posted.

## 1. Verdicts

| | Commit 1 (leaks) | Commit 2 (the change) | Replies and push comment | libcdio report |
|---|---|---|---|---|
| Reviewer 1 | push as is | push as is | post as is | do not post as drafted |
| Reviewer 2 | push as is | push after changes (code) | minor changes | post with changes |
| Reviewer 3 | push as is | push as is | minor wording | file with changes |
| Reviewer 6 | push as is | push as is | post as is | do not post as drafted; a rewrite and a tested patch supplied |
| Reviewer 8 | push as is | push after two small changes | revised wording | do not post as written |
| Reviewer 9 | push as is | push after one commit-message change | small wording change | post with changes |

All six: the four requests of the maintainer are met as he meant them, including our reading of "hidden here as
well" (not listed; reachable by name for open and for file info).

## 2. Findings, and what we did with each

| # | Finding | Who | Checked by us | Decision |
|---|---|---|---|---|
| 1 | Commit 1 fixes **six** sites, not five: five `GError`s and the copy of the name. Our page said "a fifth leak" | 1, 2, 3, 6, 8, 9 | yes, counted in the diff | Our wording corrected here; the commit message names the sites without a count and stays |
| 2 | The commit message's last paragraph reads as if this revision ran on the real disc; a commit message is permanent, a push comment is not | 1, 2, 6, 8, 9 | yes | **Adopted.** The paragraph now says an earlier revision ran on that disc and this one was checked with simulated drives and an image only. Message only; the code is the tested one (new commit `4084db05`, same tree as `b1bd6824`) |
| 3 | The libcdio draft quotes the 2.2.0 function. Since 2.3.0 the function is rewritten and has a **second** symptom: the track whose number equals the track count is taken for the last one and runs to the lead-out; our suggested check alone would not fix current code | all six; reviewer 6 ran it: on a 2-to-4 image, track 3 gives 600 sectors instead of 150 and track 4 gives 0 | **not yet**: we have not read or run libcdio's current code ourselves | **Draft withdrawn.** Reviewer 6's rewritten report and patch are filed in the dossier, marked unverified; they are to be reproduced here before anything is filed |
| 4 | Where to file: the project's GitHub issue tracker (`libcdio/libcdio-C`), not Savannah; a pull request with the fix may be the natural form | 1, 2, 3, 6, 8, 9 | not checked | Taken as the plan; the form (issue, or pull request with the fix) is the owner's choice |
| 5 | gvfs takes the duration of every track **but the last** from that function, which is why our test showed 0, 0, right on a 5-to-7 disc | 1, 2, 3, 6, 8, 9 | not re-read today | The report must say so; in reviewer 6's text it does |
| 6 | File info for Track 0 looks the two sectors up twice (once for the test, once inside `set_info_for_track()`): the pattern the maintainer flagged, in another function | 1, 2, 6, 8, 9 | yes, by reading | **Not changed.** Reviewers 2 and 8 ask for it; 1, 6 and 9 say leave it, because he named `do_open_for_read()` only and the fix means changing `set_info_for_track()`'s signature and its other caller. We follow the second view and keep the answer ready |
| 7 | Track 0 is accepted whenever a pregap range exists; nothing checks that the first track is audio, so on a mixed-mode disc with a data track first, "Track 0" would be offered | 2 (asks for a check now), 3 and 9 (do not change it in this round) | yes, by reading: `has_pregap()` has no such test | **Not changed in this revision.** It is what master and the pushed commit already do for open; adding the test changes behaviour and has no reproducer. Recorded as an open point for the owner; the reply to the maintainer can name it |
| 8 | On a disc without a pregap, open now makes two sector lookups for Track 0 instead of one | 1, 3, 8 (all: harmless, optional) | yes, measured | Not changed |
| 9 | `file info` for an ordinary track does not check the sector range that `open` checks | 2, 9 (pre-existing) | yes, by reading | Not in this change; noted |
| 10 | The push comment should confine "the output differs only in" to the cases compared, and may name `Track 00.wav` | 3, 8, 9 | — | **Adopted** in the text below |
| 11 | Our page: "twelve simulated discs" beside 4 × 3 × 2 choices reads like a full matrix; "114 bytes" is this build's header, not a constant; "the library is never asked about a track that is not on the disc" is too broad, since Track 0 is probed on purpose | 2, 3, 9 | yes | Corrections to our page, recorded here |
| 12 | Two other defects in the same file: `track_free()` frees a track's title and artist but not the track itself; `do_seek_on_read()` reports the requested offset instead of the new position, wrong for relative and from-end seeks | 2, 6 | **yes, both read in the source** | Registered as their own issues, for a later merge request; not in this one |
| 13 | gvfs master has moved 31 commits past our base; none touches this file | 6 | not checked | A rebase check before any push |
| 14 | Nothing tests the consumer the file-info change is for: file info, then open, of Track 0 through the mounted file system | 6 | true | A stated limit; needs a real disc with hidden audio or an emulated drive |

## 3. Where the reviewers disagreed, and how we read it

Two code changes were asked for by a minority: reusing the sector range in file info (2 and 8), and requiring an
audio first track for Track 0 (2). Four reviewers explicitly advised against reopening the code for either. Both
points are real. We leave the code as tested because each change would be new behaviour or a wider edit than the
maintainer asked for, with a fresh test round behind it, while he has been waiting since 10 December. Both are
written down above so that they can be offered to him rather than hidden.

## 4. The texts as they now stand (drafts; nothing posted)

Replies to his notes on the sector values, on file info for Track 0 and on the separate leak commit: unchanged from
the request. The reply on the libcdio report waits for the report's link.

Push comment:

> Sorry for the late reply; I missed the notification. Pushed two commits: the leak fixes, and the change itself
> with the pregap lookup done once and `query_info` answering for Track 0. In the simulated-drive and disc-image
> comparisons, the only output changes against the previous push are the file-info answers for `Track 0.wav` and
> `Track 00.wav` on discs with an initial pregap. I have not run this revision on a real disc.

## 5. What is left before a push

1. Reproduce the libcdio defect on its current code here (the reviewer's three images, with and without the
   patch), then the owner files the report or the pull request.
2. A rebase check against today's gvfs master.
3. The owner's decisions: the two open code points of section 3 (leave, or offer to the maintainer in the reply);
   whether to rerun on the real disc first; the push and the replies.
