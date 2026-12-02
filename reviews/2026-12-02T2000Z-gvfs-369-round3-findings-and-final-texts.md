# gvfs !369: round 3 (final check) — findings, decisions, and the texts to post (2026-12-02)

**The request:** `reviews/2026-12-02T1500Z-gvfs-369-final-check-round3-selfcontained.md`.

**Answers:** reviewers 1, 2, 3, 6 and 7. The full answers are stored privately.

**Verdict:**
- **All five say push.** No code defect.
- **Reviewer 1:** push as is.
- **Reviewers 2, 3, 6 and 7:** push after small text corrections. Reviewer 6 would first rerun the real drive on the
  final commit.

## Adopted (comments and texts only; the code is unchanged)
| Point | Who | Change |
|---|---|---|
| The real-drive claim | 2, 6, 7 | The force-push comment, the commit message and the MR description claimed a real-drive run that was done on the previous revision, and tracks 1 and 13 only were compared with cd-paranoia. **Plan:** rerun on the exact final build with all 13 tracks compared, so the texts below become true. **Fallback** wording is at the end if there is no rerun. |
| "Track 0 opens too, at an error code" | 3 | Reworded: "Track 0 opens too; when the disc has no initial pregap, its sector lookup also returns an error code. Nothing checks that a track is audio either, so the data tracks of a mixed-mode disc would open as well." |
| Parser bounds | 2 | "accepting 0 to 99 without signs or trailing characters". |
| "as before" | 2, 7 | It read as if master checked the track numbers. The message now says "Keep direct reads of Track 0 … when the disc has valid track numbers and such a pregap", and the `has_pregap()` comment drops "as before". |
| The `is_audio_track()` comment | 3 | It could read as if data tracks do not exist. Now: "Only accept audio tracks within the disc's track-number range. The first track number need not be 1." |
| "-402" in the force-push comment | 6 | It is libcdio-paranoia's code and may differ between releases, so the comment says "libcdio-paranoia's negative error code". |
| Durations in the note-4 reply | 2, 7 | Broader: libcdio's `cdio_get_track_sec_count()` works from the track count, so durations can still be wrong on a disc numbered above 1. Master computed the same values but did not show those tracks by name. Reviewer 2's claim that current libcdio gives a wrong non-zero value on a 2–4 disc is not checked by us. |
| "each with its own metadata" | 2 | Now "with the metadata taken from the corresponding track entries". |
| The Track 0 bullet in the MR description | 7 | Adds "and valid track numbers". |

## Not adopted, with reasons
- **An audio check on the first track in `has_pregap()`** (6, optional): it would refuse Track 0 when the first track is
  data and starts above sector 0.
  - **Against:** no such disc is known, and master reads the same. Reviewers 1, 2, 3 and 7 ask for no functional
    change at this point.
  - **Recorded** under X6 for the HTOA follow-up.
- **"Ordinary numbered tracks" in note 2** (3, optional): "numbered tracks" is clear in context.
- **The offer to drop Track 0:** include, reviewers 1 and 6 (6 with a concrete fallback); omit, reviewers 2, 3 and 7.
  - **Recommended:** omit. The evidence is a measured regression, and the maintainer can still ask.
  - **The operator decides.** Reviewer 6's variant: "If you'd rather not keep an unlisted name, say so and I'll drop
    it: the parser goes back to 1–99 and has_pregap() goes away."
- **Seen by reviewer 6, outside gvfs:** libcdio-paranoia's `FixupTOC()` calls `cdio_get_track_format(j+1)` with a
  table index, so on a CD-Extra numbered above 1 it tests the wrong tracks. To be registered.

## Cross-review of round 3 (the same five, each after reading the others)
- **Push with no functional change:** unanimous.
- **The "I'll drop it" sentence: omit it** (1, 2, 3 and 7). Reviewer 6 leans weakly towards reviewer 3's variant ("I
  kept this to avoid changing working direct-GIO behavior; I can remove the exception if you consider Track 0
  unsupported"). **Decided: omit.**
- **Rerun on the final commit, with all 13 tracks compared with cd-paranoia** (6, 2): the public texts cannot refer to
  an unposted revision.
