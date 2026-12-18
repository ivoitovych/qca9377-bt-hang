# gvfs audio-CD backend: the revision after the maintainer's second review (review round 7)

Written 2026-12-18 04:54 UTC. Self-contained: the maintainer's comments, the code in full, the tests and the texts
we propose to post are all on this page. Nothing here has been pushed or posted.

## What we ask of you

The maintainer of gvfs reviewed our merge request a second time on 2026-12-10 and asked for four things. We missed
his notification for eight days. This page holds our answer: two commits, four replies and one bug report to
another project. Please judge:

1. the code of both commits (sections 4 and 5), line by line;
2. whether each of his four requests is met, and met in the way he meant (section 3);
3. the texts to post (section 7) and the bug report for libcdio (section 8);
4. what the tests do and do not show (section 6).

Treat every statement as a claim to check. Disagreement is welcome. The answer format is at the end.

## 1. Background

- **gvfs** is GNOME's virtual file system. Its `cdda` backend presents an audio CD as a folder of files named
  `Track 1.wav`, `Track 2.wav`, … It uses the libraries libcdio and libcdio-paranoia to read the disc.
- **The defect** (gvfs work item 894, reported by us): `do_open_for_read()` passed whatever number it found in the
  file name to the library unchecked. On a 13-track disc, opening `Track 99.wav` kept the drive busy for more than
  five minutes, and `Track 257.wav` returned track 1 (the library's track number is 8 bits wide).
- **The merge request** (!369, "cdda: Refuse to open invalid and non-audio tracks") parses the number strictly,
  opens only audio tracks between the disc's first and last track numbers, and fails cleanly when the library
  reports a bad sector range. It went through six outside review rounds; the last pushed commit is `5b722652`
  (2026-12-03), one commit on gvfs master `926dd3cd`.
- **"Track 0".** libcdio-paranoia gives the audio before the first track (the initial pregap, where some discs
  hide a track) the number 0. gvfs master opens `Track 0.wav` when asked by name but never lists it. Our pushed
  commit kept that for discs that have such a pregap, and refused file-info queries for it.
- **The first track need not be 1.** The audio-CD standard allows a disc whose tracks are numbered, say, 5 to 7.
  The pushed commit made listing and file info work for such discs.

## 2. The maintainer's first review (2026-11-26), for context only

Four points, all answered in the commit pushed on 2026-12-03: check the first track number for validity too; share
the range check between open and file info; name libcdio, not paranoia, in an error message; and "If the first
track really need not be 1, then do_enumerate() and set_info_for_track() needs to be changed as well." His general
comment: "Looks ok, except for the mentioned."

## 3. The maintainer's second review (2026-12-10), verbatim, and what we did

**3.1** On `has_pregap()`, at the line
`return first_sector >= 0 && cdio_cddap_track_lastsector (cdda_backend->drive, 0) >= first_sector;`

> The `cdio_cddap_track_firstsector` and `cdio_cddap_track_lastsector` calls are duplicated new in
> `do_open_for_read`, maybe `has_pregap` can take those values as arguments?

*Done.* `has_pregap()` now takes the two sector values. `do_open_for_read()` looks them up once and passes them.

**3.2** On our keeping of Track 0:

> Not sure it is worth supporting the pregap, but ok, it is hidden on cds, so it can be hidden here as well,
> however, in that case I would also add support for `query_info` to make it a bit more usable.

*Done, as we read it.* File-info queries now answer for `Track 0.wav` when the disc has an initial pregap: a
regular file, `audio/x-wav`, its size from its sector range, no title, artist or duration (the metadata list has no
entry for it). It is still not listed. Our reading of "hidden here as well" is: not listed, but reachable by name
for both open and file info. If you read him differently, say so.

**3.3** On the line that reads the disc's first track number:

> Can you please report the `cdio_get_track_sec_count` bug upstream?

*Prepared, not filed:* section 8. Background: in our reply of 12-03 we told him that, separately from this change,
track durations can be wrong on a disc numbered above 1, because that libcdio function checks the track number
against the track count.

**3.4** A new discussion:

> It would be also nice to make the leak fixes as separate commit.

*Done.* The first commit now holds only the leak fixes. While splitting we found a fifth leak of the same kind,
in `do_unmount()`, and put it in that commit; it was not in the pushed version.

## 4. Commit 1 of 2, in full (on gvfs master `926dd3cd`)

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

## 5. Commit 2 of 2, in full (on commit 1)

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
libcdio still reports a bad sector range, fail with an error naming
libcdio instead of reading.

Keep direct reads of Track 0, which libcdio-paranoia uses for the
initial pregap before the first track, when the disc has valid track
numbers and such a pregap. It remains unlisted, but query_info now
answers for it, so that a client which checks a file before opening
it can reach it. On a disc image with an initial pregap, it returns
the same audio as master.

As the first track need not be 1, list the tracks from the first to
the last track number in do_enumerate(), and look up the metadata of a
track by its offset from the first track in set_info_for_track(). A
disc numbered above 1 was not at hand, so listing and file info were
checked against a simulated drive.

On that 13-track disc, which has no initial pregap, Track 0, 14, 99,
257 and 1junk fail at once with "No such file", and Track 1 to 13
read as before.

Fixes: https://gitlab.gnome.org/GNOME/gvfs/-/work_items/894


diff --git a/daemon/gvfsbackendcdda.c b/daemon/gvfsbackendcdda.c
index b5c490ca..9fe3545c 100644
--- a/daemon/gvfsbackendcdda.c
+++ b/daemon/gvfsbackendcdda.c
@@ -447,19 +447,68 @@ do_unmount (GVfsBackend *backend,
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
+/* Track 0 is libcdio-paranoia's initial pregap before the first track. The
+ * disc has one when it has valid track numbers and libcdio reports a sector
+ * range for track 0, which the caller passes. It can be opened and queried;
+ * it is not listed */
+static gboolean
+has_pregap (GVfsBackendCdda *cdda_backend,
+            long first_sector,
+            long last_sector)
+{
+  track_t first_track, last_track;
+
+  return get_track_range (cdda_backend, &first_track, &last_track) &&
+         first_sector >= 0 && last_sector >= first_sector;
 }
 
 typedef struct {
@@ -610,6 +659,7 @@ do_open_for_read (GVfsBackend *backend,
                   const char *filename)
 {
   int track_num;
+  gboolean found;
   ReadHandle *read_handle;
   GVfsBackendCdda *cdda_backend = G_VFS_BACKEND_CDDA (backend);
 
@@ -618,7 +668,20 @@ do_open_for_read (GVfsBackend *backend,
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
@@ -626,9 +689,17 @@ do_open_for_read (GVfsBackend *backend,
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
@@ -836,6 +907,7 @@ set_info_for_track (GVfsBackendCdda *cdda_backend, GFileInfo *info, int track_nu
   long content_size;
   GIcon *icon;
   GVfsBackendCddaTrack *track;
+  int first_track;
 
   first = cdio_cddap_track_firstsector (cdda_backend->drive, track_num);
   last = cdio_cddap_track_lastsector (cdda_backend->drive, track_num);
@@ -856,7 +928,12 @@ set_info_for_track (GVfsBackendCdda *cdda_backend, GFileInfo *info, int track_nu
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
@@ -923,14 +1000,10 @@ do_query_info (GVfsBackend *backend,
           return;
         }
 
-      if (track_num > cdda_backend->drive->tracks)
-        {
-          g_vfs_job_failed (G_VFS_JOB (job), G_IO_ERROR, G_IO_ERROR_NOT_FOUND,
-                            _("File doesn’t exist"));
-          return;
-        }
-
-      if (! cdio_cddap_track_audiop (cdda_backend->drive, track_num))
+      if (track_num == 0 ? !has_pregap (cdda_backend,
+                                        cdio_cddap_track_firstsector (cdda_backend->drive, 0),
+                                        cdio_cddap_track_lastsector (cdda_backend->drive, 0))
+                         : !is_audio_track (cdda_backend, track_num))
         {
           g_vfs_job_failed (G_VFS_JOB (job), G_IO_ERROR, G_IO_ERROR_NOT_FOUND,
                             _("The file does not exist or isn’t an audio track"));
@@ -954,12 +1027,20 @@ do_enumerate (GVfsBackend *backend,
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
```

### 5.1 What changed against the pushed commit `5b722652` (the same file, both commits together)

```diff
diff --git a/daemon/gvfsbackendcdda.c b/daemon/gvfsbackendcdda.c
index 5c56bc7b..9fe3545c 100644
--- a/daemon/gvfsbackendcdda.c
+++ b/daemon/gvfsbackendcdda.c
@@ -429,6 +429,7 @@ do_unmount (GVfsBackend *backend,
                                      cdda_backend->num_open_files),
                            cdda_backend->num_open_files);
       g_vfs_job_failed_from_error (G_VFS_JOB (job), error);
+      g_error_free (error);
       return;
     }
 
@@ -495,21 +496,19 @@ is_audio_track (GVfsBackendCdda *cdda_backend,
          cdio_cddap_track_audiop (cdda_backend->drive, track_num);
 }
 
-/* Track 0 is libcdio-paranoia's initial pregap before the first track. It
- * opens only when the disc has one and valid track numbers; it is not listed */
+/* Track 0 is libcdio-paranoia's initial pregap before the first track. The
+ * disc has one when it has valid track numbers and libcdio reports a sector
+ * range for track 0, which the caller passes. It can be opened and queried;
+ * it is not listed */
 static gboolean
-has_pregap (GVfsBackendCdda *cdda_backend)
+has_pregap (GVfsBackendCdda *cdda_backend,
+            long first_sector,
+            long last_sector)
 {
   track_t first_track, last_track;
-  lsn_t first_sector;
-
-  if (!get_track_range (cdda_backend, &first_track, &last_track))
-    return FALSE;
 
-  first_sector = cdio_cddap_track_firstsector (cdda_backend->drive, 0);
-
-  return first_sector >= 0 &&
-         cdio_cddap_track_lastsector (cdda_backend->drive, 0) >= first_sector;
+  return get_track_range (cdda_backend, &first_track, &last_track) &&
+         first_sector >= 0 && last_sector >= first_sector;
 }
 
 typedef struct {
@@ -660,6 +659,7 @@ do_open_for_read (GVfsBackend *backend,
                   const char *filename)
 {
   int track_num;
+  gboolean found;
   ReadHandle *read_handle;
   GVfsBackendCdda *cdda_backend = G_VFS_BACKEND_CDDA (backend);
 
@@ -669,8 +669,19 @@ do_open_for_read (GVfsBackend *backend,
 
   track_num = get_track_num_from_name (job->filename);
 
-  if (track_num == 0 ? !has_pregap (cdda_backend)
-                     : !is_audio_track (cdda_backend, track_num))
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
@@ -678,9 +689,6 @@ do_open_for_read (GVfsBackend *backend,
       return;
     }
 
-  read_handle->first_sector = cdio_cddap_track_firstsector (cdda_backend->drive, track_num);
-  read_handle->last_sector = cdio_cddap_track_lastsector (cdda_backend->drive, track_num);
-
   /* libcdio returns negative error codes on failure */
   if (read_handle->first_sector < 0 ||
       read_handle->last_sector < read_handle->first_sector)
@@ -899,6 +907,7 @@ set_info_for_track (GVfsBackendCdda *cdda_backend, GFileInfo *info, int track_nu
   long content_size;
   GIcon *icon;
   GVfsBackendCddaTrack *track;
+  int first_track;
 
   first = cdio_cddap_track_firstsector (cdda_backend->drive, track_num);
   last = cdio_cddap_track_lastsector (cdda_backend->drive, track_num);
@@ -919,9 +928,12 @@ set_info_for_track (GVfsBackendCdda *cdda_backend, GFileInfo *info, int track_nu
   g_file_info_set_attribute_boolean (info, G_FILE_ATTRIBUTE_ACCESS_CAN_TRASH, FALSE);
   g_file_info_set_attribute_boolean (info, G_FILE_ATTRIBUTE_ACCESS_CAN_RENAME, FALSE); 
 
-  /* The list starts with the first track of the disc, which need not be 1 */
-  track = g_list_nth_data (cdda_backend->tracks,
-                           track_num - cdio_get_first_track_num (cdda_backend->drive->p_cdio));
+  /* The list starts with the first track of the disc, which need not be 1.
+   * Track 0, the initial pregap, has no entry */
+  first_track = cdio_get_first_track_num (cdda_backend->drive->p_cdio);
+  track = track_num >= first_track
+            ? g_list_nth_data (cdda_backend->tracks, track_num - first_track)
+            : NULL;
   if (track) {
     if (track->title)
       g_file_info_set_attribute_string (info, "xattr::org.gnome.audio.title", track->title);
@@ -988,7 +1000,10 @@ do_query_info (GVfsBackend *backend,
           return;
         }
 
-      if (! is_audio_track (cdda_backend, track_num))
+      if (track_num == 0 ? !has_pregap (cdda_backend,
+                                        cdio_cddap_track_firstsector (cdda_backend->drive, 0),
+                                        cdio_cddap_track_lastsector (cdda_backend->drive, 0))
+                         : !is_audio_track (cdda_backend, track_num))
         {
           g_vfs_job_failed (G_VFS_JOB (job), G_IO_ERROR, G_IO_ERROR_NOT_FOUND,
                             _("The file does not exist or isn’t an audio track"));
```

Notes on choices a reviewer may question:
- **Order in `do_open_for_read()`.** The sector lookup happens only for Track 0 and for tracks that passed the
  audio-track check, so the library is still never asked about a track that is not on the disc. For Track 0 the
  lookup itself is the test for a pregap, so it comes before `has_pregap()`.
- **`has_pregap()` takes `long`,** the type of the read handle's sector fields; the library returns `lsn_t`
  (a 32-bit signed integer).
- **`do_query_info()` calls the two lookups in the argument list** for Track 0 only. A local pair of variables
  would be the alternative.
- **`Track 00.wav` is Track 0** (leading zeros are accepted for every track, as before), so it is answered as well.
- **The commit message** no longer mentions leaks; its Track 0 paragraph now says that file info answers for it.
  Its last paragraph still describes the run on a real 13-track disc, which was made with the pushed commit, not
  with this one (section 6).

## 6. Tests, with their limits

All in `ubuntu:26.04` containers (libcdio 2.2.0, gcc 15.2.0, glib 2.88.0). Four sources: gvfs master, commit 1
alone, both commits, and the pushed commit `5b722652`.

- **Build** with meson `--werror`, only the cdda backend: all four build with no warning.
- **The existing simulated-drive matrix** (70 output blocks: opening, reading, listing and file info on simulated
  discs with and without a pregap, numbered from 1 and above 1, with and without metadata):
  - commit 1 against master: **70 of 70 identical.** The leak commit changes no output.
  - both commits against the pushed commit: **67 identical, 3 different.** All three are the file-info answers for
    `Track 0.wav` and `Track 00.wav` on discs with a pregap: refused before, answered now. The old test counted
    that as a failure because it expected a refusal; nothing else differs.
- **New cases for Track 0** (twelve simulated discs: first track 1, 2, 5 or 7; pregap of 750 sectors, of 1 sector,
  or none; with and without a metadata list that has a title, artist and duration for every real track):

  | Case | New revision | Pushed commit |
  |---|---|---|
  | file info of `Track 0.wav`, disc with a pregap | regular file, `audio/x-wav`, size = 114-byte header + sectors × 2352 (1,764,114 for 750 sectors; 2,466 for 1), no title, artist or duration | refused, not found |
  | the same, disc without a pregap | refused, not found | refused, not found |
  | listing | Track 0 never listed | never listed |
  | open and read of Track 0, disc with a pregap | the same bytes as master and as the pushed commit (one SHA-256 on all four sources); the byte count read equals the size file info gives | same |
  | open of Track 0, disc without a pregap | refused | refused |

- **Calls to the library's sector lookup during an open** (counted by the test harness): for a track not on the
  disc (Track 14, Track 99) none, as with the pushed commit (master: two). For Track 0 on a disc with a pregap two
  instead of four: the duplicate the maintainer pointed at is gone. For Track 0 on a disc without a pregap two
  instead of one, because both values are now fetched before the test.
- **A disc image** (BIN/CUE, through the library's image driver), with a 10-sector pregap and without: identical to
  the recorded results of the pushed commit except for the two file-info answers for Track 0; Track 0's sectors
  read back byte-identical to the image.

Limits:
- **No real drive this time.** The pushed commit was run on a real 13-track disc; this revision was not.
- **The harness compiles parts of the backend against stand-in job types.** `do_unmount()` is not among them, so
  **the leak fixes of commit 1 are not exercised by any test,** and no leak checker was run. They are checked by
  reading only.
- No run on the older gvfs 1.54 code this time. gvfs's own CI was not run (it runs on the merge request after a
  push).

## 7. Texts to post on the merge request (drafts)

**Reply to 3.1:**

> Done: `has_pregap()` takes the first and last sector, and `do_open_for_read()` looks them up once.

**Reply to 3.2:**

> Done: `query_info` now answers for `Track 0.wav` when the disc has an initial pregap (a regular `audio/x-wav`
> file with its size; no title, artist or duration, since there is no metadata entry for it). It is still not
> listed.

**Reply to 3.3:**

> Reported: <link to the libcdio report>.

**Reply to 3.4:**

> Done: the leak fixes are the first commit now. While splitting I found one more of the same kind, the busy
> error in `do_unmount()`, and added it there.

**Comment with the push:**

> Sorry for the late answer; I missed the notification. Pushed two commits: the leak fixes, and the change itself
> with the two points above. Tested on simulated drives and a disc image as before; the output differs from the
> previous push only in `query_info` for `Track 0.wav` on a disc with a pregap. I have not run this push on a real
> disc.

The merge request's description would get a short update section appended, not a rewrite: two commits; file info
for Track 0.

## 8. The bug report for libcdio (draft; not filed)

Where to file it is itself a question for you: the project has a bug tracker on GNU Savannah and a development
mailing list; we have not confirmed which the maintainers prefer today.

> **cdio_get_track_sec_count() returns 0 for valid tracks of a disc whose first track number is above 1**
>
> `cdio_get_track_sec_count()` in `lib/driver/track.c` (2.1.0 and 2.2.0) compares the track number with the number
> of tracks:
>
> ```c
> unsigned int
> cdio_get_track_sec_count(const CdIo_t *p_cdio, track_t u_track)
> {
>   const track_t u_tracks = cdio_get_num_tracks(p_cdio);
>
>   if (u_track >=1 && u_track <= u_tracks)
>     return ( cdio_get_track_lba(p_cdio, u_track+1)
>              - cdio_get_track_lba(p_cdio, u_track) );
>   return 0;
> }
> ```
>
> Track numbers on a disc need not start at 1 (a disc of a multi-disc set may continue the numbering). On a disc
> with tracks 5 to 7, `cdio_get_num_tracks()` is 3, so the function returns 0 for tracks 5, 6 and 7, although
> `cdio_get_track_lba()` knows them. On a disc numbered 2 to 4 it returns 0 for track 4.
>
> Expected: the sector count for every track from `cdio_get_first_track_num()` to
> `cdio_get_last_track_num()`.
>
> Seen through gvfs's audio-CD backend, which takes track durations from this function, on a simulated drive. I
> have no physical disc numbered above 1.
>
> A possible check: `u_track >= first && u_track < first + u_tracks`, with `first` from
> `cdio_get_first_track_num()`.

Two statements in this draft are from reading the function, not from a run: the result for track 7 of a 5-to-7
disc, and for track 4 of a 2-to-4 disc. In our gvfs test on a 5-to-7 disc, the durations of tracks 5 and 6 were 0
and that of 7 was right; gvfs may compute the last track's duration another way. Please check the draft's claims
against the code.

## 9. Questions for you

1. Commit 1: is each of the five changes a real leak fix, and is anything else in it? Is the `do_unmount()`
   addition welcome in a commit the maintainer asked for, or scope we should not add unasked?
2. Commit 2: any defect in the new `do_open_for_read()` order, in `has_pregap()`, in the Track 0 branch of
   `do_query_info()`, or in `set_info_for_track()` for track 0 (size, attributes, the metadata index)?
3. Request 3.2: did we read "hidden here as well … also add support for `query_info`" as he meant it?
4. Is it acceptable to push without a run on a real disc, given what changed since the run that was made? The
   push comment says so plainly.
5. The four replies and the push comment: anything wrong, unclear or more than he needs?
6. The libcdio report: is the description right, is the suggested check right, and where should it go?
7. Anything we did not ask.

## 10. Answer format

- A verdict for each commit: push as is / push after these changes (name them) / do not push.
- A verdict for the texts and for the libcdio report: post as is / with these changes / do not post.
- Findings numbered, each marked defect, risk or suggestion, with how sure you are.
- Say what you checked yourself (and against which source) and what you took from this page.

## Sources, if you check yourself

- gvfs: `gitlab.gnome.org/GNOME/gvfs`, master `926dd3cd`; the file is `daemon/gvfsbackendcdda.c`; the merge request
  is number 369, the work item 894.
- libcdio 2.2.0 (`lib/driver/track.c`) and libcdio-paranoia (`cdio_cddap_track_firstsector()`,
  `cdio_cddap_track_lastsector()`, `cdio_cddap_track_audiop()`).
