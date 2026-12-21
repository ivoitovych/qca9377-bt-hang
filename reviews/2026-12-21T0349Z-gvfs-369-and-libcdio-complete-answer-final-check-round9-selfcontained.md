# gvfs audio-CD backend and libcdio: the complete answer, for a final check (review round 9)

> **HELD, 2026-12-21: not given to reviewers.** The owner asked why a round starts while limits remain that we can
> still close ourselves. He is right: section 7.3 hands the reviewers our homework. This page is kept as written; a
> new request follows when the closable limits are closed.

Written 2026-12-21 03:49 UTC. Self-contained: all code, all test results and all texts to post are on this page.
Nothing here has been pushed, posted or opened.

## What we ask of you

This is meant to be the last round. Eight rounds have been made on this work; round 8 found no code defect, and
since then one line of code was added to the libcdio commit, on the strength of an experiment (section 3). We ask
for one of two answers on **each** of the seven pieces listed in section 9:

- **"No objection"**: you would push, open or post it exactly as it stands here; or
- **an objection**: what is wrong, and what would have to be true for you to withdraw it.

A preference or a remark that should not hold anything back is welcome too, marked as such, so that we can tell it
from an objection. Treat every statement here as a claim to check. If you checked a claim yourself, say against
which source.

## 1. Background

- **gvfs** is GNOME's virtual file system. Its `cdda` backend presents an audio CD as a folder of files named
  `Track 1.wav`, `Track 2.wav`, …, using the libraries libcdio and libcdio-paranoia.
- **The defect** (gvfs work item 894, ours): `do_open_for_read()` passed whatever number it found in the file name
  to the library unchecked. On a 13-track disc, opening `Track 99.wav` kept the drive busy for more than five
  minutes, and `Track 257.wav` returned track 1 (the library's track number is 8 bits wide).
- **The merge request** (!369, "cdda: Refuse to open invalid and non-audio tracks"). Its last pushed state is one
  commit of 2026-12-03.
- **"Track 0"** is libcdio-paranoia's name for the audio before the first track (the initial pregap, where some
  discs hide a track). gvfs opens `Track 0.wav` when asked by name and never lists it.
- **The first track of a disc need not be numbered 1.**
- **The maintainer's second review (2026-12-10)** asked for four things:
  1. `has_pregap()` should take the two sector values as arguments instead of looking them up again;
  2. "Not sure it is worth supporting the pregap, but ok, it is hidden on cds, so it can be hidden here as well,
     however, in that case I would also add support for `query_info` to make it a bit more usable.";
  3. "Can you please report the `cdio_get_track_sec_count` bug upstream?" (a libcdio function gvfs takes track
     durations from; we had told him it miscounts on a disc numbered above 1);
  4. "It would be also nice to make the leak fixes as separate commit."
- We missed his notification for eight days. The answer below is: two gvfs commits, one libcdio commit for a pull
  request, four replies, a push comment and a pull-request text.

## 2. What the earlier rounds settled

| Round | Outcome |
|---|---|
| 7 | Both gvfs commits could be pushed; our first libcdio report was outdated. Two reviewers raised two code points in gvfs that four advised leaving. We investigated both by experiment instead: both were real and are fixed (the two bullets below) |
| 8 | No code defect in any of the three commits. Wording and test suggestions adopted. One suggestion, a range guard in libcdio, we declined without measuring; that was a mistake, corrected in section 3 |

The two gvfs points of round 7, as now in commit 2:
- **Track 0 only when the first track is audio.** libcdio-paranoia gives Track 0 a sector range whenever the first
  track starts above sector 0, also when that track is data. On a disc image with a data track after a 10 s pregap,
  gvfs master, our pushed commit and the round-7 revision all returned the data track's pregap as a WAV stream
  (the bytes begin with the CD-ROM sync pattern). Now refused. An image with an audio track after a pregap still
  opens, as before.
- **File info looks a track's sectors up once** and passes them on (two lookups for a Track 0 query instead of
  four; output identical).

## 3. The one code change since round 8: a per-track guard in libcdio, chosen by experiment

**The question.** The old `cdio_get_track_sec_count()` refused `u_track < 1` and `u_track >` the track count. Our
fix compares with the first and last track numbers the driver reports. A round-8 reviewer said this loses a
guarantee and proposed to refuse the call when the reported range itself is odd (`first < 1`, `last > 99`,
`first > last`). Another reviewer thought that unnecessary. We measured.

**Reading every driver of libcdio** (read, not run, except Linux and the image drivers): the Linux back end and
the BIN/CUE, cdrdao and NRG image drivers validate track numbers (1 to 99, consecutive; cdrdao and NRG always
number from 1). The FreeBSD, NetBSD, Solaris, AIX and two of the three Windows back ends take the first and last
track number from the drive's answer without validating them.

