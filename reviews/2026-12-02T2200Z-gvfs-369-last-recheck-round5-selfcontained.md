# GNOME gvfs merge request !369, "cdda: Refuse to open invalid and non-audio tracks": last recheck before the push (round 5, 2026-12-02)

**This document is self-contained.** It repeats the background, the bug, the posted patch and the maintainer's
review. It then gives:
- what the outside reviews and the research established;
- the final commit, in full;
- all tests, including a real-drive run of this exact commit;
- the texts the author will post.

**Since round 4:**
- **Round 4's verdict:** all five reviewers said push this commit unchanged.
- **The commit:** the same as in round 4, `f11b5795`. It will be rebased onto the current GNOME master, whose newer
  commits touch only translation files.
- **Changed in the texts of §9:**
  - **The force-push comment** gives the disc-image result once, with the byte count, instead of twice.
  - **The force-push comment and the merge-request description** say the PCM of all 13 tracks is identical to
    direct cd-paranoia reads. The audio data was compared, not whole WAV files with their headers.
- **Corrected in this document's own record,** as round-4 reviewers pointed out:
  - §5 now limits "only on the direct open" to the refusals;
  - §6 b names the one `query_info` message that changes against master;
  - §6 describes the duration issue in general terms;
  - §8 says which revision opened the six bad-range Track 0 cases.

**What is asked of you:** your verdict on the push, and anything you think should be corrected, in the code, the
commit message, the tests or the texts of §9. Earlier rounds are context, not a limit. If you see something they
missed, or disagree with a recorded decision, say so.

## 1. Background: why gvfs, and how this bug came up

GNOME's virtual file system, gvfs, serves audio CDs through its `cdda` backend (`daemon/gvfsbackendcdda.c`). Each
track appears as a WAV file, `cdda://sr0/Track N.wav`, read through libcdio and its paranoia library. Players such as
Totem, and anything that uses `gio`, read audio CDs this way.

- **The first bug, now fixed upstream.** On an Ubuntu 24.04 laptop with a USB DVD drive (ASUS SDRW-08D2S-U), an audio
  CD played in Totem stopped for about 3 seconds every 16 seconds.
  - **Traced with:** GStreamer debug output, `strace` of `gvfsd-cdda`, and `usbmon`.
  - **Cause:** paranoia's read-ahead of 1200 sectors (16 s of audio), refilled synchronously while the player waits.
  - **Fix:** merge request !368, "cdda: Limit paranoia read-ahead to avoid playback stalls", **merged on 2026-11-26**
    by the maintainer, Ondrej Holy, as `cb179822b576`. It closed issue #893.
- **This bug, found while that fix was under review.** An outside reviewer of the read-ahead change noticed that
  `do_open_for_read()` accepts a track that is not on the disc. The author reproduced it on the laptop and filed it
  separately as issue #894, with its own merge request, !369.

The motivation is plain: a desktop used every day, and a habit of fixing what is found, upstream,
with evidence, in the form the maintainers can apply.

## 2. The bug (issue #894)

With a 13-track audio CD in the USB drive, on Ubuntu 24.04 (gvfs 1.54.4, libcdio 2.1.0, libcdio-paranoia
10.2+2.0.1):

- `gio cat 'cdda://sr0/Track%2099.wav' > /dev/null` kept the backend busy, with the drive active, for more than five
  minutes, until it was stopped.
- `gio cat 'cdda://sr0/Track%20257.wav' > 257.wav` wrote the audio of track 1.
- `Track 0.wav` opened too.

**Mechanism, read in the source (the same on gvfs master):**
- `do_open_for_read()` passes whatever number `sscanf("Track %d.wav")` finds in the name to libcdio without checking
  it.
- For a track that is not on the disc, libcdio returns a negative error code (-401) where a sector number is
  expected, and paranoia is sent there.
- libcdio's `track_t` is 8 bits wide, so 257 becomes 1.
- Nothing checks that the track is an audio track, so the data tracks of a mixed-mode disc would open too.
- `do_query_info()` has a check, but against the track *count* (`track_num > drive->tracks`), not the track numbers.

