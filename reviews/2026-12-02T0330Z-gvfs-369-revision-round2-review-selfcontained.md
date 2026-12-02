# GNOME gvfs merge request !369, "cdda: Refuse to open invalid and non-audio tracks": the revision after the maintainer's review, round 2 of an outside review (2026-12-02)

**This document is self-contained.** It repeats the background, the bug, the posted patch and the maintainer's
review. It then gives what changed after the first outside round and after research on real discs, the full
revised commit, the tests including a run on a real drive, and the proposed replies. It ends with questions.

**Nothing has been pushed or posted yet.** The author pushes and replies once the review rounds find nothing more.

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
  through the FUSE mount never reach the unchecked open. Every difference is on the direct GIO open of a typed name,
  for example `gio cat`.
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

## 6. Changes since the review of 2026-11-26

a. **Note 1, and range bounds.**
   - `get_track_range()` checks both the first and the last track number against `CDIO_INVALID_TRACK`.
   - It also requires `first >= CDIO_CD_MIN_TRACK_NO`, `first <= last` and `last <= CDIO_CD_MAX_TRACKS`, so a listing
     never produces a name that the 1..99 parser refuses.
b. **Note 2.** One helper, `is_audio_track()`, is shared by `do_open_for_read()` and `do_query_info()`. The latter's
   separate "File doesn’t exist" branch is gone; the existing combined message covers both cases.
c. **Note 3.** The sector lookup failure has its own string, "Error from “libcdio” on drive %s", with a translator
   comment. The "paranoia" string stays on the failed read in `do_read()`.
d. **Note 4.**
   - `do_enumerate()` lists from the first to the last track number. When the range is unknown it sets
     `first_track = 1; last_track = 0;` and lists nothing.
   - `set_info_for_track()` indexes the metadata list by the offset from the first track, as `fetch_metadata()` builds
     it.
e. **Track 0, a narrow exception (new in this round):**
   - **The parser:** the lowest accepted number is 0, so `Track 0.wav` and `Track 00.wav` parse as 0.
   - **`has_pregap()`:** track 0 opens only when `cdio_cddap_track_firstsector (drive, 0) >= 0` and the pregap's last
     sector is not below it. The audio flag is not checked for track 0: it describes track 1, and master did not
     check it.
   - **Unchanged:** Track 0 is not listed, and `do_query_info()` still refuses it, as on master.
   - **Without a pregap,** Track 0 is refused. Master used libcdio's error code as a sector there.

## 7. The revised commit, in full (one commit for the force-push, on gvfs master `cb179822`)