- **Note 4:** master never showed the 5–7 durations, because it listed nothing on such a disc (7, 6). Wording
  adopted above. **A version note** (6): with libcdio ≥ 2.3.0 (a commit of 2025-09-04), track number == count is
  taken as the last track, so track 3 of a 2–4 disc gets double length. Our duration rows used libcdio 2.2.0
  (Ubuntu 26.04) and 2.1.0 (24.04), which do not have this; added to X5.
- **Force-push comment:**
  - −402 is libcdio-paranoia's, and has been there since 2013, so naming it is safe (6);
  - end the Track 0 paragraph with the measured result (7). Adopted above.
- **The first-track audio check in `has_pregap()`** (6's own round-3 proposal): withdrawn by reviewer 6. Deferred
  by all, with a disc-image experiment as the proper test; recorded under X6.
- **libcdio-paranoia `FixupTOC()` numbering** (6): registered as X7.

## The texts to post (after the rerun on the final build)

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
> listing and gave Track 2 the metadata of track 3; with the revision all three are listed, with the metadata taken
> from the corresponding track entries. A disc numbered 1 to 3 behaves as before. I have no physical disc whose first
> track is above 1, so that case is tested with a simulated drive only.
>
> Separate and not changed here: cdio_get_track_sec_count() checks the track number against the track count, so
> durations can still be wrong on a disc numbered above 1. On a simulated disc numbered 5 to 7, tracks 5 and 6 get
> 0 s. Master computed the same values but never showed them, because it listed nothing on such a disc.

**Force-push comment:**
> Force-pushed: rebased on current master, and the commit now covers the four review notes.
>
> One case you have not seen yet: Track 0. libcdio-paranoia maps it to the initial pregap before the first track,
> where some discs hide a recording. On a disc image with a pregap, master returns that audio and the posted patch
> refused it; this revision returns the same audio as master. As on master, Track 0 is not listed and query_info
> refuses it. It opens only when the disc's track numbers are valid and it has a pregap. The audio-track check is not
> used for it because libcdio's Linux driver rejects track numbers below the first track. Without a pregap it is now
> refused, instead of passing libcdio-paranoia's -402 on as a sector. On the test image, this revision returned the
> same 1,764,000 bytes of pregap audio as master; the posted patch refused that name.
>
> Retested on the original USB drive and 13-track disc: invalid names fail at once, the listing is unchanged, and all
> 13 tracks read identically to a direct cd-paranoia read.
>
> New string: "Error from “libcdio” on drive %s".
>
> Thanks for the review!

**Updated merge-request description:**
> **cdda: Refuse to open invalid and non-audio tracks**
>
> Closes #894.
>
> do_open_for_read() passed whatever number it found in the file name to libcdio. With a 13-track disc, Track 99.wav
> kept the drive busy for more than five minutes and Track 257.wav returned track 1.
>
> This change:
> - parses the number strictly (0 to 99, leading zeros allowed);
> - opens only numbered audio tracks between the disc's first and last track numbers, with one check shared with
>   do_query_info(). The first track need not be 1;
> - lists the audio tracks from the first to the last track number, and indexes their metadata from the first track;
> - keeps Track 0, libcdio-paranoia's initial pregap, opening as on master when the disc has valid track numbers and
>   a pregap; it stays unlisted;
> - fails with an error naming libcdio when the sector range is bad;
> - fixes the GError leaks in these failure paths, and the parser's leak.
>
> Tested:
> - on a USB drive with a 13-track disc: bad names fail at once, and all 13 tracks read identically to cd-paranoia;
> - with a simulated libcdio driver: discs numbered from above 1, mixed-mode discs, bad track-number ranges and bad
>   sector ranges;
> - with a disc image that has a pregap: Track 0 returns the same audio as master.

**Fallback if there is no rerun:**
- **The commit message's last paragraph** becomes "With the previous revision on that 13-track disc, which has no
  initial pregap, …".
- **The force-push comment's test paragraph** becomes: "I tested the preceding revision on the original USB drive
  and 13-track disc: invalid names failed at once, the listing was unchanged, and tracks 1 and 13 matched a direct
  cd-paranoia read. The final revision was tested with the simulated drive and the disc image."
- **The MR description's first test bullet** says "with the preceding revision" and "tracks 1 and 13".