## 3. The merge request as posted (2026-11-07)

**Its description, in short:** refuse track names whose number has a sign or trailing characters, or is above 99;
open only audio tracks between the disc's first and last track numbers.

**The patch:**
- **Parsing:** `g_ascii_string_to_unsigned()` on the text between `Track ` and `.wav` (1 to 99; leading zeros still
  work).
- **Opening:** `do_open_for_read()` refuses a number outside the disc's first and last track numbers, or a non-audio
  track.
- **A bad sector range** from libcdio fails with an error instead of a read.
- **Two leaks fixed** on the way: a `GError` never freed on the failure path, and the parser's copy of the name.

**Tested as posted:**
- **On the laptop** (13-track disc, both gvfs patches on Ubuntu's 1.54.4):
  - refused at once with "No such file": `-2`, `0`, `14`, `99`, `100`, `255`, `256`, `257`, `4294967297`, `1junk`,
    `+1`, and the name `Track 1.wav.wav`;
  - read as before: `1` to `13`; `01` and `0001` read track 1, `0011` reads track 11;
  - `gio info` refuses `Track 1junk.wav`, and `gio list` is unchanged.
- **On a simulated drive.** A test program compiles the backend's own code, from `get_track_num_from_name()` to
  `do_seek_on_read()`, against a fake libcdio driver. It opens one track of a simulated disc and reads it to the end:

| Disc | Opened | master | as posted |
|---|---|---|---|
| tracks 2–4 | Track 4.wav | reads | reads |
| tracks 97–99 | Track 99.wav | reads | reads |
| tracks 2–4 | Track 1.wav | opens sectors -401 to -401 | refused |
| tracks 2–4 | Track 5.wav | opens sectors 4500 to -401 | refused |
| tracks 1–3 | Track 3.wav | reads | reads |
| tracks 1–3, track 3 data | Track 3.wav | opens it | refused |
| tracks 1–3, track 3 data | Track 2.wav | reads | reads |

"reads" means all 3,528,000 bytes of the track, then end of file. The description said the bounds are the first and
last track numbers, not the count, "because a disc may number its tracks from above 1, and master reads such tracks".

## 4. The maintainer's review (Ondrej Holy, 2026-11-26), verbatim

1. On `daemon/gvfsbackendcdda.c`, at the new lines 627 to 629:

   ```c
   +  /* Only audio tracks on the disc can be opened */
   +  if (track_num == -1 || last_track == CDIO_INVALID_TRACK ||
   ```

   > It would be good to check CDIO_INVALID_TRACK also for first_track

2. At the new lines 629 to 631:

   ```c
   +  if (track_num == -1 || last_track == CDIO_INVALID_TRACK ||
   +      track_num < first_track || track_num > last_track ||
   +      !cdio_cddap_track_audiop (cdda_backend->drive, track_num))
   ```

   > do_query_info() still validates only track_num > drive->tracks, so it would be good to share this check between
   > both

3. At the new lines 646 to 648:

   ```c
   +      g_vfs_job_failed (G_VFS_JOB (job), G_IO_ERROR, G_IO_ERROR_FAILED,
   +                        /* Translators: paranoia is the name of the cd audio reading library */
   +                        _("Error from “paranoia” on drive %s"), cdda_backend->device_path);
   ```

   > This failure comes from the libcdio, not from paranoia

4. At old line 619 / new line 624 and the new line 625:

   ```c
      track_num = get_track_num_from_name (job->filename);
   -  if (track_num == -1)
   +  first_track = cdio_get_first_track_num (cdda_backend->drive->p_cdio);
   ```

   > If the first track really need not be 1, then do_enumerate() and set_info_for_track() needs to be changed as
   > well.

5. General:

   > Looks ok, except for the mentioned.

Notes 1 to 3 are direct. Note 4 is a choice: support a first track above 1 everywhere, or keep the assumption that
tracks start at 1 and drop `first_track` from the check. That needed facts before code.


## 5. What the first outside round and the research established

**Round 1** (five reviewers, on the revision of 2026-11-27). All five agreed:
- support a first track above 1 everywhere;
- keep one message ("The file does not exist or isn’t an audio track") in `do_query_info()`;
- list nothing when the range is unknown, rather than `1..count`;
- leave `set_info_for_track()` looking up the first track directly.

The changes they asked for are in §6 a–c.

**The standard for note 4.** IEC 60908:1999 (the audio-CD standard), clause 17.5.1, defines the track number (TNO):
"The track numbering shall start with the value 01 and shall increment by one. In the case of a program stored on
several discs, the numbering may be continued." MMC says the first track number "is not required to be one".
libcdio-paranoia indexes its table by track number minus the first track. The earlier draft cited ECMA-130, which
covers CD-ROM; that citation is dropped.

**Research on real discs.** The question was whether the stricter checks take away audio that anyone plays today.
Five outside researchers answered, from source code, standards and published reports. Nothing was tested on
hardware by them.
- **Nothing the GNOME listing shows today is lost.** Today `do_enumerate()` lists only audio tracks, and
  `do_query_info()` refuses data tracks. gvfsd-fuse calls `g_file_query_info()` before it opens, so players that go
  through the FUSE mount never reach the unchecked open. So the refusals that could take away audio (data tracks,
  Track 0) concern only a direct GIO open of a typed name, for example `gio cat`. Listing and file info change too, but
  only on discs numbered above 1, where they are corrected.
- **Discs numbered above 1 exist.** Disc 2 of a 1991 two-CD Messiaen set (MCA Classics) reports tracks 11–20; a
  user posted `cdrecord -toc` and `cd-paranoia -Q` output. Lunar, *There Is No 1* (2000), starts at track 2. Today
  such discs list wrongly or not at all, and the revision lists their real numbers.
- **Hidden track one audio (HTOA) is real.** Some pressed discs carry a recording in the pregap before track 1, for
  example Blur, *Think Tank*. K3b's "hide first track" and cdrdao can burn it too.
  - libcdio-paranoia's track 0 is exactly that pregap: `cdda_track_firstsector(d, 0)` = 0 and
    `cdda_track_lastsector(d, 0)` = track 1's start − 1, or error −402 when track 1 starts at 0.
  - So on master a typed `Track 0.wav` returns the hidden recording on a drive that can read the pregap. Tests on a
    disc image confirmed it byte for byte (§8).
  - No desktop file layer lists it (KDE `audiocd:/`, GStreamer, VLC); rippers do (cd-paranoia, dBpoweramp, whipper,
    XLD).
- **Audio flagged as data** exists on some copy-protected discs of about 2001 (MediaCloQ). Today such tracks are
  already absent from the listing and refused by `query_info`. A disc whose only tracks are flagged as data does not
  mount at all: `cdio_cddap_open()` returns −403.
- **Out-of-sequence numbering** (gaps, duplicates, descending numbers, non-BCD numbers, a session that restarts):
  - no real disc was found by four researchers;
  - IEC 60908, MMC and the CD-R standards forbid it;
  - cdrdao, cdrecord and libburn write consecutive numbers;
  - on Linux, libcdio reads only the first and last numbers and asks the drive for every number between them, so it
    could not present such a disc anyway.
- **TOC values outside 1..99, first > last, negative or inverted sector ranges:** no playable disc was found.
  libcdio-paranoia's `FixupTOC()` already resets a negative start to 0.

**The author's rule for this fix:** it must not take away anything that works for users today. Offering something
new, such as listing a hidden track, is a separate design change. Hence the narrow Track 0 exception in §6 d.


## 6. The final changes, against the maintainer's review of 2026-11-26

a. **Note 1, and range bounds.**
   - `get_track_range()` checks both the first and the last track number against `CDIO_INVALID_TRACK`.
   - It also requires `first >= CDIO_CD_MIN_TRACK_NO`, `first <= last` and `last <= CDIO_CD_MAX_TRACKS`: 1 to 99 are
     the valid disc track numbers.
b. **Note 2.**
   - One helper, `is_audio_track()`, is shared by `do_open_for_read()` and `do_query_info()` for numbered tracks.
   - `do_query_info()`'s failure paths now use `g_vfs_job_failed()`, so the `GError`s they allocated and never freed
     are gone.
   - The error code stays `G_IO_ERROR_NOT_FOUND`. Against master, one message changes: a track number outside the
     disc (for example Track 14 of 13) now gets the existing "The file does not exist or isn’t an audio track"
     instead of "File doesn’t exist".
c. **Note 3.** The sector lookup failure has its own string, "Error from “libcdio” on drive %s", with a translator
   comment. The "paranoia" string stays on the failed read in `do_read()`.
d. **Note 4.**
   - `do_enumerate()` lists from the first to the last track number. When the range is unknown it sets
     `first_track = 1; last_track = 0;` and lists nothing.
   - `set_info_for_track()` indexes the metadata list by the offset from the first track, as `fetch_metadata()` builds
     it.
e. **Track 0, a narrow exception kept from master.**
   - **The parser:** it accepts 0 to 99.
   - **`has_pregap()`:** Track 0 opens only when `get_track_range()` succeeds, `cdio_cddap_track_firstsector (drive, 0)
     >= 0`, and the pregap's last sector is not below it. That is libcdio-paranoia's initial pregap before the first
     track, sectors 0 to (first track's start − 1).
   - **The audio flag is not checked for track 0.** On Linux, `cdio_get_track_format(0)` is below the first track, so
     `cdio_cddap_track_audiop(drive, 0)` is false. Requiring it would refuse every pregap. This is also why
     `query_info` refuses Track 0 on master.
   - **Unchanged from master:** Track 0 is not listed, and `do_query_info()` refuses it.
   - **Refused:** Track 0 without a pregap, or on a disc whose track numbers are unusable.

**Decided after round 2 and the cross-review:**
- one commit; Track 0 stays in it, because a first commit that refused it would reintroduce a measured regression;
- the `Fixes:` work-item trailer, the form with which !368 closed #893;
- no clamping of a last track above 99;
- the empty-listing idiom and the redundant last-sector comparison are kept.

**Decided after round 3 and its cross-review** (all five: push, no functional change):
- **The comments:** the `has_pregap()` comment no longer says "as before", since the valid-range requirement is
  new. The comment before `is_audio_track()` now reads "Only accept audio tracks within the disc's track-number
  range. The first track number need not be 1."
- **The commit message:**
  - the parser accepts "0 to 99";
  - a clearer Track 0 sentence for master ("its sector lookup also returns an error code");
  - "Keep direct reads of Track 0 … when the disc has valid track numbers and such a pregap" instead of "as before";
  - the last paragraph describes this commit's real-drive run.
- **Note 4:** master never showed the durations of a 5–7 disc, because it listed nothing on such a disc.
- **The force-push comment** ends with the measured Track 0 result.
- **The sentence offering to drop Track 0 is omitted** (four of five).
- **Not adopted:** an audio check of the first track in `has_pregap()` (it would refuse Track 0 when the first track
  is data). There is no known disc and no change from master, and the reviewer who proposed it withdrew it. It is
  left to a disc-image experiment.

**Left out of this merge request, and recorded for later:**
- wrong durations from `cdio_get_track_sec_count()` on discs numbered above 1:
  - it checks the track number against the track count, so numbers above the count get 0 s;
  - from libcdio 2.3.0 on, the track whose number equals the count also runs to the lead-out;
- libcdio-paranoia's `FixupTOC()` testing track formats by table index (a library issue);
- sizes computed from unchecked sector ranges in `set_info_for_track()`;
- the basename-only path parsing;
- the remaining `GError` leaks elsewhere;
- listing the hidden pregap as a feature.

## 7. The final commit, in full (one commit for the force-push, on gvfs master `cb179822`)

```diff
From f11b579529bda31063329b424859fdde1461c40d Mon Sep 17 00:00:00 2001
From: Iaroslav Voitovych <yaroslav.voytovych@gmail.com>
Date: Fri, 6 Nov 2026 22:29:54 +0100
Subject: [PATCH] cdda: Refuse to open invalid and non-audio tracks

With a 13-track disc in a USB drive, `gio cat` of Track 99.wav kept
the drive busy for more than five minutes until it was stopped, and
Track 257.wav returned track 1.

do_open_for_read() passes whatever number sscanf() finds in the file
name to libcdio without checking it. For a track that is not on the
disc, libcdio returns a negative error code where a sector number is
expected, and the first read that needs disc data sends paranoia
there. libcdio's track number is 8 bits wide, so 257 becomes 1.
Track 0 opens too; when the disc has no initial pregap, its sector
lookup also returns an error code. Nothing checks that a track is
audio either, so the data tracks of a mixed-mode disc would open as
well.

Parse the number with g_ascii_string_to_unsigned(), accepting 0 to 99
without signs or trailing characters. Leading zeros still work:
Track 01.wav is track 1. query_info uses the same parser, so a name
such as Track 1junk.wav, which it treated as track 1, is now refused
there too.

Open only audio tracks between the disc's first and last track
numbers; the first need not be 1. Check this in one helper shared
with do_query_info(), which used the track count as its upper bound.
Reject track access when libcdio cannot report the first or last
track number, or they are outside 1 to 99 or in the wrong order. If
libcdio still reports a bad sector range, fail with an error naming
libcdio instead of reading.

Keep direct reads of Track 0, which libcdio-paranoia uses for the
initial pregap before the first track, when the disc has valid track
numbers and such a pregap. It remains unlisted, and query_info still
refuses it. On a disc image with an initial pregap, it returns the
same audio as master.

As the first track need not be 1, list the tracks from the first to
the last track number in do_enumerate(), and look up the metadata of a
track by its offset from the first track in set_info_for_track(). A
disc numbered above 1 was not at hand, so listing and file info were
checked against a simulated drive.

This also fixes leaks: the failure paths allocated GErrors they never
freed, and the parser did not free its copy of the name when the name
did not match.

On that 13-track disc, which has no initial pregap, Track 0, 14, 99,
257 and 1junk fail at once with "No such file", and Track 1 to 13
read as before.

Fixes: https://gitlab.gnome.org/GNOME/gvfs/-/work_items/894
---
 daemon/gvfsbackendcdda.c | 117 ++++++++++++++++++++++++++++++---------
 1 file changed, 91 insertions(+), 26 deletions(-)

diff --git a/daemon/gvfsbackendcdda.c b/daemon/gvfsbackendcdda.c
index cb5f648e..5c56bc7b 100644
--- a/daemon/gvfsbackendcdda.c
+++ b/daemon/gvfsbackendcdda.c
@@ -446,18 +446,70 @@ do_unmount (GVfsBackend *backend,
 static int
 get_track_num_from_name (const char *filename)
 {
-  int n;
+  guint64 n;
   char *basename;
+  int track_num = -1;
 
   basename = g_path_get_basename (filename);
-  if (sscanf (basename, "Track %d.wav", &n) == 1 &&
+  if (g_str_has_prefix (basename, "Track ") &&
       g_str_has_suffix (basename, ".wav"))
     {
-      g_free (basename);
-      return n;
+      /* Parse only the number between "Track " and ".wav" */
+      basename[strlen (basename) - strlen (".wav")] = '\0';
+      if (g_ascii_string_to_unsigned (basename + strlen ("Track "), 10,
+                                      0, CDIO_CD_MAX_TRACKS, &n, NULL))
+        track_num = n;
     }
 
-  return -1;
+  g_free (basename);
+  return track_num;
+}
+
+/* Returns FALSE if libcdio can't tell the track numbers of the disc, or they
+ * are not valid disc track numbers: from 1 to 99 */
+static gboolean
+get_track_range (GVfsBackendCdda *cdda_backend,
+                 track_t *first_track,
+                 track_t *last_track)
+{
+  *first_track = cdio_get_first_track_num (cdda_backend->drive->p_cdio);
+  *last_track = cdio_get_last_track_num (cdda_backend->drive->p_cdio);
+
+  return *first_track != CDIO_INVALID_TRACK &&
+         *last_track != CDIO_INVALID_TRACK &&
+         *first_track >= CDIO_CD_MIN_TRACK_NO &&
+         *first_track <= *last_track &&
+         *last_track <= CDIO_CD_MAX_TRACKS;
+}
+
+/* Only accept audio tracks within the disc's track-number range. The first
+ * track number need not be 1. */
+static gboolean
+is_audio_track (GVfsBackendCdda *cdda_backend,
+                int track_num)
+{
+  track_t first_track, last_track;
+
+  return get_track_range (cdda_backend, &first_track, &last_track) &&
+         track_num >= first_track && track_num <= last_track &&
+         cdio_cddap_track_audiop (cdda_backend->drive, track_num);
+}
+
+/* Track 0 is libcdio-paranoia's initial pregap before the first track. It
+ * opens only when the disc has one and valid track numbers; it is not listed */
+static gboolean
+has_pregap (GVfsBackendCdda *cdda_backend)
+{
+  track_t first_track, last_track;
+  lsn_t first_sector;
+
+  if (!get_track_range (cdda_backend, &first_track, &last_track))
+    return FALSE;
+
+  first_sector = cdio_cddap_track_firstsector (cdda_backend->drive, 0);
+
+  return first_sector >= 0 &&
+         cdio_cddap_track_lastsector (cdda_backend->drive, 0) >= first_sector;
 }
 
 typedef struct {
@@ -608,7 +660,6 @@ do_open_for_read (GVfsBackend *backend,
                   const char *filename)
 {
   int track_num;
-  GError *error;
   ReadHandle *read_handle;
   GVfsBackendCdda *cdda_backend = G_VFS_BACKEND_CDDA (backend);
 
@@ -617,18 +668,30 @@ do_open_for_read (GVfsBackend *backend,
   read_handle = g_new0 (ReadHandle, 1);
 
   track_num = get_track_num_from_name (job->filename);
-  if (track_num == -1)
+
+  if (track_num == 0 ? !has_pregap (cdda_backend)
+                     : !is_audio_track (cdda_backend, track_num))
     {
-      error = g_error_new (G_IO_ERROR, G_IO_ERROR_NOT_FOUND, 
-                           _("No such file %s on drive %s"), job->filename, cdda_backend->device_path);
-      g_vfs_job_failed_from_error (G_VFS_JOB (job), error);
+      g_vfs_job_failed (G_VFS_JOB (job), G_IO_ERROR, G_IO_ERROR_NOT_FOUND,
+                        _("No such file %s on drive %s"), job->filename, cdda_backend->device_path);
       free_read_handle (read_handle);
       return;
     }
 
-
   read_handle->first_sector = cdio_cddap_track_firstsector (cdda_backend->drive, track_num);
   read_handle->last_sector = cdio_cddap_track_lastsector (cdda_backend->drive, track_num);
+
+  /* libcdio returns negative error codes on failure */
+  if (read_handle->first_sector < 0 ||
+      read_handle->last_sector < read_handle->first_sector)
+    {
+      g_vfs_job_failed (G_VFS_JOB (job), G_IO_ERROR, G_IO_ERROR_FAILED,
+                        /* Translators: libcdio is the name of the cd access library */
+                        _("Error from “libcdio” on drive %s"), cdda_backend->device_path);
+      free_read_handle (read_handle);
+      return;
+    }
+
   read_handle->sector_cursor = -1;
 
   read_handle->cursor = 0;
@@ -856,7 +919,9 @@ set_info_for_track (GVfsBackendCdda *cdda_backend, GFileInfo *info, int track_nu
   g_file_info_set_attribute_boolean (info, G_FILE_ATTRIBUTE_ACCESS_CAN_TRASH, FALSE);
   g_file_info_set_attribute_boolean (info, G_FILE_ATTRIBUTE_ACCESS_CAN_RENAME, FALSE); 
 
-  track = g_list_nth_data (cdda_backend->tracks, track_num - 1);
+  /* The list starts with the first track of the disc, which need not be 1 */
+  track = g_list_nth_data (cdda_backend->tracks,
+                           track_num - cdio_get_first_track_num (cdda_backend->drive->p_cdio));
   if (track) {
     if (track->title)
       g_file_info_set_attribute_string (info, "xattr::org.gnome.audio.title", track->title);
@@ -883,7 +948,6 @@ do_query_info (GVfsBackend *backend,
 {
   GVfsBackendCdda *cdda_backend = G_VFS_BACKEND_CDDA (backend);
   int track_num;
-  GError *error;
 
   //g_warning ("get_file_info (%s)", filename);
 
@@ -919,22 +983,15 @@ do_query_info (GVfsBackend *backend,
       track_num = get_track_num_from_name (filename);
       if (track_num == -1)
         {
-          error = g_error_new (G_IO_ERROR, G_IO_ERROR_NOT_FOUND, _("No such file"));
-          g_vfs_job_failed_from_error (G_VFS_JOB (job), error);
-          return;
-        }
-
-      if (track_num > cdda_backend->drive->tracks)
-        {
-          error = g_error_new (G_IO_ERROR, G_IO_ERROR_NOT_FOUND, _("File doesn’t exist"));
-          g_vfs_job_failed_from_error (G_VFS_JOB (job), error);
+          g_vfs_job_failed (G_VFS_JOB (job), G_IO_ERROR, G_IO_ERROR_NOT_FOUND,
+                            _("No such file"));
           return;
         }
 
-      if (! cdio_cddap_track_audiop (cdda_backend->drive, track_num))
+      if (! is_audio_track (cdda_backend, track_num))
         {
-          error = g_error_new (G_IO_ERROR, G_IO_ERROR_NOT_FOUND, _("The file does not exist or isn’t an audio track"));
-          g_vfs_job_failed_from_error (G_VFS_JOB (job), error);
+          g_vfs_job_failed (G_VFS_JOB (job), G_IO_ERROR, G_IO_ERROR_NOT_FOUND,
+                            _("The file does not exist or isn’t an audio track"));
           return;
         }
 
@@ -955,12 +1012,20 @@ do_enumerate (GVfsBackend *backend,
   GVfsBackendCdda *cdda_backend = G_VFS_BACKEND_CDDA (backend);
   GFileInfo *info;
   GList *l;
+  track_t first_track, last_track;
   int n;
 
   //g_warning ("enumerate (%s)", filename);
 
   l = NULL;
-  for (n = 1; n <= cdda_backend->drive->tracks; n++)
+  if (!get_track_range (cdda_backend, &first_track, &last_track))
+    {
+      /* List nothing if libcdio can't tell the track numbers */
+      first_track = 1;
+      last_track = 0;
+    }
+
+  for (n = first_track; n <= last_track; n++)
     {
       char *name;
 
-- 
2.43.0

```

## 8. Tests

**Simulated drive.** The backend's own code was compiled against a fake libcdio driver and run in containers on six
sources: master, the posted patch, three intermediate revisions, and this final one. The full matrix has 210 rows on
three trees. The final commit changes only comments against the one tested in round 3. It was rebuilt and the matrix
rerun with identical results. Against the revision before that, results are identical except the new Track 0 rows:
- **Opening:**
  - refused: Track 0 without a pregap, numbers not on the disc, 99, 257, a data track, and Track 1 and 5 on a disc
    numbered 2–4;
  - read in full: Track 4 on a 2–4 disc, 5 and 7 on a 5–7 disc, and 99 on a 97–99 disc.
- **Ranges libcdio reports:** an invalid first or last number (alone or both), first 0, last 100, first > last.
  Refused, with an empty listing.
- **Sector ranges:**
  - a negative start, a negative end or an inverted range is refused with `G_IO_ERROR_FAILED`, and paranoia is never
    started;
  - a one-sector track reads.
- **Listing and file info:** on discs numbered 2–4 and 5–7, and on mixed-mode discs, the listing shows the real
  numbers, with the metadata taken from the corresponding track entries. Durations through the real
  `fetch_metadata()` were checked as well; the duration issue of §6 is outside this change.
- **Track 0:**
  - **Valid pregap** (750 sectors, 1 sector, and a disc numbered from 2; also `Track 00.wav`): the same PCM as on
    master.
  - **A plausible 750-sector pregap on a disc with unusable track numbers** (each sentinel alone and both, first 0,
    last 100, first > last): refused, and paranoia is never started. Master, and the revision before the Track 0 range check was added, opened
    all six.
  - **Never listed.** `query_info` refuses it, as on master.
- **`query_info` codes and messages:** identical to the previous revision for bad names, Track 14, a data track and
  Track 0, so the leak fix changed no behaviour.

**Disc image.** A BIN/CUE image with 10 s of known bytes before track 1 was read through libcdio's image driver, with
the backend's own open, read, query and enumerate code. Master and this commit return the 1,764,000 pregap bytes,
identical to the image; tracks 1 and 2 are identical on every source.

**Builds.** `--werror`, cdda backend only, 0 warnings, on gvfs master (Ubuntu 26.04), tag 1.54.4 and Ubuntu's
1.54.4-0ubuntu1~24.04.5 (Ubuntu 24.04). It applies without fuzz, with or without !368. `git diff --check` is clean.


**Real drive, this exact commit** (2026-12-02).
- **Setup:**
  - the laptop's USB DVD drive (ASUS SDRW-08D2S-U), with a 13-track audio CD;
  - track 1 starts at sector 0, so the disc has no initial pregap: `cd-paranoia -Q` lists tracks 1–13, 300,793
    sectors;
  - the backend was built from Ubuntu's `1.54.4-0ubuntu1~24.04.5` with !368 and this commit;
  - the cases were run as the desktop user through `gio`.
- **`gio cat`, refused at once with "No such file", nothing read:** Track 0, 00, 14, 99, 100, 257, 4294967297, 1junk,
  +1 and −2.
- **`gio info`:** Track 0 and Track 14 are refused with "The file does not exist or isn’t an audio track".
- **`gio list -a 'standard::size,xattr::*'`:** Track 1 to 13, identical to the previous build's listing.
- **All 13 tracks read in full through `gio cat`.** For every track, the PCM is identical to a direct
  `cd-paranoia -w` read of the same track: 13 of 13. `Track 01.wav` returns the same PCM as `Track 1.wav`.
- **Not tested on a real drive:** a disc with a pregap (none at hand), a disc numbered above 1, a mixed-mode disc.

## 9. The texts the author will post
**Note 1:**
> Done. Both the first and the last track number are now checked against CDIO_INVALID_TRACK, and the range must lie
> within 1 to 99.

**Note 2:**
> Done. The check for numbered tracks is one helper, is_audio_track(), shared by do_open_for_read() and
> do_query_info(). The existing "The file does not exist or isn’t an audio track" message covers both cases.

**Note 3:**
> Done. The sector lookup failure now has its own string, "Error from “libcdio” on drive %s", with a translator
> comment. The "paranoia" string stays on the failed read in do_read().

**Note 4:**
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

**Force-push comment:**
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

**Merge-request description (replaces the current one):**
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

## 10. Questions
1. **Is this ready to push?** If not, what should change first?
2. **Anything you would correct or improve**, large or small: the code, the comments, the commit message, the tests,
   the replies, the force-push comment or the merge-request description. Disagreement with a decision in §6 is
   welcome too.
