# gvfs !369: round 2 and the cross-review — findings, decisions, and the final texts (2026-12-02)

**The request:** `reviews/2026-12-02T0330Z-gvfs-369-revision-round2-review-selfcontained.md`.

**Answers:**
- **Round 2:** reviewers 1, 2, 3′, 6 and 3.
- **The cross-review:** each of the five read the other four's answers. Reviewers 1, 2, 3′, 3 and 6.
- **Storage:** all ten are stored privately; this page keeps findings only.

**Overall verdict:** all ten say change a little, then push. No reviewer found a functional defect, and none asks
for another full round.

## Decisions

| Point | Who | Decision and reason |
|---|---|---|
| `has_pregap()` must pass `get_track_range()` first | round 2: 2, 3′, 3; cross: all five (1 and 6 changed their view) | **Adopted.** Track 0 was the one open path that skipped the range check. Defensive; no real disc needs the bypass, and a disc numbered from 2 keeps its pregap. Tests: Track 0 with a plausible pregap and each bad range, refused, paranoia never started. |
| Keep Track 0 in the same commit | 4 of 5; reviewer 6 concedes in the cross-review | **Kept.** A first commit that refuses it would reintroduce the measured regression for `git bisect`. |
| The reason the audio flag is skipped | 1, confirmed by 6 and 3 | **Corrected.** It is not "the flag describes track 1". On Linux `cdio_get_track_format(0)` is below the first track, so `cdio_cddap_track_audiop(drive, 0)` is false: requiring it would refuse every pregap. It is also why master's `query_info` refuses Track 0. Our own image test agrees (audio flag 0 for track 0). |
| "The first track", not "track 1" | 2, 3, 3′, 6 | **Adopted** everywhere: `disc_toc[0]` is the first track, whatever its number. |
| `get_track_range()` comment | 1, 3, 6 | **Fixed.** It says 1..99 are valid disc track numbers, not "what the parser accepts" (now 0..99). |
| "At that error code" | 1, 6 | **Fixed** to "at an error code". The no-pregap error is −402, not −401. |
| "Refuse a disc" | 2, 3′, 3, 1 | **Fixed** to "reject track access". The mount is unchanged. |
| The last paragraph of the commit message | all | **Fixed:** "On that 13-track disc, which has no initial pregap, …". |
| "Everywhere" in the note-4 reply | 3, 1, 2, 6 | **Removed,** and one sentence now discloses the 0 s durations (X5). |
| The two `GError` leaks left in `do_query_info()` | for: 1 (both rounds), 2, 3′, 3 (cross); against: 6 | **Adopted.** The same branches are rewritten by this commit, and `g_vfs_job_failed()` is already used in `do_open_for_read()`. It shortens the code. The commit message says "fixes leaks" without counting. It covers part of X2 (`docs/issues.md`). |
| `Closes #894` instead of `Fixes: …/work_items/894` | for: 1, 2; against: 3, 6 | **Kept `Fixes:`.** !368 was merged with `Fixes: https://gitlab.gnome.org/GNOME/gvfs/-/work_items/893`, and #893 was closed by it (STATUS row 103). |
| Clamp a last track above 99 | 6 (round 2) | **Not adopted;** everyone else is against. No playable disc needs it, and it would invent a range from an invalid answer. |
| Drop the redundant last-sector comparison | 6 | **Kept.** It is cheap and documents the invariant (1, 2, 3′). |
| Rewrite the empty listing (`first = 1; last = 0`) | 6 | **Kept;** a matter of taste (1, 2, 3′, 3). |
| Change the commit subject | 6 | **Kept.** Listing and metadata follow from the track validation. |
| MMC citation | 6 doubted; 2 and 3 found the wording in MMC drafts (r9.0 and r10a, READ TOC, PDF page 118) | **Kept.** Not reread by us. IEC 60908, clause 17.5.1, was checked by us on 12-01. |
| Update the MR description | 6, 1, 3′, 3 | **Adopted;** draft below. |
| Offer the maintainer to drop Track 0 | for: 6 (both rounds) and 1 (cross); against: 2, 3′, 3 | **The operator decides.** The draft below ends without the offer. The alternative sentence is given. |

