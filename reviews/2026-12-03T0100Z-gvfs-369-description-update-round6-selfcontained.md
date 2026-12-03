# GNOME gvfs merge request !369, "cdda: Refuse to open invalid and non-audio tracks": recheck of the merge-request description update (round 6, 2026-12-03)

**This document is self-contained.** It repeats the background, the bug, the merge request as posted and the
maintainer's review.

**Where things stand:**
- **The commit is pushed.** After five outside review rounds, the last with all five reviewers saying "push, no
  changes", the author force-pushed it on 2026-12-03 (`5b722652`, on GNOME master `926dd3c`, §5).
- **The replies are posted:** the four replies to the maintainer's review notes, and the force-push comment (§6).
- **Still open: the merge-request description.** The texts approved in rounds 4 and 5 included a *replacement*
  description. Before posting it, the author noticed that it would delete real information from the description
  posted on 2026-11-07:
  - the link to the attached test program, which nothing else references;
  - the real-drive test list, the table, and how to run the program;
  - the statement that !368 and !369 are independent.

  The maintainer would see the description shrink without explanation.
- **The decision:** keep the posted description unchanged, and append an "Update after the review" section.
  - §7 gives the posted description word for word, and §8 the proposed append.
  - §9 checks every statement of the posted description against the pushed commit, and gives the evidence for the
    append.

**What is asked of you:** is the append accurate, complete and appropriate? Does anything in the posted description
become wrong or misleading with the pushed commit? Is anything else missing on the merge request? Anything else you
would correct is welcome too. Earlier rounds are context, not a limit.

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


## 5. The pushed commit (`5b722652`, on GNOME master `926dd3c`), in full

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

## 6. Already posted on the merge request (2026-12-03)

The four replies, each in the thread of the review note it answers, and the force-push comment, posted as a
separate comment on the merge request. The maintainer's fifth comment ("Looks ok, except for the mentioned.")
has no separate reply; the force-push comment answers it.
## Comment 1 of 5

Ondrej Holy, on `daemon/gvfsbackendcdda.c` at the new lines 627 to 629:

```c
+  /* Only audio tracks on the disc can be opened */
+  if (track_num == -1 || last_track == CDIO_INVALID_TRACK ||
```

> It would be good to check CDIO_INVALID_TRACK also for first_track

**Posted reply:**

```text
Done. Both the first and the last track number are now checked against CDIO_INVALID_TRACK, and the range must lie within 1 to 99.
```

---

## Comment 2 of 5

Ondrej Holy, at the new lines 629 to 631:

```c
+  if (track_num == -1 || last_track == CDIO_INVALID_TRACK ||
+      track_num < first_track || track_num > last_track ||
+      !cdio_cddap_track_audiop (cdda_backend->drive, track_num))
```

> do_query_info() still validates only track_num > drive->tracks, so it would be good to share this check between both

**Posted reply:**

```text
Done. The check for numbered tracks is one helper, is_audio_track(), shared by do_open_for_read() and do_query_info(). The existing "The file does not exist or isn’t an audio track" message covers both cases.
```

---

## Comment 3 of 5

Ondrej Holy, at the new lines 646 to 648:

```c
+      g_vfs_job_failed (G_VFS_JOB (job), G_IO_ERROR, G_IO_ERROR_FAILED,
+                        /* Translators: paranoia is the name of the cd audio reading library */
+                        _("Error from “paranoia” on drive %s"), cdda_backend->device_path);
```

> This failure comes from the libcdio, not from paranoia

**Posted reply:**

```text
Done. The sector lookup failure now has its own string, "Error from “libcdio” on drive %s", with a translator comment. The "paranoia" string stays on the failed read in do_read().
```

---

## Comment 4 of 5

Ondrej Holy, at old line 619 / new line 624 and the new line 625:

```c
   track_num = get_track_num_from_name (job->filename);
-  if (track_num == -1)
+  first_track = cdio_get_first_track_num (cdda_backend->drive->p_cdio);
```

> If the first track really need not be 1, then do_enumerate() and set_info_for_track() needs to be changed as well.

**Posted reply:**

