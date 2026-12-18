# gvfs audio-CD backend and libcdio: the final revision after round 7, for a last check (review round 8)

Written 2026-12-18 11:01 UTC. Self-contained: the code, the tests and the texts to post are all on this page.
Nothing here has been pushed, posted or opened.

## What we ask of you

Round 7 judged a two-commit answer to the gvfs maintainer's second review and found our libcdio bug report stale.
Since then we changed the second gvfs commit in two places, wrote the libcdio fix as a commit with a test, and ran
the tests that round 7 named as missing. Please judge:

1. the two things that changed in gvfs commit 2 since round 7 (section 3), and the commit as a whole (section 5);
2. the libcdio commit: fix, test and message (section 6);
3. the tests and what they do not show (section 7);
4. the texts to post (section 8).

Treat every statement as a claim to check. Disagreement is welcome, including with choices round 7 approved. The
answer format is at the end.

## 1. Background, in short

- **gvfs** presents an audio CD as a folder of `Track N.wav` files through its `cdda` backend, using the libraries
  libcdio and libcdio-paranoia. Our merge request (!369, "cdda: Refuse to open invalid and non-audio tracks") stops
  the backend from handing unchecked track numbers to the library: on a 13-track disc, opening `Track 99.wav` kept
  the drive busy for minutes, and `Track 257.wav` returned track 1.
- **"Track 0"** is libcdio-paranoia's name for the audio before the first track (the initial pregap, where some
  discs hide a track). gvfs opens it by name and never lists it.
- **The maintainer's second review (2026-12-10)** asked for four things: `has_pregap()` should take the sector
  values instead of looking them up again; file info should answer for Track 0 as well; the libcdio function
  `cdio_get_track_sec_count()` should be reported upstream; the leak fixes should be a separate commit.
- **Round 7 (six reviewers):** both commits could be pushed; the commit message should say which revision ran on a
  real disc; the libcdio report quoted an outdated version of the function. Two reviewers asked for two code
  changes that four advised against making in that round.

## 2. What happened since round 7

- Both minority points were investigated with new tests, found real and safe to fix, and folded into commit 2
  (section 3).
- The libcdio defect was reproduced on the project's current code; a fix and a regression test were written as one
  commit for a pull request (section 6).
- The final code was run on a real disc, built in upstream's real configuration, and the leak fixes were run under
  a leak checker (section 7).

## 3. The two changes in commit 2 since round 7

### 3.1 Track 0 only when the first track is audio

**What we found.** libcdio-paranoia gives Track 0 a sector range whenever the first track starts above sector 0,
whatever kind of track that is. We built three disc images and ran them through the library's image driver:

| Image | gvfs master | our pushed commit | the round-7 revision | now |
|---|---|---|---|---|
| A: data track 1 from sector 0, then audio | Track 0 opens with a bad range | refused | refused | refused |
| B: data track 1 after a 10 s pregap (INDEX 00), then audio | Track 0 opens, sectors 0 to 749 | opens | opens, and file info answers | **refused** |
| C: audio track 1 after a 10 s pregap (the control) | opens | opens | opens, file info answers | the same |

In image B, the bytes read back as "Track 0" begin with the CD-ROM sync pattern: the data track's pregap was offered
as audio. A data track that starts at sector 0, as in image A, never had a Track 0. We found no way for a pressed
mixed-mode disc to have layout B, and did not check one on a drive; the layout exists in images.

**The change:** one condition in `has_pregap()`: the first track must be audio.

### 3.2 File info looks a track's sectors up once

In the round-7 revision a file-info query for Track 0 looked the two sectors up for the pregap test, and
`set_info_for_track()` looked them up again. The maintainer had flagged that pattern in `do_open_for_read()`.
Now `set_info_for_track()` takes the two sectors as arguments; `do_query_info()` looks them up once, in the same
shape as `do_open_for_read()`, and `do_enumerate()` passes its own lookups. The file info is unchanged in every
test; a Track 0 query makes two lookups instead of four.

### 3.3 Not changed, on purpose

File info and the listing still answer for an ordinary track whose sector range is broken, where open refuses it
(on simulated discs with an inconsistent table of contents: sizes of 114 bytes or negative). Refusing there would
change what is listed, so it is left for a separate change.

