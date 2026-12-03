# gvfs !369: round 6 (MR description update) — findings, and the final append (2026-12-03)

**The request:** `reviews/2026-12-03T0100Z-gvfs-369-description-update-round6-selfcontained.md`.

**Answers:** reviewers 1, 2, 3, 6 and 7, stored privately.

**Verdict:** all five say append, do not replace. Nothing in the posted description is wrong, and nothing is to be
deleted. Reviewer 1 would post §8 as is; reviewers 2, 3, 6 and 7 propose the edits below, which agree with one
another.

## Adopted edits to the append
| Edit | Who |
|---|---|
| State that the description and results above refer to the revision posted on 2026-11-07 | 2 |
| Say that the first-to-last rule above still applies to numbered tracks, with Track 0 as the one exception; put Track 0 first | 2, 3, 7 |
| Take the leak fix out of the "four review notes" list (four notes, five bullets) | 3, 6 |
| Track 0: "master opens it by name; the revision keeps that read when …". The old "as on master when … valid track numbers" implied that master checked the range. | 3, 7 |
| Track 0: "query_info still refuses it, as on master" | 2, 6, 7 |
| Retest: add "the listing is unchanged"; "the invalid names tested"; "the revised patch" (the drive ran the patch on Ubuntu's source before the rebase) | 6, 2, 3, 7 |
| The image result: 1,764,000 bytes, given once | 2, 7 |
| !368: one sentence saying it has merged and the independence statement describes the patches as posted | 3, 6, 7 |
| "The attached program covers the open path" needs evidence | 2, 6 |

## Checks made for it (2026-12-03)
- **CI for the pushed commit:** pipeline 1157530 on `5b722652`, **success**. Read from GitLab's public API, which
  this machine can reach while the web pages refuse it. The comments need a login, so they were not read.
- **The attached program,** the uploaded file `3e52485a…`, unmodified, against `5b722652`: run in an ubuntu:26.04
  container with libcdio 2.2.0 and libcdio-paranoia 10.2+2.0.2, with the command the description gives.
  - **Result:** it builds and runs with no warning, and all seven table rows match on both master and the pushed
    commit.
  - **Record:** `contributions/X1-gvfs-cdda-readahead/revision-369-20261202d/results/original-program-20261203/`.

## Not adopted
- Attaching the extended test program as a second file (2, 6, 7: optional). It adds reading for the maintainer, and
  the append says which results come from which tool.
- Mentioning the duration issue in the description (all five: no; it is in the note-4 reply).

## Packet-only corrections (our round-6 document)
- **§5:** the patch shown carries the pre-rebase header `From f11b5795`. It is the same patch and message, pushed as
  `5b722652` (2, 6, 7).
- **§9:** `Track 1.wav.wav` passes the suffix check. What remains, `1.wav`, fails the strict number parser (2, 7).
- **§9:** the "!368 independent" evidence should cite the earlier with-and-without-!368 apply checks, not only the
  merge (2).
- **The real-drive heading:** the final patch was applied to Ubuntu's gvfs 1.54.4 before the upstream rebase (2).

## The final append (every statement checked; the program result is in)

```markdown

---

**Update after the review (force-push of 2026-12-03)**

The description and test results above refer to the revision posted on 2026-11-07. The rule above, opening only audio tracks between the disc's first and last track numbers, still applies to numbered tracks; Track 0 is the one exception, described below.

The force-pushed commit covers the four review notes:
- the first and last track numbers are both checked against CDIO_INVALID_TRACK, and the range must lie within 1 to 99;
- one helper, is_audio_track(), is shared by do_open_for_read() and do_query_info() for numbered tracks;
- the sector lookup failure has its own string, "Error from “libcdio” on drive %s";
- do_enumerate() lists from the first to the last track number, and set_info_for_track() indexes the metadata from the first track.

It also fixes the GError leaks in do_query_info()'s failure paths.

Track 0 is libcdio-paranoia's initial pregap before the first track. Master opens it by name; the revision keeps that direct read when the disc has a pregap and valid track numbers. Track 0 stays unlisted, and query_info still refuses it, as on master. On a disc without a pregap, such as the 13-track disc above, it is refused. On a BIN/CUE disc image with a 10 s pregap, the revision returned the same 1,764,000 bytes of pregap audio as master.

Retested with the revised patch on the same drive and 13-track disc: the invalid names tested fail at once, the listing is unchanged, and the PCM of all 13 tracks is identical to direct cd-paranoia reads. The attached program, unchanged, gives the table above with the revised patch. An extended version of it was used for listing, file info and Track 0.

!368 has since been merged as cb179822. The independence statement above describes the two patches as posted; this commit is rebased on a master that contains !368. It still applies cleanly to gnome-46, -47, -49 and -50.
```