**Experiment 1, a fake driver.** A test driver inside the libcdio tree reports any first track F and count N we
choose; its lookup either checks its range ("careful") or indexes a heap array of N + 1 entries without checking
("careless"). Grid: F in {0, 1, 2, 97, 99, 100, 170, 200, 255} × N in {0, 1, 3, 99, 100, 255} × every requested
track 0 to 255 = 13,824 combinations, each in its own process under AddressSanitizer and UBSan, on four builds:

| | old code | our fix as reviewed in round 8 | + the reviewer's range guard | + a per-track guard |
|---|---|---|---|---|
| nonzero answers for a track outside 1 to 99 or outside the driver's range (careful driver) | 1,075 | 603 | 0 | 0 |
| of these: the old code refused and the fix answered | — | **598** (track 0 with F = 0: 4; tracks 100 and above: 594) | 0 | 0 |
| out-of-bounds reads (careless driver) | **1,372** | 0 | 0 | 0 |
| valid tracks (1 to 99 and inside the driver's range) that the fix answers and this build refuses | — | — | **503** | 0 |

So the fix as reviewed did lose a refusal the old code had; the range guard restores it but also refuses whole
discs whose reported numbers look odd (for example F = 0 with three tracks loses tracks 1 and 2, which the old
code answered); a guard on the requested track restores exactly what was lost.

**Experiment 2, crafted image files through the real drivers.** 27 images (CUE sheets with TRACK 00, tracks 98 to
100, 100 tracks, descending, repeated and non-consecutive numbers; cdrdao TOC files with up to 256 tracks; NRG
files): the 15 with bad numbering are refused at open by the drivers; on the 12 accepted ones the fix and both
guards give identical answers for every track 0 to 255; no sanitizer report on any build.

**The change adopted** (one line, the last column above):

```c
  if (u_first_track == CDIO_INVALID_TRACK || u_last_track == CDIO_INVALID_TRACK
      || u_track < CDIO_CD_MIN_TRACK_NO || u_track > CDIO_CD_MAX_TRACKS
      || u_track < u_first_track || u_track > u_last_track)
    return 0;
```

**One thing every build shares, old code included:** with synthetic sector numbers near the limits of a 32-bit
integer, UBSan flags a signed overflow in `next_lba - start_lba`. We found no driver that can produce such
numbers (they come from minute, second and frame fields), and did not change that line.

**A second question settled by experiment.** Whether the pull-request text should mention other places in libcdio
that count tracks from 1 had been decided by a count of opinions. We ran libcdio's `cd-info` on one audio layout
numbered 1 to 3, 2 to 4 and 5 to 7 (CDDB pointed at a closed local port, no outside contact): the printed CDDB
disc id is `10000c03` for 1 to 3 (the value computed by hand), `08000e03` for 2 to 4 and `00000e03` for 5 to 7;
and with a data track on the disc, the lines "session #2 starts at track …" and "ISO 9660 …" print for 1 to 3 and
are missing for the other two. Both come from loops outside the function we fix; the text names them in one
sentence and they are not touched.

## 4. gvfs commit 1 of 2, in full (on gvfs master; unchanged since round 7)

```
cdda: Fix leaks on failure paths

do_open_for_read() and do_query_info() allocate a GError for each
failure, pass it to g_vfs_job_failed_from_error(), which copies it, and
never free it. Use g_vfs_job_failed() there instead. do_unmount() does
the same when the file system is busy; free the error after use.

get_track_num_from_name() does not free its copy of the name when the
name is not a track name.


diff --git a/daemon/gvfsbackendcdda.c b/daemon/gvfsbackendcdda.c
index cb5f648e..b5c490ca 100644
--- a/daemon/gvfsbackendcdda.c
+++ b/daemon/gvfsbackendcdda.c
@@ -429,6 +429,7 @@ do_unmount (GVfsBackend *backend,
                                      cdda_backend->num_open_files),
                            cdda_backend->num_open_files);
       g_vfs_job_failed_from_error (G_VFS_JOB (job), error);
+      g_error_free (error);
       return;
     }
 
@@ -457,6 +458,7 @@ get_track_num_from_name (const char *filename)
       return n;
     }
 
+  g_free (basename);
   return -1;
 }
 
@@ -608,7 +610,6 @@ do_open_for_read (GVfsBackend *backend,
                   const char *filename)
 {
   int track_num;
-  GError *error;
   ReadHandle *read_handle;
   GVfsBackendCdda *cdda_backend = G_VFS_BACKEND_CDDA (backend);
 
@@ -619,9 +620,8 @@ do_open_for_read (GVfsBackend *backend,
   track_num = get_track_num_from_name (job->filename);
   if (track_num == -1)
     {
-      error = g_error_new (G_IO_ERROR, G_IO_ERROR_NOT_FOUND, 
-                           _("No such file %s on drive %s"), job->filename, cdda_backend->device_path);
-      g_vfs_job_failed_from_error (G_VFS_JOB (job), error);
+      g_vfs_job_failed (G_VFS_JOB (job), G_IO_ERROR, G_IO_ERROR_NOT_FOUND,
+                        _("No such file %s on drive %s"), job->filename, cdda_backend->device_path);
       free_read_handle (read_handle);
       return;
     }
@@ -883,7 +883,6 @@ do_query_info (GVfsBackend *backend,
 {
   GVfsBackendCdda *cdda_backend = G_VFS_BACKEND_CDDA (backend);
   int track_num;
-  GError *error;
 
   //g_warning ("get_file_info (%s)", filename);
 
@@ -919,22 +918,22 @@ do_query_info (GVfsBackend *backend,
       track_num = get_track_num_from_name (filename);
       if (track_num == -1)
         {
-          error = g_error_new (G_IO_ERROR, G_IO_ERROR_NOT_FOUND, _("No such file"));
-          g_vfs_job_failed_from_error (G_VFS_JOB (job), error);
+          g_vfs_job_failed (G_VFS_JOB (job), G_IO_ERROR, G_IO_ERROR_NOT_FOUND,
+                            _("No such file"));
           return;
         }
 
       if (track_num > cdda_backend->drive->tracks)
         {
-          error = g_error_new (G_IO_ERROR, G_IO_ERROR_NOT_FOUND, _("File doesn’t exist"));
-          g_vfs_job_failed_from_error (G_VFS_JOB (job), error);
+          g_vfs_job_failed (G_VFS_JOB (job), G_IO_ERROR, G_IO_ERROR_NOT_FOUND,
+                            _("File doesn’t exist"));
           return;
         }
 
       if (! cdio_cddap_track_audiop (cdda_backend->drive, track_num))
         {
-          error = g_error_new (G_IO_ERROR, G_IO_ERROR_NOT_FOUND, _("The file does not exist or isn’t an audio track"));
-          g_vfs_job_failed_from_error (G_VFS_JOB (job), error);
+          g_vfs_job_failed (G_VFS_JOB (job), G_IO_ERROR, G_IO_ERROR_NOT_FOUND,
+                            _("The file does not exist or isn’t an audio track"));
           return;
         }
```

## 5. gvfs commit 2 of 2, in full (on commit 1)

Since round 8: the comment above `has_pregap()` reworded and two phrases of the message; no code line.

```
cdda: Refuse to open invalid and non-audio tracks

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
libcdio still reports a bad sector range when a track is opened, fail
with an error naming libcdio instead of reading.

Keep direct reads of Track 0, which libcdio-paranoia uses for the
initial pregap before the first track, when the disc has valid track
numbers, such a pregap, and an audio first track. libcdio-paranoia
gives Track 0 a sector range whenever the first track starts above
sector 0, also when that track is data; in a disc image with INDEX 00
before a data first track, those data sectors were returned as a WAV
stream.
Track 0 remains unlisted, but query_info now answers for it, so that a
client which checks a file before opening it can reach it. On a disc
image with an initial pregap before an audio track, it returns the
same audio as master.

Look the sectors of a track up once for an open and once for its file
info, and pass them on.

As the first track need not be 1, list the tracks from the first to
the last track number in do_enumerate(), and look up the metadata of a
track by its offset from the first track in set_info_for_track(). A
disc numbered above 1 was not at hand, so listing and file info were
checked against a simulated drive.

On that 13-track disc, which has no initial pregap, Track 0, 14, 99,
257 and 1junk fail at once with "No such file", and Track 1 to 13
read as before. A disc with an initial pregap was not at hand, so
Track 0 was checked with simulated drives and disc images.

Fixes: https://gitlab.gnome.org/GNOME/gvfs/-/work_items/894


diff --git a/daemon/gvfsbackendcdda.c b/daemon/gvfsbackendcdda.c
index b5c490ca..05bf3e69 100644
--- a/daemon/gvfsbackendcdda.c
+++ b/daemon/gvfsbackendcdda.c
@@ -447,19 +447,69 @@ do_unmount (GVfsBackend *backend,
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
 
   g_free (basename);
-  return -1;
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
+/* Track 0 is libcdio-paranoia's initial pregap before the first track. Accept
+ * it only when the disc has valid track numbers, an audio first track and a
+ * valid sector range for track 0, which the caller passes. It can be opened
+ * and queried; it is not listed */
+static gboolean
+has_pregap (GVfsBackendCdda *cdda_backend,
+            long first_sector,
+            long last_sector)
+{
+  track_t first_track, last_track;
+
+  return get_track_range (cdda_backend, &first_track, &last_track) &&
+         cdio_cddap_track_audiop (cdda_backend->drive, first_track) &&
+         first_sector >= 0 && last_sector >= first_sector;
 }
 
 typedef struct {
@@ -610,6 +660,7 @@ do_open_for_read (GVfsBackend *backend,
                   const char *filename)
 {
   int track_num;
+  gboolean found;
   ReadHandle *read_handle;
   GVfsBackendCdda *cdda_backend = G_VFS_BACKEND_CDDA (backend);
 
@@ -618,7 +669,20 @@ do_open_for_read (GVfsBackend *backend,
   read_handle = g_new0 (ReadHandle, 1);
 
   track_num = get_track_num_from_name (job->filename);
-  if (track_num == -1)
+
+  /* Track 0 is looked up to learn whether the disc has an initial pregap */
+  found = track_num == 0 || is_audio_track (cdda_backend, track_num);
+  if (found)
+    {
+      read_handle->first_sector = cdio_cddap_track_firstsector (cdda_backend->drive, track_num);
+      read_handle->last_sector = cdio_cddap_track_lastsector (cdda_backend->drive, track_num);
+
+      if (track_num == 0)
+        found = has_pregap (cdda_backend, read_handle->first_sector,
+                            read_handle->last_sector);
+    }
+
+  if (!found)
     {
       g_vfs_job_failed (G_VFS_JOB (job), G_IO_ERROR, G_IO_ERROR_NOT_FOUND,
                         _("No such file %s on drive %s"), job->filename, cdda_backend->device_path);
@@ -626,9 +690,17 @@ do_open_for_read (GVfsBackend *backend,
       return;
     }
 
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
 
-  read_handle->first_sector = cdio_cddap_track_firstsector (cdda_backend->drive, track_num);
-  read_handle->last_sector = cdio_cddap_track_lastsector (cdda_backend->drive, track_num);
   read_handle->sector_cursor = -1;
 
   read_handle->cursor = 0;
@@ -827,18 +899,19 @@ do_close_read (GVfsBackend *backend,
 }
 
 static void
-set_info_for_track (GVfsBackendCdda *cdda_backend, GFileInfo *info, int track_num)
+set_info_for_track (GVfsBackendCdda *cdda_backend,
+                    GFileInfo *info,
+                    int track_num,
+                    long first,
+                    long last)
 {
   char *header;
-  long first;
-  long last;
   long header_size;
   long content_size;
   GIcon *icon;
   GVfsBackendCddaTrack *track;
+  int first_track;
 
-  first = cdio_cddap_track_firstsector (cdda_backend->drive, track_num);
-  last = cdio_cddap_track_lastsector (cdda_backend->drive, track_num);
   content_size = (last - first + 1) * CDIO_CD_FRAMESIZE_RAW;
 
   header = create_header (cdda_backend, &header_size, content_size);
@@ -856,7 +929,12 @@ set_info_for_track (GVfsBackendCdda *cdda_backend, GFileInfo *info, int track_nu
   g_file_info_set_attribute_boolean (info, G_FILE_ATTRIBUTE_ACCESS_CAN_TRASH, FALSE);
   g_file_info_set_attribute_boolean (info, G_FILE_ATTRIBUTE_ACCESS_CAN_RENAME, FALSE); 
 
-  track = g_list_nth_data (cdda_backend->tracks, track_num - 1);
+  /* The list starts with the first track of the disc, which need not be 1.
+   * Track 0, the initial pregap, has no entry */
+  first_track = cdio_get_first_track_num (cdda_backend->drive->p_cdio);
+  track = track_num >= first_track
+            ? g_list_nth_data (cdda_backend->tracks, track_num - first_track)
+            : NULL;
   if (track) {
     if (track->title)
       g_file_info_set_attribute_string (info, "xattr::org.gnome.audio.title", track->title);
@@ -883,6 +961,9 @@ do_query_info (GVfsBackend *backend,
 {
   GVfsBackendCdda *cdda_backend = G_VFS_BACKEND_CDDA (backend);
   int track_num;
+  gboolean found;
+  long first_sector = 0;
+  long last_sector = 0;
 
   //g_warning ("get_file_info (%s)", filename);
 
@@ -923,21 +1004,25 @@ do_query_info (GVfsBackend *backend,
           return;
         }
 
-      if (track_num > cdda_backend->drive->tracks)
+      /* Track 0 is looked up to learn whether the disc has an initial pregap */
+      found = track_num == 0 || is_audio_track (cdda_backend, track_num);
+      if (found)
         {
-          g_vfs_job_failed (G_VFS_JOB (job), G_IO_ERROR, G_IO_ERROR_NOT_FOUND,
-                            _("File doesn’t exist"));
-          return;
+          first_sector = cdio_cddap_track_firstsector (cdda_backend->drive, track_num);
+          last_sector = cdio_cddap_track_lastsector (cdda_backend->drive, track_num);
+
+          if (track_num == 0)
+            found = has_pregap (cdda_backend, first_sector, last_sector);
         }
 
-      if (! cdio_cddap_track_audiop (cdda_backend->drive, track_num))
+      if (!found)
         {
           g_vfs_job_failed (G_VFS_JOB (job), G_IO_ERROR, G_IO_ERROR_NOT_FOUND,
                             _("The file does not exist or isn’t an audio track"));
           return;
         }
 
-      set_info_for_track (cdda_backend, info, track_num);
+      set_info_for_track (cdda_backend, info, track_num, first_sector, last_sector);
     }
   
 
@@ -954,12 +1039,20 @@ do_enumerate (GVfsBackend *backend,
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
 
@@ -974,7 +1067,9 @@ do_enumerate (GVfsBackend *backend,
       g_file_info_set_display_name (info, name);
       g_free (name);
 
-      set_info_for_track (cdda_backend, info, n);
+      set_info_for_track (cdda_backend, info, n,
+                          cdio_cddap_track_firstsector (cdda_backend->drive, n),
+                          cdio_cddap_track_lastsector (cdda_backend->drive, n));
       
       l = g_list_append (l, info);
     }
```

## 6. The libcdio commit, in full (on `libcdio-C` main)

Since round 8: the per-track guard of section 3; the test also covers tracks 97 to 99 and track 0; the message.

```
cdio_get_track_sec_count: use the disc's track numbers, not their count

cdio_get_track_sec_count() compares the track number with the number of
tracks, so it is only right for a disc whose first track is 1. The
first track number need not be 1; a CUE sheet may start at any track
number.

For a BIN/CUE image of three tracks of 300, 150 and 450 sectors:

  tracks 1 to 3: 300, 150, 450 sectors (correct)
  tracks 2 to 4: 300, 600, 0 sectors
  tracks 5 to 7: 0, 0, 0 sectors

A track number above the number of tracks is refused. The track whose
number equals the number of tracks is taken for the last one and gets
everything up to the lead-out (track 3 above). That second error came
with a790e8c2; 2.1.1 and 2.2.0 only have the first.

Compare the track number with the first and last track numbers of the
disc, and take the last track, not the track numbered as the count, for
the one that ends at the lead-out. Keep refusing track 0 and track
numbers above 99 whatever the driver reports, as the comparison with
the count did for track 0. Say in the doc comment that the first track
need not be 1.

test/driver/bincue.c checks the sector count of every track of sheets
that start at track 1, 2, 5 and 97, and that the track numbers next to
them have none.

Found through gvfs's audio-CD backend, which takes track durations
from this function for every track but the last.


diff --git a/lib/driver/track.c b/lib/driver/track.c
index bb9c56fd..717eb90e 100644
--- a/lib/driver/track.c
+++ b/lib/driver/track.c
@@ -405,16 +405,20 @@ cdio_get_track_preemphasis(const CdIo *p_cdio, track_t u_track)
 /**
   Return the number of sectors between this track an the next.  This
   includes any pregap sectors before the start of the next track.
-  Tracks start at 1.
+  u_track is a track number of the disc, from its first to its last
+  track. The first need not be 1.
   0 is returned if there is an error.
 */
 unsigned int
 cdio_get_track_sec_count(const CdIo_t *p_cdio, track_t u_track)
 {
-  const track_t u_tracks = cdio_get_num_tracks(p_cdio);
+  const track_t u_first_track = cdio_get_first_track_num(p_cdio);
+  const track_t u_last_track = cdio_get_last_track_num(p_cdio);
   lba_t start_lba, next_lba;
 
-  if (u_track < 1 || u_track > u_tracks)
+  if (u_first_track == CDIO_INVALID_TRACK || u_last_track == CDIO_INVALID_TRACK
+      || u_track < CDIO_CD_MIN_TRACK_NO || u_track > CDIO_CD_MAX_TRACKS
+      || u_track < u_first_track || u_track > u_last_track)
     return 0;
 
   start_lba = cdio_get_track_lba(p_cdio, u_track);
@@ -422,7 +426,7 @@ cdio_get_track_sec_count(const CdIo_t *p_cdio, track_t u_track)
     return 0;
 
   /* For the last track, use the leadout track to calculate sector count */
-  if (u_track == u_tracks) {
+  if (u_track == u_last_track) {
     next_lba = cdio_get_track_lba(p_cdio, CDIO_CDROM_LEADOUT_TRACK);
   } else {
     next_lba = cdio_get_track_lba(p_cdio, u_track + 1);
diff --git a/test/driver/bincue.c b/test/driver/bincue.c
index a6535597..866356e9 100644
--- a/test/driver/bincue.c
+++ b/test/driver/bincue.c
@@ -429,6 +429,58 @@ check_track_sequence(void)
   return ret;
 }
 
+/* The sector count of a track is the same whatever the number of the
+   first track is. A track numbered above the number of tracks used to
+   get 0, and the track numbered as the number of tracks was taken for
+   the last one */
+static int
+check_track_sec_count(void)
+{
+  static const track_t first[] = { 1, 2, 5, 97 };
+  static const unsigned int want[] = { 1, 1, 2 };
+  unsigned int i, j;
+  int ret = 0;
+
+  for (i = 0; i < sizeof(first) / sizeof(first[0]); i++) {
+    char body[200];
+    CdIo_t *p_cdio;
+
+    snprintf(body, sizeof(body),
+             "  TRACK %02u AUDIO\n    INDEX 01 00:00:00\n"
+             "  TRACK %02u AUDIO\n    INDEX 01 00:00:01\n"
+             "  TRACK %02u AUDIO\n    INDEX 01 00:00:02\n",
+             (unsigned int) first[i], (unsigned int) first[i] + 1,
+             (unsigned int) first[i] + 2);
+    p_cdio = open_bin_cue(body);
+    if (!p_cdio) {
+      printf("Can't open a cue sheet whose tracks are %u to %u\n",
+             (unsigned int) first[i], (unsigned int) first[i] + 2);
+      remove_bin_cue(NULL);
+      ret = 1;
+      continue;
+    }
+    for (j = 0; j < 3; j++) {
+      unsigned int n = cdio_get_track_sec_count(p_cdio, first[i] + j);
+
+      if (n != want[j]) {
+        printf("Incorrect: track %u of tracks %u to %u has %u sectors, "
+               "not %u.\n", (unsigned int) first[i] + j,
+               (unsigned int) first[i], (unsigned int) first[i] + 2, n,
+               want[j]);
+        ret = 1;
+      }
+    }
+    if (0 != cdio_get_track_sec_count(p_cdio, first[i] + 3)
+        || 0 != cdio_get_track_sec_count(p_cdio, first[i] - 1)) {
+      printf("Incorrect: a track outside %u to %u has sectors.\n",
+             (unsigned int) first[i], (unsigned int) first[i] + 2);
+      ret = 1;
+    }
+    remove_bin_cue(p_cdio);
+  }
+  return ret;
+}
+
 /* A keyword given twice replaces the first value. The first value
    used to be leaked, which only a memory checker sees */
 static int
@@ -531,7 +583,7 @@ main(int argc, const char *argv[])
   if (check_read_past_end())
     ret = 1;
   if (check_track_range() || check_track_sequence()
-      || check_repeated_keywords())
+      || check_track_sec_count() || check_repeated_keywords())
     ret = 1;
   if (check_mode2_seek("mode2-2048.cue", "MODE2/2048")
       || check_mode2_seek("mode2-2324.cue", "MODE2/2324"))
```

## 7. Tests

### 7.1 gvfs

- **Simulated drives and disc images, in containers** (Ubuntu 26.04: gcc 15.2, glib 2.88, libcdio 2.2.0; meson
  `--werror`, cdda backend only, no warning). Commit 1 against master: 70 of 70 output blocks identical. The final
  code against the round-7 revision: 70 of 70 blocks identical; twelve Track 0 cases identical in output (file-info
  lookups 2 instead of 4); six disc images identical except the data-first image with a pregap, where Track 0 is
  now refused. Against our pushed commit the output differs in the file-info answers for `Track 0.wav` and
  `Track 00.wav` on a disc with a pregap, and in that image.
- **Upstream's current configuration.** gvfs master (`32c17da9`, unmoved on 2026-12-21) is 31 commits past our
  base; none touches the backend. Both commits rebase without conflict, the file byte-identical. Built on Fedora
  rawhide (glib 2.91.0, which master now requires; gcc 16.2.1; libcdio 2.4.0) with upstream's unmodified build
  files: no warning; all results identical to the unrebased run.
- **A real disc.** The laptop's USB DVD drive, a 13-track audio CD (track 1 at sector 0, so no initial pregap);
  the two commits on Ubuntu 24.04's gvfs 1.54.4 with the already merged read-ahead change, installed in place,
  cases run through `gio` in the desktop session: Track 0, 00, 14, 99, 100, 257, 4294967297, 1junk, +1 and −2
  refused at once with "No such file"; file info refused for Track 0 and Track 14; the listing identical to the
  one made with the pushed commit; all 13 tracks read in full, **the PCM of 13 of 13 identical to a direct
  `cd-paranoia` read** (audio data compared, WAV headers ignored); `Track 01.wav` = `Track 1.wav`. This run was
  made before the comment-only change of round 8; the code is the same.
- **The leak fixes under a leak checker.** The backend's code, unchanged, compiled with AddressSanitizer and
  LeakSanitizer against stand-ins that behave as gvfs's real error functions (the error is copied; the job frees
  its own copy), one process per case: five names that are not track names; open with a bad name; file info with
  a bad name, with a track above the range, with a non-audio track; unmount while a file is open. **Master leaks
  in all six; commit 1 and the final code in none;** the control (open and close Track 1) is clean on all three.