```diff
From d70ae23aa7b77e592d3df8919bc891b54f8e03fa Mon Sep 17 00:00:00 2001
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
Track 0 opens too, at that error code when the disc has no pregap
before track 1, and so would the data tracks of a mixed-mode disc.

Parse the number with g_ascii_string_to_unsigned(), which rejects
signs, trailing characters and numbers above 99. Leading zeros still
work: Track 01.wav is track 1. query_info uses the same parser, so a
name such as Track 1junk.wav, which it treated as track 1, is now
refused there too.

Open only audio tracks between the disc's first and last track
numbers; the first need not be 1. Check this in one helper shared
with do_query_info(), which used the track count as its upper bound.
Refuse a disc whose first or last track number libcdio cannot report,
or whose numbers are outside 1 to 99 or in the wrong order. If libcdio
still reports a bad sector range, fail with an error naming libcdio
instead of reading. Track 0, which libcdio-paranoia uses for the
pregap before track 1, still opens when the disc has one, as before;
it is not listed.

As the first track need not be 1, list the tracks from the first to
the last track number in do_enumerate(), and look up the metadata of a
track by its offset from the first track in set_info_for_track(). A
disc numbered above 1 was not at hand, so listing and file info were
checked against a simulated drive.

This also fixes two leaks: the failure path allocated a GError it
never freed, and the parser did not free its copy of the name when the
name did not match.

With this change, Track 0, 14, 99, 257 and 1junk fail at once with
"No such file", and Track 1 to 13 still read.

Fixes: https://gitlab.gnome.org/GNOME/gvfs/-/work_items/894
---
 daemon/gvfsbackendcdda.c | 102 +++++++++++++++++++++++++++++++--------
 1 file changed, 81 insertions(+), 21 deletions(-)

diff --git a/daemon/gvfsbackendcdda.c b/daemon/gvfsbackendcdda.c
index cb5f648e..894751ad 100644
--- a/daemon/gvfsbackendcdda.c
+++ b/daemon/gvfsbackendcdda.c
@@ -446,18 +446,64 @@ do_unmount (GVfsBackend *backend,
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
+ * are not valid ones: from 1 to 99, which get_track_num_from_name() accepts */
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
+/* Only audio tracks between the first and last track number of the disc exist,
+ * the first one need not be 1 */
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
+/* Track 0 is libcdio-paranoia's pregap before track 1. It is accepted only
+ * when the disc has one, as before; it is not listed */
+static gboolean
+has_pregap (GVfsBackendCdda *cdda_backend)
+{
+  lsn_t first_sector = cdio_cddap_track_firstsector (cdda_backend->drive, 0);
+
+  return first_sector >= 0 &&
+         cdio_cddap_track_lastsector (cdda_backend->drive, 0) >= first_sector;
 }
 
 typedef struct {
@@ -608,7 +654,6 @@ do_open_for_read (GVfsBackend *backend,
                   const char *filename)
 {
   int track_num;
-  GError *error;
   ReadHandle *read_handle;
   GVfsBackendCdda *cdda_backend = G_VFS_BACKEND_CDDA (backend);
 
@@ -617,18 +662,30 @@ do_open_for_read (GVfsBackend *backend,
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
@@ -856,7 +913,9 @@ set_info_for_track (GVfsBackendCdda *cdda_backend, GFileInfo *info, int track_nu
   g_file_info_set_attribute_boolean (info, G_FILE_ATTRIBUTE_ACCESS_CAN_TRASH, FALSE);
   g_file_info_set_attribute_boolean (info, G_FILE_ATTRIBUTE_ACCESS_CAN_RENAME, FALSE); 
 
-  track = g_list_nth_data (cdda_backend->tracks, track_num - 1);
+  /* The list starts with the first track of the disc, which need not be 1 */
+  track = g_list_nth_data (cdda_backend->tracks,
+                           track_num - cdio_get_first_track_num (cdda_backend->drive->p_cdio));
   if (track) {
     if (track->title)
       g_file_info_set_attribute_string (info, "xattr::org.gnome.audio.title", track->title);
@@ -924,14 +983,7 @@ do_query_info (GVfsBackend *backend,
           return;
         }
 
-      if (track_num > cdda_backend->drive->tracks)
-        {
-          error = g_error_new (G_IO_ERROR, G_IO_ERROR_NOT_FOUND, _("File doesn’t exist"));
-          g_vfs_job_failed_from_error (G_VFS_JOB (job), error);
-          return;
-        }
-
-      if (! cdio_cddap_track_audiop (cdda_backend->drive, track_num))
+      if (! is_audio_track (cdda_backend, track_num))
         {
           error = g_error_new (G_IO_ERROR, G_IO_ERROR_NOT_FOUND, _("The file does not exist or isn’t an audio track"));
           g_vfs_job_failed_from_error (G_VFS_JOB (job), error);
@@ -955,12 +1007,20 @@ do_enumerate (GVfsBackend *backend,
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

**Simulated drive.** Test programs compile the backend's own code against a fake libcdio driver. They ran in
containers on five sources: master, the posted patch, two earlier revisions, and this one.
- **Opening (the posted program's 18 cases, unchanged):** this revision gives the posted patch's results. Refused:
  Track 0 without a pregap, 4 on a disc of tracks 1–3, 99 and 257; a data track; Track 1 and 5 on a disc numbered
  2–4. Read in full: Track 4 on a 2–4 disc, 5 and 7 on a 5–7 disc, 99 on a 97–99 disc.
- **The ranges libcdio reports:**
  - an invalid first or last number (alone or both), first 0, last 100, first > last: refused, with an empty listing.
    An earlier revision with only the sentinel checks still opened first-0 and last-100.
  - negative first sector, negative last sector, last before first: refused with `G_IO_ERROR_FAILED`, and paranoia
    is never initialised or read.
  - a one-sector track reads 2352 bytes.
- **Listing and file info:**
  - **Disc numbered 2–4:** master lists Track 2 and 3, refuses Track 4, and gives Track 2 the metadata of track 3. The
    revision lists 2–4, each with its own metadata.
  - **Disc 5–7 and mixed-mode discs:** the same pattern.
  - **Through the backend's real `fetch_metadata()`** (durations; there is no CD-Text in the fake driver): the 2–4
    disc passes.
  - **A separate, pre-existing issue, not in this merge request:** on a 5–7 disc, tracks 5 and 6 get 0 s. libcdio's
    `cdio_get_track_sec_count()` accepts only 1..count. The same happens on master.
- **Track 0:**
  - with a pregap of 750 sectors, of 1 sector, and on a disc numbered from 2: master and this revision read the same
    PCM;
  - without a pregap: master opens sectors −402 to −402, and this revision refuses;
  - never listed, and `query_info` refuses it, as on master.

**Disc image.** A BIN/CUE image with 10 s of known bytes before track 1 (INDEX 00 at 0, INDEX 01 at 00:10:00) was read
through libcdio's image driver (libcdio-paranoia 10.2+2.0.2). The backend's own `do_open_for_read()`, `do_read()`,
`do_query_info()` and `do_enumerate()` ran against it.
- **Track 0:** master and this revision return the 1,764,000 pregap bytes, identical to the image. Earlier revisions,
  which refused Track 0, did not.
- **Tracks 1 and 2:** identical on every source.

**Builds.** `--werror`, cdda backend only, 0 warnings, on three trees:
- gvfs master (Ubuntu 26.04);
- tag 1.54.4 (Ubuntu 24.04);
- Ubuntu's `1.54.4-0ubuntu1~24.04.5` (Ubuntu 24.04).

The commit applies to 1.54.4 without fuzz, with or without !368.

**Not run:** gvfs's CI job (its image registry refused the test machine), `meson test` (no cdda coverage), and a real
disc with a pregap.

**Real drive (2026-12-02).**
- **Setup:**
  - the laptop's USB DVD drive (ASUS SDRW-08D2S-U), with the same 13-track audio CD;
  - track 1 starts at sector 0, so the disc has no pregap: `cd-paranoia -Q` lists tracks 1–13, 300,793 sectors;
  - the backend was built from Ubuntu's `1.54.4-0ubuntu1~24.04.5` with !368 and this commit, and compared with the
    previous build, which carries !368 and !369 as posted;
  - the cases were run as the desktop user through `gio`.
- **Listing (`gio list -a 'standard::size,xattr::*'`):** identical on both builds; Track 1 to 13.
- **`gio info`:**
  - Track 1 and 13: the same sizes on both builds (54,503,010 and 58,529,634 bytes).
  - Track 14, 0 and 00: refused on both builds.
    - **This build:** every one gets "The file does not exist or isn’t an audio track". The parser now accepts 0, so
      Track 0 reaches the shared check.
    - **The posted build:** "File doesn’t exist" for 14, and "No such file" for 0 and 00.
- **`gio cat`, refused at once** (0.02 s, nothing read) on both builds, with "No such file": Track 0, 00, 14, 99, 100,
  257, 4294967297, 1junk, +1 and −2. Track 0 is refused because this disc has no pregap.
- **`gio cat`, read in full:**
  - Track 1, Track 01 and Track 13 read completely;
  - the audio data is identical on both builds and identical to a direct `cd-paranoia -w` read of the same tracks
    (SHA-256 of the PCM: track 1 `dda8bb98…`, track 13 `a899d4ae…`).
- **Not tested on a real drive:** a disc with a pregap (none at hand), a disc numbered above 1, a mixed-mode disc.

## 9. The replies proposed (the author edits and posts them)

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

## 10. Questions
1. **The Track 0 exception.**
   - Is it correct, and the narrowest way to keep what works today?
   - Will any of these trouble the maintainer: an unlisted name that opens, the skipped audio flag, or `query_info`
     refusing what open accepts (as on master)?
2. **`has_pregap()`:** can its sectors be wrong in a way that makes Track 0 read garbage or hang?
   - For example: an unusable TOC, or a CD-i Ready disc with data in the pregap. Master reads the same there.
3. **The range bounds in `get_track_range()`:** are they right?
4. **The commit message:** is it accurate and of the right length?
5. **The replies and the force-push comment:** is the Track 0 sentence clear? Is anything missing or too long?
6. **Anything else** before the push?