## 4. Commit 1 of 2, in full (on gvfs master `926dd3cd`; unchanged since round 7)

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
numbers, such a pregap, and an audio first track. libcdio-paranoia
gives Track 0 a sector range whenever the first track starts above
sector 0, also when that track is data; in a disc image with INDEX 00
before a data first track, those sectors were readable as audio.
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
index b5c490ca..5c20b6f4 100644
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
+/* Track 0 is libcdio-paranoia's initial pregap before the first track. The
+ * disc has one when it has valid track numbers and libcdio reports a sector
+ * range for track 0, which the caller passes, and its first track is audio.
+ * It can be opened and queried; it is not listed */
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

### 5.1 What changed in the code since the version round 7 saw

```diff
diff --git a/daemon/gvfsbackendcdda.c b/daemon/gvfsbackendcdda.c
index 9fe3545c..5c20b6f4 100644
--- a/daemon/gvfsbackendcdda.c
+++ b/daemon/gvfsbackendcdda.c
@@ -498,8 +498,8 @@ is_audio_track (GVfsBackendCdda *cdda_backend,
 
 /* Track 0 is libcdio-paranoia's initial pregap before the first track. The
  * disc has one when it has valid track numbers and libcdio reports a sector
- * range for track 0, which the caller passes. It can be opened and queried;
- * it is not listed */
+ * range for track 0, which the caller passes, and its first track is audio.
+ * It can be opened and queried; it is not listed */
 static gboolean
 has_pregap (GVfsBackendCdda *cdda_backend,
             long first_sector,
@@ -508,6 +508,7 @@ has_pregap (GVfsBackendCdda *cdda_backend,
   track_t first_track, last_track;
 
   return get_track_range (cdda_backend, &first_track, &last_track) &&
+         cdio_cddap_track_audiop (cdda_backend->drive, first_track) &&
          first_sector >= 0 && last_sector >= first_sector;
 }
 
@@ -898,19 +899,19 @@ do_close_read (GVfsBackend *backend,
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
   int first_track;
 
-  first = cdio_cddap_track_firstsector (cdda_backend->drive, track_num);
-  last = cdio_cddap_track_lastsector (cdda_backend->drive, track_num);
   content_size = (last - first + 1) * CDIO_CD_FRAMESIZE_RAW;
 
   header = create_header (cdda_backend, &header_size, content_size);
@@ -960,6 +961,9 @@ do_query_info (GVfsBackend *backend,
 {
   GVfsBackendCdda *cdda_backend = G_VFS_BACKEND_CDDA (backend);
   int track_num;
+  gboolean found;
+  long first_sector = 0;
+  long last_sector = 0;
 
   //g_warning ("get_file_info (%s)", filename);
 
@@ -1000,17 +1004,25 @@ do_query_info (GVfsBackend *backend,
           return;
         }
 
-      if (track_num == 0 ? !has_pregap (cdda_backend,
-                                        cdio_cddap_track_firstsector (cdda_backend->drive, 0),
-                                        cdio_cddap_track_lastsector (cdda_backend->drive, 0))
-                         : !is_audio_track (cdda_backend, track_num))
+      /* Track 0 is looked up to learn whether the disc has an initial pregap */
+      found = track_num == 0 || is_audio_track (cdda_backend, track_num);
+      if (found)
+        {
+          first_sector = cdio_cddap_track_firstsector (cdda_backend->drive, track_num);
+          last_sector = cdio_cddap_track_lastsector (cdda_backend->drive, track_num);
+
+          if (track_num == 0)
+            found = has_pregap (cdda_backend, first_sector, last_sector);
+        }
+
+      if (!found)
         {
           g_vfs_job_failed (G_VFS_JOB (job), G_IO_ERROR, G_IO_ERROR_NOT_FOUND,
                             _("The file does not exist or isn’t an audio track"));
           return;
         }
 
-      set_info_for_track (cdda_backend, info, track_num);
+      set_info_for_track (cdda_backend, info, track_num, first_sector, last_sector);
     }
   
 
@@ -1055,7 +1067,9 @@ do_enumerate (GVfsBackend *backend,
       g_file_info_set_display_name (info, name);
       g_free (name);
 
-      set_info_for_track (cdda_backend, info, n);
+      set_info_for_track (cdda_backend, info, n,
+                          cdio_cddap_track_firstsector (cdda_backend->drive, n),
+                          cdio_cddap_track_lastsector (cdda_backend->drive, n));
       
       l = g_list_append (l, info);
     }
```