### 7.2 libcdio

- **The defect, three BIN/CUE images of 300, 150 and 450 sectors:**

  | Image | 2.2.0 | main | main + the commit |
  |---|---|---|---|
  | tracks 1 to 3 | 300, 150, 450 | 300, 150, 450 | 300, 150, 450 |
  | tracks 2 to 4 | 300, 150, **0** | 300, **600**, **0** | 300, 150, 450 |
  | tracks 5 to 7 | **0, 0, 0** | **0, 0, 0** | 300, 150, 450 |

  History, read in the repository: 2.1.1 and 2.2.0 have the simple form; commit `a790e8c2` (2025-09-04) rewrote
  the function and added the second error; 2.3.0, 2.4.0 and main are identical.

- **The commit on libcdio's current head** (`643d9b5b`, 2026-12-20; the 13 commits since our first base touch
  none of the files concerned). The patch file applies to a fresh checkout with `git am`. Both of the project's
  build systems, on three trees:

  | Build system | main | main + the commit | main + only the test part |
  |---|---|---|---|
  | autotools, driver tests | 9 pass, 7 skipped | 9 pass, 7 skipped | **1 fails** (`bincue`) |
  | autotools, the other suites | 28 pass, 2 skipped, 1 expected failure; 3 pass, 5 skipped: the same on all three | | |
  | Meson `meson test` (57 tests) | 42 pass, 14 skipped, 1 expected failure | the same | **1 fails** (`bincue`) |

  With only the test, both report eight lines: track 3 of tracks 2 to 4 has 3 sectors, not 1; track 4 has 0, not
  2; tracks 5, 6 and 7 of tracks 5 to 7 have 0; tracks 97, 98 and 99 of tracks 97 to 99 have 0.
  `make check` as a whole ends with an error from the documentation build on every tree, patched or not.
