# gvfs !369: round 4 — findings, and the push-ready texts (2026-12-02)

**The request:** `reviews/2026-12-02T2130Z-gvfs-369-final-recheck-round4-selfcontained.md`.

**Answers:** reviewers 1, 2, 3, 6 and 7, stored privately.

**Verdict: all five say push `f11b5795` unchanged.**
- **No functional change, and no further test or round.**
- **Two edits to the posted texts** (2, 6, 7):
  - give the disc-image result once;
  - say "identical PCM" for the hardware comparison, not files, since WAV headers are not compared.
- **One step before pushing** (6): GNOME master may have moved past `cb179822`. The GitHub mirror shows `926dd3cd`
  "Update Catalan (Valencian) translation", which touches only `po/`. Rebase onto the current tip; the diff stays the
  same.
- **Corrections to our own review packets** (2, 3, 7; these change nothing that is posted):
  - **§5** "Every difference is on the direct GIO open" is about opening data tracks only. Enumeration and file info
    also change on discs numbered above 1.
  - **§6b** "with the same codes and messages" holds against the preceding revision. Against master, Track 14 keeps
    `G_IO_ERROR_NOT_FOUND`, but its message changes from "File doesn’t exist" to the combined message.
  - **§8** "Master and the previous revision opened all six" should read "the revision before the Track 0 range
    guard". `a4b465ea` already refused them.
  - **The duration issue** is not only 0 s; see the X5 addendum.
- **Optional, not taken:** "libcdio returns negative error codes" in the sector-check comment could say "Sector
  lookups …" (2). Reviewer 2 says not to amend the tested commit for it.

## Round 5 (last recheck): all five say push, zero changes
- **The request:** `reviews/2026-12-02T2200Z-gvfs-369-last-recheck-round5-selfcontained.md`. The answers are stored
  privately.
- **Verdict:** push `f11b5795` and post the texts below exactly as written. No code, message, text or test change.
  Two reviewers advise against a round 6.
- **The rebase** (reviewers 3, 6 and 7 checked the GNOME mirror): master is one commit past `cb179822`, `926dd3c`
  "Update Catalan (Valencian) translation", touching only that translation file under `po/`. `daemon/gvfsbackendcdda.c` is still
  the pre-patch blob `cb5f648e`. A new hash; no retest needed.
- **Check after the rebase** (reviewer 2): `git range-diff cb179822..f11b5795 upstream/master..HEAD` shows the patch
  unchanged, and `git diff --check upstream/master..HEAD` is clean.
- **Packet-only nits** (round-5 document; nothing posted changes):
  - §5 points to §6 d for Track 0; it is §6 e.
  - §5's "listing and file info change only on discs numbered above 1" is too broad: on a normal disc, `gio info`
    also changes for `Track 1junk.wav`, and the message for `Track 14.wav`.
  - §6 b's example holds for a well-formed number within 0..99 (`Track 14`). `Track 100.wav` fails parsing with "No
    such file".

## The push

**What to push:** the single commit in `contributions/X1-gvfs-cdda-readahead/revision-369-20261202d/patches/squashed-0001-cdda-Refuse-to-open-invalid-and-non-audio-tracks.patch`
(`f11b5795`, on `cb179822`). It goes to branch `cdda-refuse-invalid-tracks` of the fork `ivoitovych/gvfs`, which is
!369's source branch.

**Prepared 2026-12-02** in a new clone, `/root/exp/gvfs-369-push`, outside the project:
- **Remotes:** `upstream` = GNOME/gvfs over https; `fork` = the fork `ivoitovych/gvfs` over SSH (GNOME GitLab's SSH
  host), for the push. The fork's current branch head was fetched read-only (`610794dc`).
- **The branch:** `cdda-refuse-invalid-tracks` holds the final commit `5b722652` on GNOME master `926dd3c`, authored
  by the operator.
- **Checked:**
  - the patch-id equals the reviewed patch (`d2fbc533…`);
  - the message is the agreed text;
  - only `daemon/gvfsbackendcdda.c` changes, 91 insertions and 26 deletions;
  - `git diff --check` is clean;
  - master's only change since `cb179822` is one translation file under `po/`.
- **Left to the operator:** from that directory, `git push --force-with-lease fork cdda-refuse-invalid-tracks`
  (root's SSH key), then the posts.

**Steps, in the operator's gvfs clone** (adjust the remote names to that clone: `upstream` = GNOME/gvfs, `fork` =
ivoitovych/gvfs):
1. `git fetch upstream`
2. `git checkout cdda-refuse-invalid-tracks`
3. `git reset --hard upstream/master`
4. `git am <path>/squashed-0001-cdda-Refuse-to-open-invalid-and-non-audio-tracks.patch`
5. `git show --stat HEAD`. Expect one commit by you, `daemon/gvfsbackendcdda.c` only, 91 insertions and 26 deletions.
   Then `git diff --check upstream/master..HEAD`, which should print nothing.
6. `git push --force-with-lease fork cdda-refuse-invalid-tracks`

If upstream master has moved past `cb179822`, step 3 bases the commit on the new tip. Reviewer 6 found the patch
applies cleanly there.

**Then, on !369:**
1. Reply to each of the maintainer's four review threads (notes 1–4 below), and resolve them only if that is your
   habit.
2. Post the force-push comment.
3. Replace the MR description with the one below.

## Note 1
> Done. Both the first and the last track number are now checked against CDIO_INVALID_TRACK, and the range must lie
> within 1 to 99.

## Note 2
> Done. The check for numbered tracks is one helper, is_audio_track(), shared by do_open_for_read() and
> do_query_info(). The existing "The file does not exist or isn’t an audio track" message covers both cases.

## Note 3
> Done. The sector lookup failure now has its own string, "Error from “libcdio” on drive %s", with a translator
> comment. The "paranoia" string stays on the failed read in do_read().

## Note 4
> I went with using the disc's actual first track number for opening, querying, enumeration and metadata indexing.
> IEC 60908:1999, clause 17.5.1, lets track numbering continue across the discs of a multi-disc program, and MMC says
> the first track number is not required to be one. libcdio-paranoia already indexes its track table by track number
> minus the first track, and fetch_metadata() builds its list from the first track.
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

## Force-push comment
> Force-pushed: rebased on current master, and the commit now covers the four review notes.
>
> One case you have not seen yet: Track 0. libcdio-paranoia maps it to the initial pregap before the first track,
> where some discs hide a recording. As on master, Track 0 is not listed and query_info refuses it. It opens only when
> the disc's track numbers are valid and it has a pregap. The audio-track check is not used for it because libcdio's
> Linux driver rejects track numbers below the first track. Without a pregap it is now refused, instead of passing
> libcdio-paranoia's -402 on as a sector. On a test image with a 10 s pregap, this revision returned the same
> 1,764,000 bytes of pregap audio as master; the posted patch refused that name.
>
> Retested on the original USB drive and 13-track disc: invalid names fail at once, the listing is unchanged, and the
> PCM of all 13 tracks is identical to direct cd-paranoia reads.
>
> New string: "Error from “libcdio” on drive %s".
>
> Thanks for the review!

## Merge-request description (replaces the current one)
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
> - on a USB drive with a 13-track disc: bad names fail at once, and the PCM of all 13 tracks matches direct
>   cd-paranoia reads;
> - with a simulated libcdio driver: discs numbered from above 1, mixed-mode discs, bad track-number ranges and bad
>   sector ranges;
> - with a disc image that has a pregap: Track 0 returns the same audio as master.