**Recorded for later (`docs/issues.md`), not this MR:**
- X5 (durations);
- `set_info_for_track()` computes sizes from unchecked sectors (2, 3′);
- the parser takes the basename, so `cdda://sr0/x/y/Track 1.wav` opens track 1 (6);
- the other `GError` leaks (X2);
- full HTOA support (X6).

## Final reply texts (the operator edits and posts them)

> **Note 1.** Done. Both the first and the last track number are now checked against CDIO_INVALID_TRACK, and the
> range must lie within 1 to 99.

> **Note 2.** Done. The check for numbered tracks is one helper, is_audio_track(), shared by do_open_for_read() and
> do_query_info(). The existing "The file does not exist or isn’t an audio track" message covers both cases.

> **Note 3.** Done. The sector lookup failure now has its own string, "Error from “libcdio” on drive %s", with a
> translator comment. The "paranoia" string stays on the failed read in do_read().

> **Note 4.** I went with using the disc's actual first track number for opening, querying, enumeration and metadata
> indexing. IEC 60908:1999, clause 17.5.1, lets track numbering continue across the discs of a multi-disc program,
> and MMC says the first track number is not required to be one. libcdio-paranoia already indexes its track table by
> track number minus the first track, and fetch_metadata() builds its list from the first track.
>
> do_enumerate() now lists from the first to the last track number, and set_info_for_track() indexes the metadata
> from the first track. On a simulated disc numbered 2 to 4, master could read Track 4 by name but left it out of the
> listing and gave Track 2 the metadata of track 3; with the revision all three are listed, each with its own
> metadata. A disc numbered 1 to 3 behaves as before. I have no physical disc whose first track is above 1, so that
> case is tested with a simulated drive only.
>
> Separate and not changed here: cdio_get_track_sec_count() accepts only 1 to the track count, so on a disc numbered
> 5 to 7 tracks 5 and 6 get a duration of 0 s, as on master.

**Force-push comment:**
> Force-pushed: rebased on current master, and the commit now covers the four review notes.
>
> One case you have not seen yet: Track 0. libcdio-paranoia maps it to the initial pregap before the first track,
> where some discs hide a recording. On a disc image with a pregap, master returns that audio and the posted patch
> refused it; this revision returns the same audio as master. As on master, Track 0 is not listed and query_info
> refuses it. It opens only when the disc's track numbers are valid and it has a pregap; without one it is now
> refused, instead of using libcdio's -402 as a sector.
>
> Also retested on the original USB drive and 13-track disc: invalid names fail at once, the listing is unchanged,
> and the tracks read match a direct cd-paranoia read.
>
> New string: "Error from “libcdio” on drive %s".
>
> Thanks for the review!

**Optional last sentence for the Track 0 paragraph** (reviewers 6 and 1):
> If you'd rather not keep an unlisted name, I'll drop it.

## Updated merge-request description (draft)

> **cdda: Refuse to open invalid and non-audio tracks**
>
> Closes #894.
>
> do_open_for_read() passed whatever number it found in the file name to libcdio. With a 13-track disc, Track 99.wav
> kept the drive busy for more than five minutes and Track 257.wav returned track 1.
>
> This change:
> - parses the number strictly (0 to 99, leading zeros allowed);
> - opens only audio tracks between the disc's first and last track numbers, with one check shared with
>   do_query_info(). The first track need not be 1;
> - lists the tracks from the first to the last track number, and indexes their metadata from the first track;
> - keeps Track 0, libcdio-paranoia's initial pregap, opening as on master when the disc has one; it stays unlisted;
> - fails with an error naming libcdio when the sector range is bad;
> - fixes the GError leaks in these failure paths, and the parser's leak.
>
> Tested:
> - on a USB drive with a 13-track disc: bad names fail at once, and tracks 1 to 13 read identically to cd-paranoia;
> - with a simulated libcdio driver: discs numbered from above 1, mixed-mode discs, bad ranges and sector ranges;
> - with a disc image that has a pregap: Track 0 returns the same audio as master.