- **The commit under AddressSanitizer and UBSan on that head:** the fake-driver grid of section 3 (13,824
  combinations, both driver styles): no nonzero answer outside the valid range, no memory error; the 27 crafted
  images: answers identical to the fix without the guard; the regression test passes.
- **`cd-info` on unpatched main at that head:** the disc ids and the missing lines of section 3 are reproduced;
  with the commit applied the output is the same (the commit does not touch those loops).

### 7.3 Limits (please say for each whether it is an objection)

1. **No real disc with an initial pregap, none numbered above 1, no mixed-mode disc.** Track 0, file info for it
   and those layouts are tested on simulated drives and disc images only.
2. **Nothing tests file info followed by open of Track 0 through the mounted file system;** the backend mounts
   only real devices.
3. **An audio first track does not prove that the pregap holds audio.** Three round-8 reviewers named the CD-i
   Ready format, where the first track is audio and the long pause before it holds program data. We have no such
   disc and have **not verified** this ourselves. gvfs master offers such a Track 0 today; the commit does not
   change that and its texts do not claim otherwise.
4. **File info and the listing still answer for an ordinary track whose sector range is broken,** where open
   refuses it (seen on simulated discs with an inconsistent table of contents). Left for a separate change,
   because refusing there changes what is listed.
5. **The libcdio back ends for FreeBSD, NetBSD, Solaris, OS X, AIX and Windows were read, not run;** the fake
   driver stands in for them. libcdio was built and tested on Linux only.