```text
I went with using the disc's actual first track number for opening, querying, enumeration and metadata indexing. IEC 60908:1999, clause 17.5.1, lets track numbering continue across the discs of a multi-disc program, and MMC says the first track number is not required to be one. libcdio-paranoia already indexes its track table by track number minus the first track, and fetch_metadata() builds its list from the first track.

do_enumerate() now lists from the first to the last track number, and set_info_for_track() indexes the metadata from the first track. On a simulated disc numbered 2 to 4, master could read Track 4 by name but left it out of the listing and gave Track 2 the metadata of track 3; with the revision all three are listed, with the metadata taken from the corresponding track entries. A disc numbered 1 to 3 behaves as before. I have no physical disc whose first track is above 1, so that case is tested with a simulated drive only.

Separate and not changed here: cdio_get_track_sec_count() checks the track number against the track count, so durations can still be wrong on a disc numbered above 1. On a simulated disc numbered 5 to 7, tracks 5 and 6 get 0 s. Master computed the same values but never showed them, because it listed nothing on such a disc.
```

---

## Comment 5 of 5

Ondrej Holy, general comment:

> Looks ok, except for the mentioned.

**Posted as a separate comment on the merge request (the force-push comment):**

```text
Force-pushed: rebased on current master, and the commit now covers the four review notes.

One case you have not seen yet: Track 0. libcdio-paranoia maps it to the initial pregap before the first track, where some discs hide a recording. As on master, Track 0 is not listed and query_info refuses it. It opens only when the disc's track numbers are valid and it has a pregap. The audio-track check is not used for it because libcdio's Linux driver rejects track numbers below the first track. Without a pregap it is now refused, instead of passing libcdio-paranoia's -402 on as a sector. On a test image with a 10 s pregap, this revision returned the same 1,764,000 bytes of pregap audio as master; the posted patch refused that name.

Retested on the original USB drive and 13-track disc: invalid names fail at once, the listing is unchanged, and the PCM of all 13 tracks is identical to direct cd-paranoia reads.

New string: "Error from “libcdio” on drive %s".

Thanks for the review!
```

---


## 7. The merge-request description as posted on 2026-11-07, word for word

```markdown
Fixes #894

Refuse track names whose number has a sign or trailing characters or is above 99, and open
only audio tracks between the disc's first and last track numbers.

Tested with Ubuntu 24.04's gvfs 1.54.4 and both cdda patches, a 13-track disc in an ASUS
SDRW-08D2S-U USB drive, `gio cat 'cdda://sr0/Track%20<n>.wav'`:

- refused at once with "No such file", for `<n>` = `-2`, `0`, `14`, `99`, `100`, `255`,
  `256`, `257`, `4294967297`, `1junk`, `+1`, and the name `Track 1.wav.wav`;
- read as before: `1` to `13`; `01` and `0001` read track 1, `0011` reads track 11;
- `gio info` refuses `Track 1junk.wav`; `gio list` is unchanged.

The bounds are the disc's first and last track numbers rather than the track count, because
a disc may number its tracks from above 1, and master reads such tracks. The attached test
program checks this. It compiles the backend's own code, from `get_track_num_from_name()` to
`do_seek_on_read()`, against a fake libcdio driver, opens one track of a simulated
three-track disc and reads it to the end. With libcdio 2.2.0 and libcdio-paranoia
10.2+2.0.2:

| Disc | Opened | master | this patch |
|---|---|---|---|
| tracks 2–4 | Track 4.wav | reads | reads |
| tracks 97–99 | Track 99.wav | reads | reads |
| tracks 2–4 | Track 1.wav | opens sectors -401 to -401 | refused |
| tracks 2–4 | Track 5.wav | opens sectors 4500 to -401 | refused |
| tracks 1–3 | Track 3.wav | reads | reads |
| tracks 1–3, track 3 data | Track 3.wav | opens it | refused |
| tracks 1–3, track 3 data | Track 2.wav | reads | reads |

"reads": all 3,528,000 bytes of the track's audio as expected, then end of file.

On master the patch builds without warnings. It also applies cleanly to gnome-46, -47, -49
and -50.

Test program: [gvfs-cdda-track-test.py](/uploads/fc2a0287cabeeca50d0265b12f442889/gvfs-cdda-track-test.py). Run it from a gvfs checkout, with an
unpacked libcdio source tree of the installed version, for example
`python3 gvfs-cdda-track-test.py daemon/gvfsbackendcdda.c ../libcdio-2.2.0 2 4` (tracks 2 to
4, open Track 4.wav); `--data 3` makes track 3 a data track.

Independent of !368 (#893): either can be merged alone, and they apply in either order.
```