## 6. The libcdio commit, in full (on `libcdio-C` main `b4d38cf1`, 2026-12-17)

For a pull request at `github.com/libcdio/libcdio-C`. Origin: a reviewer of round 7 supplied the rewritten report
and the two-line fix; we reproduced every claim, wrote the test and the message.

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
with a790e8c2; 2.2.0 and earlier only have the first.

Compare the track number with the first and last track numbers of the
disc, and take the last track, not the track numbered as the count, for
the one that ends at the lead-out. Say in the doc comment that the
first track need not be 1.

test/driver/bincue.c checks the sector count of every track of sheets
that start at track 1, 2 and 5, and that the tracks next to them have
none.

Found through gvfs's audio-CD backend, which takes track durations
from this function for every track but the last.


diff --git a/lib/driver/track.c b/lib/driver/track.c
index bb9c56fd..084e9d0d 100644
--- a/lib/driver/track.c
+++ b/lib/driver/track.c
@@ -405,16 +405,19 @@ cdio_get_track_preemphasis(const CdIo *p_cdio, track_t u_track)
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
+      || u_track < u_first_track || u_track > u_last_track)
     return 0;
 
   start_lba = cdio_get_track_lba(p_cdio, u_track);
@@ -422,7 +425,7 @@ cdio_get_track_sec_count(const CdIo_t *p_cdio, track_t u_track)
     return 0;
 
   /* For the last track, use the leadout track to calculate sector count */