6. **The signed overflow of section 3** on synthetic sector numbers is present before and after.
7. **Two other gvfs defects and two other libcdio defects found on the way are not fixed here** (gvfs:
   `track_free()` does not free the track structure; `do_seek_on_read()` reports the requested offset instead of
   the new position. libcdio: the two `cd-info` effects of section 3). Each is for a change of its own.
8. **The simulated-drive harness compiles parts of the backend against stand-in job types;** gvfs's own CI has
   not run on this revision (it runs after a push).

## 8. Texts to post

### 8.1 gvfs, replies to the four review notes

On `has_pregap()`:

> Done: `has_pregap()` takes the first and last sector, and `do_open_for_read()` looks them up once.
> `do_query_info()` does the same now and passes them to `set_info_for_track()`.

On Track 0:

> Done: `query_info` now answers for `Track 0.wav` when there is an initial pregap before an audio first track (a
> regular `audio/x-wav` file with its size, no track metadata). It is still not listed. `has_pregap()` now also
> requires the first track to be audio: libcdio-paranoia reports a Track 0 range for a data first track that
> starts above sector 0 too, and in a BIN/CUE image like that those data sectors were returned as a WAV stream.

On the libcdio report:

> Reported with a fix and a test: <link to the libcdio pull request>. The function compares the track number with
> the track count, also when it decides which track is the last.