## 8. The proposed update, to be appended at the end of the posted description

```markdown

---

**Update after the review (force-push of 2026-12-03)**

The commit now also covers the four review notes:
- the first and last track numbers are both checked against CDIO_INVALID_TRACK, and must lie within 1 to 99;
- one helper, is_audio_track(), is shared by do_open_for_read() and do_query_info();
- the sector lookup failure has its own string, "Error from “libcdio” on drive %s";
- do_enumerate() lists from the first to the last track number, and set_info_for_track() indexes the metadata from the first track;
- the GError leaks in do_query_info()'s failure paths are fixed too.

Track 0 is libcdio-paranoia's initial pregap before the first track. It still opens as on master when the disc has a pregap and valid track numbers, and it stays unlisted. On a disc without a pregap, such as the 13-track disc above, it is refused.

Retested with this commit on the same drive and 13-track disc: invalid names fail at once, and the PCM of all 13 tracks is identical to direct cd-paranoia reads. The attached program covers the open path. Listing, file info and Track 0 were tested with an extended version of it and with a BIN/CUE disc image. The commit still applies cleanly to gnome-46, -47, -49 and -50.
```

## 9. Checks behind §7 and §8

**Each statement of the posted description (§7), against the pushed commit:**

| Posted statement | Still true? | Evidence |
|---|---|---|
| Refuses a sign, trailing characters, numbers above 99; opens only audio tracks between first and last | Yes. The parser now also accepts 0, which is the Track 0 pregap exception explained in the append. | The commit (§5) |
| The real-drive list: refused at once, for `-2`, `0`, `14`, `99`, `100`, `255`, `256`, `257`, `4294967297`, `1junk`, `+1`, `Track 1.wav.wav` | Yes, on that disc: it has no pregap, so Track 0 is refused. Rerun with the pushed commit: `-2`, `0`, `00`, `14`, `99`, `100`, `257`, `4294967297`, `1junk`, `+1`, all refused at once. `255`, `256` and `Track 1.wav.wav` were not rerun; the parser refuses them by its 0..99 bound and its suffix check. | The real-drive run below |
| Read as before: `1` to `13`; `01`, `0001` → track 1; `0011` → track 11 | Yes. Rerun: tracks 1 to 13 read in full, PCM identical to `cd-paranoia`; `Track 01` equals `Track 1`. `0001` and `0011` were not rerun; leading zeros parse as before. | Real-drive run |
| `gio info` refuses `Track 1junk.wav`; `gio list` unchanged | Yes. Rerun: the listing is identical. `gio info` refuses bad names: `Track 0` and `Track 14` were rerun, `1junk` was not, and it fails in the same parser. | Real-drive run |
| Bounds are first and last track numbers; a disc may number from above 1 | Yes, and listing and metadata now follow it too (append). | The commit |
| The table (simulated drive) | Yes. Every row gives the same result with the pushed commit. | The test matrix of all revisions |
| Builds without warnings on master | Yes: `--werror`, 0 warnings. | Builds |
| Applies cleanly to gnome-46, -47, -49 and -50 | Yes. Rechecked on 2026-12-03 with the pushed commit, read-only: gnome-40, -42, -45, -46, -47, -49 and -50 all apply cleanly. | `git apply --check` per branch |
| The attached test program and how to run it | Still valid for the open path. It is the version posted on 2026-11-07; the newer cases were tested with an extended version (append). | — |
| Independent of !368 | !368 is merged (`cb179822`). The pushed commit sits on a master that contains it. | GNOME master |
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

## 10. Questions
1. **Is the append (§8) accurate and complete,** and right to add instead of replacing the description?
2. **Does any statement of the posted description (§7) become wrong or misleading** with the pushed commit? For
   example "Independent of !368 … apply in either order", now that !368 is merged.
3. **Should the append change in wording or length,** or mention anything else? For example the 0 s durations on
   discs numbered above the track count, which the note-4 reply already discloses.
4. **Is anything else missing on the merge request,** given the replies and the force-push comment already posted
   (§6)?
5. **Anything else** you would correct.