-  if (u_track == u_tracks) {
+  if (u_track == u_last_track) {
     next_lba = cdio_get_track_lba(p_cdio, CDIO_CDROM_LEADOUT_TRACK);
   } else {
     next_lba = cdio_get_track_lba(p_cdio, u_track + 1);
diff --git a/test/driver/bincue.c b/test/driver/bincue.c
index a6535597..ec1abac1 100644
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
+  static const track_t first[] = { 1, 2, 5 };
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
+        || (first[i] > 1 && 0 != cdio_get_track_sec_count(p_cdio, first[i] - 1))) {
+      printf("Incorrect: a track the tracks %u to %u don't have has sectors.\n",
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

History of the function, read in the project's repository: releases 2.1.1 and 2.2.0 have the simple form (a track
number above the count returns 0); commit `a790e8c2` (2025-09-04) rewrote it and added the second error; 2.3.0,
2.4.0 and main are identical. No issue or pull request about this function was found (searches of the
repository's issues, pull requests and history); a merged pull request, number 115, fixed a related error inside
the BIN/CUE driver.

The same assumption elsewhere in libcdio, **not touched** by this commit: loops in `src/cddb.c`,
`src/cdinfo-linux.c` and `src/cd-info.c` start at track 1 and compare with a count; the `cdrdao` and `nrg` image
drivers compare with the count too, safely as far as we read, because they always number from 1.

## 7. Tests

### 7.1 gvfs, simulated drives and images (containers)

Four sources at first (master, commit 1, the round-7 revision, the pushed commit), then the final code.

- Commit 1 against master: 70 of 70 output blocks identical.
- The final code against the round-7 revision: 70 of 70 matrix blocks identical; the twelve Track 0 cases identical
  in output, with the lookup count for a Track 0 file-info query 2 instead of 4; six disc images identical except
  image B of section 3.1.
- A tree built from the final commit itself gives the same results as the tested combination of the two candidate
  commits; the patched file is byte-identical.
- Builds with meson `--werror`, cdda backend only: no warning (Ubuntu 26.04: gcc 15.2, glib 2.88, libcdio 2.2.0).

### 7.2 gvfs in upstream's current configuration

gvfs master has moved 31 commits past our base (head `32c17da9`); none touches the backend. Both commits rebase
without conflict and the file is byte-identical. Upstream now requires glib 2.91, so this build was made on Fedora
rawhide (glib 2.91.0, gcc 16.2.1, libcdio 2.4.0, libcdio-paranoia 10.2+2.0.2) with upstream's unmodified build
files: no warning; rebased against unrebased: 70 of 70, 12 of 12 and 6 of 6 identical. (Against the Ubuntu run, 12
listing blocks differ by 20 bytes in every size: the WAV header carries the library's version string, 94 bytes there
and 114 on Ubuntu. The same on both trees.)

### 7.3 gvfs on a real disc, this exact code

The laptop's USB DVD drive with a 13-track audio CD (track 1 at sector 0, so no initial pregap); the backend built
from Ubuntu 24.04's gvfs source (1.54.4) with the already merged read-ahead change and these two commits, installed
in place, cases run through `gio` in the desktop session:

- refused at once with "No such file": Track 0, 00, 14, 99, 100, 257, 4294967297, 1junk, +1 and −2;
- file info refused for Track 0 and Track 14;
- the listing identical to the one made with the pushed commit on 2026-12-02;
- **all 13 tracks read in full; 13 of 13 identical to a direct `cd-paranoia` read**; `Track 01.wav` = `Track 1.wav`.

### 7.4 The leak fixes under a leak checker

The earlier test harness could not show these leaks: its stand-in for `g_vfs_job_failed_from_error()` freed the
caller's error itself. A copy of the harness was given stand-ins that behave as gvfs's real functions do (the
error is copied; the job frees its own copy) and the backend's code, unchanged, was compiled with AddressSanitizer
and LeakSanitizer, one process per case:

| Case | master | commit 1 | final code |
|---|---|---|---|
| five names that are not track names | leak, 5 allocations (the copied name) | none | none |
| open with a bad name | leak | none | none |
| file info with a bad name | leak | none | none |
| file info, track above the range | leak | none | none |
| file info, a non-audio track | leak | none | none |
| unmount while a file is open | leak (the busy error) | none | none |
| control: open and close Track 1 | none | none | none |

### 7.5 libcdio

- **The defect, three BIN/CUE images of 300, 150 and 450 sectors:**

  | Image | 2.2.0 | main | main + fix |
  |---|---|---|---|
  | tracks 1 to 3 | 300, 150, 450 | 300, 150, 450 | 300, 150, 450 |
  | tracks 2 to 4 | 300, 150, **0** | 300, **600**, **0** | 300, 150, 450 |
  | tracks 5 to 7 | **0, 0, 0** | **0, 0, 0** | 300, 150, 450 |

- **The patch file applies to a fresh checkout of main with `git am`.** Both of the project's build systems were
  run on three trees: main, main with the patch, and main with only the test part of the patch.

  | Build system | main | with the patch | with only the test |
  |---|---|---|---|
  | autotools `make check`, driver tests | 9 pass, 7 skipped | 9 pass, 7 skipped | **1 fails** (`bincue`) |
  | autotools, the other suites | unchanged on all three | | |
  | Meson `meson test` (56 tests) | 41 pass, 14 skipped, 1 expected failure | the same | **1 fails** (`bincue`) |

  With only the test, both report: track 3 of tracks 2 to 4 has 3 sectors, not 1; track 4 has 0, not 2; tracks 5, 6
  and 7 of tracks 5 to 7 have 0.

### 7.6 Limits

- **Real discs:** none with an initial pregap, none numbered above 1, no mixed-mode disc. Track 0, file info for it
  and those layouts are tested on simulated drives and images only.
- **Nothing tests file info followed by open of Track 0 through the mounted file system** (the use the maintainer's
  request is for); the backend mounts only real devices.
- **The simulated-drive harness compiles parts of the backend against stand-in job types;** the leak test drives
  only the busy path of `do_unmount()`.
- **Image B's layout** was not seen on a physical disc.
- **libcdio:** Linux only; `make check` ends with an error from the documentation build on every tree, patched or
  not; the 2.1.x release was read, not run.
- **gvfs's own CI** has not run on this revision (it runs after a push).

## 8. Texts to post (drafts)

### 8.1 gvfs, replies to the four review notes

On `has_pregap()`:

> Done: `has_pregap()` takes the first and last sector, and `do_open_for_read()` looks them up once.
> `do_query_info()` does the same now and passes them to `set_info_for_track()`.

On Track 0:

> Done: `query_info` now answers for `Track 0.wav` when the disc has an initial pregap (a regular `audio/x-wav`
> file with its size; no title, artist or duration, since there is no metadata entry for it). It is still not
> listed. While testing this I found that libcdio-paranoia reports a Track 0 range also when the first track is a
> data track that starts above sector 0; in a BIN/CUE image like that, Track 0 read back the data track's pregap.
> `has_pregap()` now also requires the first track to be audio.

On the libcdio report:

> Reported with a fix: <link to the libcdio pull request>. The function compares the track number with the track
> count; since its rewrite last year it also takes the track numbered as the count for the last one.

On the separate leak commit:

> Done: the leak fixes are the first commit now. While splitting I found one more of the same kind, the busy
> error in `do_unmount()`, and added it there.

### 8.2 gvfs, the comment with the push

> Sorry for the late reply; I missed the notification. Pushed two commits, rebased on master: the leak fixes, and
> the change itself with the points above. On my 13-track disc (no initial pregap) the invalid names are refused
> at once and all 13 tracks read identical to cd-paranoia. Track 0 and discs numbered above 1 are tested on
> simulated drives and BIN/CUE images only; there the output differs from the previous push in the file-info
> answers for `Track 0.wav` and `Track 00.wav` on a disc with a pregap, and in Track 0 being refused when the
> first track is data.

The merge request's description gets a short update section appended, not a rewrite.

### 8.3 libcdio, the pull request

Title: the commit's subject. Body:

> `cdio_get_track_sec_count()` compares the track number with the number of tracks, so it is only right when the
> first track is 1. For a BIN/CUE image of three tracks of 300, 150 and 450 sectors:
>
> | tracks | main | with this change |
> |---|---|---|
> | 1 to 3 | 300, 150, 450 | 300, 150, 450 |
> | 2 to 4 | 300, 600, 0 | 300, 150, 450 |
> | 5 to 7 | 0, 0, 0 | 300, 150, 450 |
>
> The "600" came with a790e8c2, which takes the track numbered as the count for the last track; 2.2.0 and earlier
> return 300, 150, 0 there.
>
> The change compares with the disc's first and last track numbers. `test/driver/bincue.c` gets a check for sheets
> starting at track 1, 2 and 5; it fails without the fix and passes with it, under both `make check` and
> `meson test` on Linux.
>
> Found through gvfs's audio-CD backend (GNOME/gvfs!369), which takes track durations from this function for every
> track but the last. I have no physical disc numbered above 1; this is tested with BIN/CUE images.
>
> Not changed here: the CDDB disc-id loops in `src/cddb.c` and `src/cdinfo-linux.c` and a loop in `src/cd-info.c`
> also count tracks from 1.

## 9. Questions for you

1. Section 3.1: is requiring an audio first track the right condition? Can you name a real disc layout where it
   would refuse a Track 0 that people can play today? Is it right to make this change inside this merge request?
2. Section 3.2 and the diff in 5.1: any defect in the new `do_query_info()` and `set_info_for_track()`, or in what
   `do_enumerate()` now passes?
3. Commit 2 as a whole, and its message: is anything in the message no longer true, or missing?
4. The libcdio commit: is the fix complete for this function, is the test sound (three one- and two-sector tracks
   on a four-sector image), does the message claim only what the table shows? Should the pull request mention the
   other loops at all?
5. The tests: is there a case that should still be run before pushing, given what is available (no pregap disc)?
6. The texts of section 8: anything wrong, unclear, or more than the reader needs? In particular the new paragraph
   to the maintainer about the data-first image.
7. Anything we did not ask.

## 10. Answer format

- A verdict for each of the three commits: push (or open) as is / after these changes (name them) / do not.
- A verdict for each text of section 8: post as is / with these changes / do not post.
- Findings numbered, each marked defect, risk or suggestion, with how sure you are.
- Say what you checked yourself (and against which source) and what you took from this page.

## Sources, if you check yourself

- gvfs: `gitlab.gnome.org/GNOME/gvfs` (mirrored on GitHub as `GNOME/gvfs`), base `926dd3cd`, master `32c17da9`; the
  file is `daemon/gvfsbackendcdda.c`; `daemon/gvfsjob.c` for the error functions.
- libcdio: `github.com/libcdio/libcdio-C`, main `b4d38cf1`; `lib/driver/track.c`, `test/driver/bincue.c`.
- libcdio-paranoia: `github.com/libcdio/libcdio-paranoia`, `lib/cdda_interface/toc.c`.
