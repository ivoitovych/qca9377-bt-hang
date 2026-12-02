# GNOME gvfs merge request !369, "cdda: Refuse to open invalid and non-audio tracks": round 2 of the outside review (2026-12-02)

This round follows the request of 2026-11-30 and your round-1 answers. It covers what changed since, and the
replies. It ends with questions.

Files (public, single commit for the force-push on gvfs master `cb179822`):
- The commit: <https://github.com/ivoitovych/qca9377-bt-hang/blob/main/contributions/X1-gvfs-cdda-readahead/revision-369-20261202b/patches/squashed-0001-cdda-Refuse-to-open-invalid-and-non-audio-tracks.patch>
- Changes since round 1, in two steps:
  - from the 11-27 revision: `revision-369-20261202/patches/delta-from-20261127.diff`;
  - then the Track 0 exception: `revision-369-20261202b/patches/delta-from-d54a2c7a.diff`.

  Both are in the same directory tree.
- Tests and results: `revision-369-20261202b/tests/`, `results/tables.md`.

## 1. Changes from round 1
a. **`get_track_range()`:** it keeps both `CDIO_INVALID_TRACK` checks, and also requires
   `first >= CDIO_CD_MIN_TRACK_NO`, `first <= last` and `last <= CDIO_CD_MAX_TRACKS`. A listing can no longer produce a
   name the 1..99 parser refuses.
b. **`do_enumerate()`:** when the range is unknown it sets `first_track = 1; last_track = 0;`, with a comment, so the
   listing is empty on purpose.
c. **Commit message:**
   - `do_query_info()` "used the track count as its upper bound";
   - the `4294967297` / `sscanf` sentence is gone;
   - a sentence says that a disc numbered above 1 was not at hand, so listing and file info were checked on a
     simulated drive;
   - the refused numbers are "outside 1 to 99 or in the wrong order".
d. **Track 0, a narrow exception.** This is new since round 1; please look at it most closely.
   - **Who:** the author, after research on real discs.
   - **The rule for this fix:** it must not take away anything that works for users today. Offering something new,
     such as listing a hidden track, is a separate design change.
   - **What master does today:** libcdio-paranoia's track 0 is the pregap before track 1.
     - On a disc with audio there (hidden track one audio, for example Blur, *Think Tank*), a typed `gio cat` of
       `Track 0.wav` returns it.
     - On a disc without a pregap, the library answers −402, and master uses that as a sector.
   - **Measured on the simulated drive and on a BIN/CUE disc image** through the backend's own open, read, query and
     enumerate code:
     - master returns the 10 s pregap byte for byte;
     - `query_info` refuses Track 0 on master;
     - the listing never shows it.
   - **The change:** the parser's lowest number is now 0, and `Track 0.wav` opens only when
     `cdio_cddap_track_firstsector (drive, 0) >= 0` and the pregap's last sector is not below it (`has_pregap()`).
     - The audio flag is not checked for track 0: it describes track 1, and master did not check it.
     - Not listed. `query_info` is unchanged, so it still refuses Track 0, as on master.
     - Without a pregap, Track 0 is refused.
   - **Commit message:**
     - it adds "Track 0, which libcdio-paranoia uses for the pregap before track 1, still opens when the disc has one,
       as before; it is not listed.";
     - "Track 0 opens too" now reads "Track 0 opens too, at that error code when the disc has no pregap before
       track 1".

## 2. Tests (simulated drive and disc image, in containers)
Sources compared: master, the posted patch, the 11-27 revision, the 12-02 revision and the new one.
- **All earlier cases** (183 rows) are unchanged.
- **New cases:**
  - each range sentinel alone and both together;
  - first track 0, last track 100, first > last: refused, with an empty listing. The 11-27 revision still opened
    first-0 and last-100;
  - negative and inverted sector ranges: refused with an error, paranoia never started;
  - a one-sector track reads;
  - durations through the backend's real `fetch_metadata()`.
- **Track 0** with a pregap of 750 sectors, of 1 sector, and on a disc numbered from 2: master and the new revision
  read the same PCM. The posted patch and the earlier revisions refuse it. Without a pregap: master opens at −402,
  and every revision refuses.
- **Builds:** `--werror`, 0 warnings, on master (Ubuntu 26.04), on tag 1.54.4 and on Ubuntu's 1.54.4-0ubuntu1~24.04.5.
- **A finding outside this merge request:** `fetch_metadata()` gives 0 s durations to tracks numbered above the track
  count. libcdio's `cdio_get_track_sec_count()` takes only 1..count. It is the same on master; it is a separate issue.
- **Not run:** this revision on a real drive, a real disc with a pregap, and gvfs's CI job.

## 3. The replies, round 2 text
> **Note 1.** Done. Both the first and the last track number are now checked against CDIO_INVALID_TRACK, and the
> range must lie within 1 to 99.

> **Note 2.** Done. The check is one helper, is_audio_track(), shared by do_open_for_read() and do_query_info(). The
> existing "The file does not exist or isn’t an audio track" message covers both cases.

> **Note 3.** Done. The sector lookup failure now has its own string, "Error from “libcdio” on drive %s", with a
> translator comment. The "paranoia" string stays on the failed read in do_read().

> **Note 4.** I went with supporting a first track other than 1, everywhere. IEC 60908:1999, clause 17.5.1, lets
> track numbering continue across the discs of a multi-disc program, and MMC says the first track number is not
> required to be one. libcdio-paranoia already indexes its track table by track number minus the first track, and
> fetch_metadata() builds its list from the first track.
>
> do_enumerate() now lists from the first to the last track number, and set_info_for_track() indexes the metadata
> from the first track. On a simulated disc numbered 2 to 4, master could read Track 4 by name but left it out of the
> listing and gave Track 2 the metadata of track 3; with the revision all three are listed, each with its own
> metadata. A disc numbered 1 to 3 behaves as before. I have no physical disc whose first track is above 1, so that
> case is tested with a simulated drive only.

**With the force-push:**
> Force-pushed: rebased on current master, and the commit now covers the four review notes.
> One more case: Track 0, which libcdio-paranoia uses for the pregap before track 1 (where some discs hide a
> recording), still opens when the disc has such a pregap, as on master; it is not listed. On a disc without one it
> is refused, where master used libcdio's error code as a sector.
> New string: "Error from “libcdio” on drive %s".
> Thanks for the review!

## 4. Questions
1. **The Track 0 exception:**
   - Is it correct?
   - Is it the narrowest way to keep what works today?
   - Is anything about it likely to trouble the maintainer: an unlisted name that opens, the skipped audio flag, or
     `query_info` refusing what open accepts (as on master)?
2. **`has_pregap()`:** can `cdio_cddap_track_firstsector (drive, 0)` or the last sector be wrong in a way that lets
   Track 0 read garbage or hang?
   - For example on a disc with an unusable TOC, or a CD-i Ready disc with data in the pregap. Master would read the
     same there.
3. **The range bounds in `get_track_range()`:** are they right, and is any real disc refused by them?
4. **The commit message:** is it accurate after these changes?
   - Its last paragraph ("With this change, Track 0, 14, 99, 257 and 1junk fail at once …") was observed on the
     posted build on a real 13-track disc. Should the author rerun this build on the drive, or reword it?
5. **The replies and the force-push comment:** is the Track 0 sentence clear, and is anything missing or too long?
6. **Is anything else missing before the push?**