On the separate leak commit:

> Done: the leak fixes are the first commit now. While splitting I found one more of the same kind, the busy
> error in `do_unmount()`, and added it there.

### 8.2 gvfs, the comment with the push

> Sorry for the late reply; I missed the notification. Pushed two commits, rebased on master: the leak fixes, and
> the change itself with the points above. Master with them builds with its current dependencies. On my 13-track
> disc (no initial pregap), with the two commits on Ubuntu's gvfs 1.54.4, the invalid names are refused at once and
> the PCM of all 13 tracks matches direct cd-paranoia reads. Track 0 and discs numbered above 1 are tested on
> simulated drives and BIN/CUE images only; there the output differs from the previous push in the file-info
> answers for `Track 0.wav` and `Track 00.wav` on a disc with a pregap, and in Track 0 being refused when the first
> track is data.

The merge request's description gets a short update section appended (two commits; file info for Track 0; Track 0
only before an audio first track), not a rewrite.

### 8.3 libcdio, the pull request

Title: the commit's subject. Body:

> `cdio_get_track_sec_count()` compares the track number with the number of tracks instead of the disc's track
> numbers, which gives wrong results when the numbering starts above 1. For a BIN/CUE image of three tracks of
> 300, 150 and 450 sectors:
>
> | tracks | main | with this change |
> |---|---|---|
> | 1 to 3 | 300, 150, 450 | 300, 150, 450 |
> | 2 to 4 | 300, 600, 0 | 300, 150, 450 |
> | 5 to 7 | 0, 0, 0 | 300, 150, 450 |
>
> The 600 came with a790e8c2, which takes the track numbered as the count for the last track; 2.1.1 and 2.2.0
> return 300, 150, 0 there.
>
> The change compares with the disc's first and last track numbers and uses the lead-out for the actual last
> track. It keeps refusing track 0 and numbers above 99 whatever the driver reports: the old comparison with the
> count refused track 0, and several back ends pass the drive's first and last track numbers on unchecked.
> `test/driver/bincue.c` gets a check for sheets starting at track 1, 2, 5 and 97; it fails without the fix and
> passes with it, under the autotools driver tests and under `meson test`, on Linux. (`make check` as a whole ends
> with a documentation-build error here, the same with and without the change.)
>
> Found through gvfs's audio-CD backend
> ([GNOME/gvfs!369](https://gitlab.gnome.org/GNOME/gvfs/-/merge_requests/369)), which takes track durations from
> this function for every track but the last. I have no physical disc numbered above 1; this is tested with
> BIN/CUE images.
>
> Not changed here, seen while testing: for the same images `cd-info` prints a different CDDB disc id for each
> numbering (`cddb_discid()` in `src/cddb.c` starts at track 1), and on a disc with a data track its session and
> ISO 9660 lines are missing when the first track is above 1.

## 9. Your answer: "no objection" or an objection, for each of these seven

| # | Piece | Where |
|---|---|---|
| 1 | gvfs commit 1 (leak fixes) | section 4 |
| 2 | gvfs commit 2 (the change) | section 5 |
| 3 | the libcdio commit, with the per-track guard | sections 3 and 6 |
| 4 | the four gvfs replies | section 8.1 |
| 5 | the gvfs push comment | section 8.2 |
| 6 | the libcdio pull-request text | section 8.3 |
| 7 | pushing and opening with the limits of section 7.3 as they stand | section 7.3 |

Questions we would like answered along the way:
- Section 3: is the per-track guard the right one of the three options, given the table? Is the experiment's
  design sound (the grid, the two driver styles), and does it support the sentence in the pull-request text
  ("several back ends pass the drive's first and last track numbers on unchecked"), which rests on reading?
- Is the last paragraph of the pull-request text (the two `cd-info` effects) right to include, now that both are
  observed?
- Is any of the eight limits, in your judgment, a reason not to push or open?

## 10. Answer format

- For each of the seven pieces: **no objection**, or the objection and what would remove it.
- Then, separately and marked as such: remarks and preferences that should hold nothing back.
- What you checked yourself (and against which source), and what you took from this page.

## Sources, if you check yourself

- gvfs: `gitlab.gnome.org/GNOME/gvfs` (mirrored on GitHub as `GNOME/gvfs`), our base `926dd3cd`, master `32c17da9`;
  `daemon/gvfsbackendcdda.c`, `daemon/gvfsjob.c`.
- libcdio: `github.com/libcdio/libcdio-C`; `lib/driver/track.c`, `test/driver/bincue.c`, `src/cddb.c`,
  `src/cd-info.c`, the back ends under `lib/driver/`.
- libcdio-paranoia: `github.com/libcdio/libcdio-paranoia`, `lib/cdda_interface/toc.c`.
