# gvfs audio-CD backend: two commits answering a maintainer's review (part 1 of 3)

Written 2027-01-01. This page can be read alone. It is one of three parts of one review request; the
whole, with all five commits, exists as a single page too. Nothing here has been pushed, posted or
opened upstream. Section and item numbers are those of the whole page, so some are skipped here, and a
reference to a section that is not on this page points into one of the other parts.

**This part holds:** the two gvfs commits, the decisions behind them, their tests, and the texts to post on the gvfs merge request.

**The other parts:** part 2, the libcdio fix of `cdio_get_track_sec_count()` (the bug the gvfs maintainer asked us to report); part 3, two further libcdio commits (a test and an arithmetic change).

## What we ask of you

Please review this as you see fit. We would like your view of each piece shown here: the code and each text to be
posted. Corrections of any kind are welcome, and so is anything else you notice, whether or not it fits a heading
here. If you disagree with a choice of ours, please say so. Treat every statement on this page as a claim to
check; where you checked one yourself, say against which source. If something should be tested that was not, say
what.

A note on reading the patches: they are the patch files as `git format-patch` wrote them, without their first
lines (sender) and their last (git version). In a diff, an unchanged empty line is a line holding one space; if
your copy of this page lost such a space at the end of a block, `git apply` will call the patch corrupt.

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
- We missed his notification for eight days. The answer below is: two gvfs commits, three libcdio commits for a pull
  request, four replies, a push comment and a pull-request text.

## The decisions in the gvfs commits, and the evidence for each

**3.1 gvfs: `Track 0` only when the first track is audio.** libcdio-paranoia gives "track 0" a sector range
whenever the first track starts above sector 0, also when that track is data. On a disc image with a data track
after a 10 s pregap, gvfs master and our earlier pushed commit returned the data track's pregap as a WAV stream
(through the library's image driver) or hung (on a virtual drive). Commit 2 refuses it. It does not, and cannot
cheaply, tell whether the pregap of an audio first track holds audio: bytes that are not music there are returned
by every build (section 7, item 2).

**3.8 gvfs: a name that does not parse is refused before the drive's table is consulted.** In
`do_open_for_read()` the condition is `track_num == 0 || (track_num > 0 && is_audio_track (...))`. Without
`track_num > 0 &&` the parser's failure value (-1) would reach `is_audio_track()`, which asks libcdio for the
disc's first and last track before it compares. With a simulated drive that counts calls, each of
`Track 1junk.wav`, `Track 257.wav`, `Track +1.wav`, `Track  1.wav` and `Track .wav` made three driver calls
without the condition (the table itself was cached and not read again) and makes none with it. File info
returns early for such a name anyway.

The parser also requires the number to **start with a digit**. `g_ascii_string_to_unsigned()` is documented
to refuse leading whitespace and signs, but it lets one byte through: a vertical tab (0x0B), which GLib's own
whitespace test does not count and the number conversion underneath skips; after it a sign is accepted too.
Without the digit check, `Track \v1.wav` and `Track \v+1.wav` (\v for the byte 0x0B) opened track 1, and
`Track \v-0.wav` was taken for `Track 0`: seen in the harness, through the real daemon on the virtual drive
by `gio` and by the FUSE path, and on the 13-track disc, where `gio cat` of the first name returned the
54,503,010 bytes of track 1. With the check all of them are "No such file" and make no driver call. Of all
single bytes before the number only the digits are accepted now (swept on GLib 2.80, 2.88 and 2.91).

**3.9 gvfs: open, file info and the listing all refuse a track whose sector range is broken.** For an
ordinary audio track, libcdio-paranoia can report a negative sector, or a last sector before the first. Open
then fails with an error naming libcdio. File info and the listing must do the same, and this matters more
with this commit than on master: master lists only the tracks whose number is within the track count (none at all on a disc numbered 5 to 7),
and once
the listing goes by the disc's own numbers, a broken track would appear with a size and "can read" although
open refuses it. So `set_info_for_track()` returns FALSE for such a pair before any size is computed; file
info then fails with the same error as open, and the listing leaves the track out. The error is the
string the open path of this commit uses. Against master that is one new translatable string (master has
"Error from “paranoia” on drive" only), and the CDDA backend no longer uses "File doesn’t exist" (other backends do). There is no extra sector
lookup; the disc's first track number, which libcdio keeps, is asked for once more in `set_info_for_track()`. On a disc numbered from 1, master lists such a track with a size computed from the bad
pair; that changes too. `Track 0`, whose absence is "not found", is not affected. Evidence in 6.5. This
checks a negative or reversed pair; it is not a validation of a table of contents.

## 4. The two gvfs commits, in full (on gvfs master `7e915c7b`)

### 4.1 gvfs commit 1 of 2

```
Date: Fri, 18 Dec 2026 05:42:59 +0100
Subject: [PATCH 1/2] cdda: Fix leaks on failure paths

do_open_for_read() and do_query_info() allocate a GError for each
failure, pass it to g_vfs_job_failed_from_error(), which copies it, and
never free it. Use g_vfs_job_failed() there instead. do_unmount() does
the same when the file system is busy; free the error after use.

get_track_num_from_name() does not free its copy of the name when the
name is not a track name.
---
 daemon/gvfsbackendcdda.c | 21 ++++++++++-----------
 1 file changed, 10 insertions(+), 11 deletions(-)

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

### 4.2 gvfs commit 2 of 2

```
Date: Fri, 18 Dec 2026 05:43:56 +0100
Subject: [PATCH 2/2] cdda: Refuse to open invalid and non-audio tracks

With a 13-track disc in a USB drive, `gio cat` of Track 99.wav kept
the drive busy for more than five minutes until it was stopped, and
Track 257.wav returned track 1.

do_open_for_read() passes whatever number sscanf() finds in the file
name to libcdio without checking it. For Track 99 on that
disc, libcdio returns a negative error code where a sector number is
expected, and the first read that needs disc data sends paranoia
there. libcdio's track number is 8 bits wide, so 257 becomes 1.
Track 0 opens too; when the disc has no initial pregap, its sector
lookup also returns an error code. Nothing checks that a track is
audio either, so the data tracks of a mixed-mode disc would open as
well.

Parse the number with g_ascii_string_to_unsigned(), accepting digits
only, 0 to 99, and check that it starts with a digit, as that function
skips a vertical tab and then takes a sign. Leading zeros still work:
Track 01.wav is track 1.
query_info uses the same parser, so a name such as Track 1junk.wav,
which it treated as track 1, is now refused there too.

Open only audio tracks between the disc's first and last track
numbers; the first need not be 1. Check this in one helper shared
with do_query_info(), which used the track count as its upper bound.
Reject track access when libcdio cannot report the first or last
track number, or they are outside 1 to 99 or in the wrong order. If
libcdio still reports a negative sector, or a last sector before the
first, for an ordinary track, fail its open and its file info with an
error naming libcdio, and leave it out of the listing: until now such
a track, when listed, got a size computed from the bad range. This
includes a track of no length, which read as a WAV file holding only
its header.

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
track by its offset from the first track in set_info_for_track();
indexed by the track number, a listed track of a disc numbered above 1
got the metadata entry of a later track. A disc numbered above 1
was not at hand, so listing and file info were checked against a
simulated drive and, with the backend mounted, on a virtual drive.

On that 13-track disc, which has no initial pregap, Track 0, 14, 99,
257 and 1junk fail at once with "No such file", and Track 1 to 13
read as before. A disc with an initial pregap was not at hand, so
Track 0 was checked with simulated drives, disc images and, with the
backend mounted, on a virtual drive.

Fixes: https://gitlab.gnome.org/GNOME/gvfs/-/work_items/894
---
 daemon/gvfsbackendcdda.c | 163 +++++++++++++++++++++++++++++++++------
 1 file changed, 139 insertions(+), 24 deletions(-)

diff --git a/daemon/gvfsbackendcdda.c b/daemon/gvfsbackendcdda.c
index b5c490ca..4c1442ad 100644
--- a/daemon/gvfsbackendcdda.c
+++ b/daemon/gvfsbackendcdda.c
@@ -447,19 +447,72 @@ do_unmount (GVfsBackend *backend,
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
+      /* Parse only the number between "Track " and ".wav". It must start
+       * with a digit: g_ascii_string_to_unsigned() lets a vertical tab
+       * through, and a sign after it */
+      basename[strlen (basename) - strlen (".wav")] = '\0';
+      if (g_ascii_isdigit (basename[strlen ("Track ")]) &&
+          g_ascii_string_to_unsigned (basename + strlen ("Track "), 10,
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
@@ -610,6 +663,7 @@ do_open_for_read (GVfsBackend *backend,
                   const char *filename)
 {
   int track_num;
+  gboolean found;
   ReadHandle *read_handle;
   GVfsBackendCdda *cdda_backend = G_VFS_BACKEND_CDDA (backend);
 
@@ -618,7 +672,21 @@ do_open_for_read (GVfsBackend *backend,
   read_handle = g_new0 (ReadHandle, 1);
 
   track_num = get_track_num_from_name (job->filename);
-  if (track_num == -1)
+
+  /* Track 0 is looked up to learn whether the disc has an initial pregap */
+  found = track_num == 0 ||
+          (track_num > 0 && is_audio_track (cdda_backend, track_num));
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
@@ -626,9 +694,17 @@ do_open_for_read (GVfsBackend *backend,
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
@@ -826,19 +902,24 @@ do_close_read (GVfsBackend *backend,
   g_vfs_job_succeeded (G_VFS_JOB (job));
 }
 
-static void
-set_info_for_track (GVfsBackendCdda *cdda_backend, GFileInfo *info, int track_num)
+static gboolean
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
+
+  /* libcdio returns negative error codes on failure */
+  if (first < 0 || last < first)
+    return FALSE;
 
-  first = cdio_cddap_track_firstsector (cdda_backend->drive, track_num);
-  last = cdio_cddap_track_lastsector (cdda_backend->drive, track_num);
   content_size = (last - first + 1) * CDIO_CD_FRAMESIZE_RAW;
 
   header = create_header (cdda_backend, &header_size, content_size);
@@ -856,7 +937,12 @@ set_info_for_track (GVfsBackendCdda *cdda_backend, GFileInfo *info, int track_nu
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
@@ -869,6 +955,7 @@ set_info_for_track (GVfsBackendCdda *cdda_backend, GFileInfo *info, int track_nu
   g_file_info_set_icon (info, icon);
   g_object_unref (icon);
 
+  return TRUE;
 }
 
 #define SET_INFO(attr, value) if (value) g_file_info_set_attribute_string (info, attr, value);
@@ -883,6 +970,9 @@ do_query_info (GVfsBackend *backend,
 {
   GVfsBackendCdda *cdda_backend = G_VFS_BACKEND_CDDA (backend);
   int track_num;
+  gboolean found;
+  long first_sector = 0;
+  long last_sector = 0;
 
   //g_warning ("get_file_info (%s)", filename);
 
@@ -923,21 +1013,31 @@ do_query_info (GVfsBackend *backend,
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
+      if (!set_info_for_track (cdda_backend, info, track_num, first_sector, last_sector))
+        {
+          g_vfs_job_failed (G_VFS_JOB (job), G_IO_ERROR, G_IO_ERROR_FAILED,
+                            /* Translators: libcdio is the name of the cd access library */
+                            _("Error from “libcdio” on drive %s"), cdda_backend->device_path);
+          return;
+        }
     }
   
 
@@ -954,12 +1054,20 @@ do_enumerate (GVfsBackend *backend,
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
 
@@ -974,8 +1082,15 @@ do_enumerate (GVfsBackend *backend,
       g_file_info_set_display_name (info, name);
       g_free (name);
 
-      set_info_for_track (cdda_backend, info, n);
-      
+      /* a track whose sectors libcdio can't tell could not be opened */
+      if (!set_info_for_track (cdda_backend, info, n,
+                               cdio_cddap_track_firstsector (cdda_backend->drive, n),
+                               cdio_cddap_track_lastsector (cdda_backend->drive, n)))
+        {
+          g_object_unref (info);
+          continue;
+        }
+
       l = g_list_append (l, info);
     }
 
```

## Tests

### 6.1 gvfs

- **Simulated drives and disc images, in containers** (Ubuntu 26.04: gcc 15.2, glib 2.88, libcdio 2.2.0; the backend's code compiled
  into a harness there, since master's own build needs GLib 2.91: next item). Commit 1 against master: 70 of 70 output blocks identical. The final
  code against an earlier revision of this work: 70 of 70 blocks identical; twelve Track 0 cases identical in output (file-info
  lookups 2 instead of 4); six disc images identical except the data-first image with a pregap, where Track 0 is
  now refused. Against our pushed commit the output differs in the file-info answers for `Track 0.wav` and
  `Track 00.wav` on a disc with a pregap, and in that image.
- **On gvfs master.** Both commits, and commit 1 alone, build on master `7e915c7b` in Fedora rawhide (glib 2.91.0, which master requires; gcc 16.2.1; libcdio 2.4.0) with upstream's unmodified build files and warnings as errors: no warning. The harness results in that container are identical to those in the other one.
- **A real disc.** The laptop's USB DVD drive, a 13-track audio CD (track 1 at sector 0, so no initial pregap);
  the two commits on Ubuntu 24.04's gvfs 1.54.4 with the already merged read-ahead change, installed in place,
  cases run through `gio` in the desktop session: Track 0, 00, 14, 99, 100, 257, 4294967297, 1junk, +1 and −2
  refused at once with "No such file"; file info refused for Track 0 and Track 14; the listing identical to the
  one made with the pushed commit; all 13 tracks read in full, **the PCM of 13 of 13 identical to a direct
  `cd-paranoia` read** (audio data compared, WAV headers ignored); `Track 01.wav` = `Track 1.wav`. This run was
  made on 2026-12-18 with the revision of that day; the disc was read again on 2026-12-27 and, with the final code, on 2027-01-01 (6.4).
- **The leak fixes under a leak checker.** The backend's code, unchanged, compiled with AddressSanitizer and
  LeakSanitizer against stand-ins that behave as gvfs's real error functions (the error is copied; the job frees
  its own copy), one process per case: five names that are not track names; open with a bad name; file info with
  a bad name, with a track above the range, with a non-audio track; unmount while a file is open. **Master leaks
  in all six kinds of failure; commit 1 and the final code in none;** the control (open and close Track 1) is clean on all three.
- **The real daemon on a virtual CD drive** (new). Ubuntu 24.04 guest under QEMU; CDemu built from source (kernel
  module, daemon, image library); gvfs 1.54.4 with the backend's file replaced whole by that of upstream master, of
  our pushed commit, and of commit 2. CDemu renumbers every disc from 1; two local changes to it were needed for
  the images numbered 5 to 7, so those show that gvfs handles such a table of contents, not that CDemu produces
  one. Every case through `gio` with a time limit ("hangs" = killed at the limit). Tracks that exist read
  identically on all three builds, with the expected audio. What differs:

  | Case | master | pushed commit | commit 2 |
  |---|---|---|---|
  | no pregap: `Track 0`, `Track 99` | hangs | refused | refused |
  | `Track 257`, `Track 1junk` | returns track 1 | refused | refused |
  | one past the last track | an empty 114-byte file | refused | refused |
  | further past the last (`Track 14` on a 3-track disc) | hangs | not run | refused |
  | audio pregap: file info, then read, of `Track 0` | info refused; read returns the pregap | the same | info answers, size = bytes read, audio = the pregap |
  | numbered 5 to 7: the listing | empty | 5, 6, 7 | 5, 6, 7 |
  | numbered 5 to 7: file info and read of Track 5, 6, 7 by name | info refused; read returns the right audio | info answers; right audio | the same |
  | numbered 5 to 7: `Track 1` (on master also `Track 2`, `Track 3`) | hang | `Track 1` refused | `Track 1` refused |
  | numbered 2 to 4: the listing | Track 2 and Track 3 only | 2, 3, 4 | 2, 3, 4 |
  | numbered 2 to 4: Track 4 | file info refused; read by name returns its audio | info and read right | the same |
  | numbered 2 to 4: `Track 1`; `Track 5` | hangs; an empty 114-byte file | refused | refused |
  | data track 1 at sector 0: `Track 1` | hangs | refused | refused |
  | data track 1 after a pregap: `Track 0` | hangs after two zero sectors | hangs the same way | refused |
  | audio track 1 whose pregap holds data-like bytes: `Track 0` | returned | returned | returned, and info answers |

  After one hang every later request in that session hung, until the daemon was restarted. Through the library
  alone (BIN/CUE image) the data track's pregap came back as a WAV stream; this virtual drive
  refuses to read data sectors as audio, hence the hang. Either way commit 2 refuses it.
- **The leak fixes in the real daemon** (new; AddressSanitizer and LeakSanitizer builds of the daemon on that
  drive). Master leaks at `do_open_for_read`, at three places of `do_query_info`, at `do_unmount` (busy) and in the
  name parser; commit 2 at none of them. One leak remains on every build: 72 bytes in 3 objects per mount, from
  `fetch_metadata()` (the track structures are never freed), an older defect not touched here. The pushed
  commit, run the same way: no leak on the bad-name and out-of-range paths; it still leaks on the busy
  unmount, which commit 1 here fixes.

### 6.3 Both fixes together, with the real daemon on the virtual drive (2026-12-27 to 2027-01-01)

The real `gvfsd-cdda` (Ubuntu's gvfs 1.54.4 with the backend file of master, or of our commits) on CDemu in the guest, with libcdio-paranoia 10.2+2.0.1 and gvfs rebuilt against each of two libcdio builds: **A**, unfixed main, and **B**, with our three commits; which library the daemon had loaded was read from its memory map in every run (the two builds sit in different directories, and the mapped paths show which). Run on 2026-12-27 and 12-30 with the gvfs code as it then was, and on 2027-01-01 with the final backend; where a check was run more than once the results are identical unless said.

- **Three discs of three audio tracks** of 300, 150 and 450 sectors (4 s, 2 s, 6 s), numbered 1 to 3, 2 to 4 and 5 to 7, each track with its own CD-TEXT title and artist (CDemu passes CD-TEXT through). Numbered 1 to 3: every build shows every track with its own title, artist and duration. Numbered 2 to 4:

  | File (expected) | our gvfs + A | our gvfs + B | master + A | master + B |
  |---|---|---|---|---|
  | Track 2 (title 1, artist 1, 4 s) | title 1, no artist, 4 s | title 1, no artist, 4 s | title 2, artist 2, 8 s | title 2, artist 2, 2 s |
  | Track 3 (title 2, artist 2, 2 s) | title 2, artist 2, **8 s** | all as expected | title 3, artist 3, 6 s | title 3, artist 3, 6 s |
  | Track 4 (title 3, artist 3, 6 s) | all as expected | all as expected | not listed | not listed |

  Numbered 5 to 7: master lists nothing with either library. Our gvfs lists all three with their own titles; durations with A are **0 s, 0 s**, 6 s and with B 4 s, 2 s, 6 s; the first track again has no artist.
- **So:** the gvfs commit looks each listed track's metadata up at the right place, where master takes the entry of the next track; the durations need the libcdio fix. With both, everything is as expected except one thing neither fix causes: **the first track's artist is missing on the two discs numbered above 1**, also with Ubuntu's libcdio 2.1.0. The drive sends it. Feeding the drive's raw CD-TEXT packs to libcdio's decoder (`cdtext_data_init()` in `lib/driver/cdtext.c`) in a container located it there, and further runs with generated packs gave the rule: the decoder takes a track number from each pack's header and adds one at every end of string, so every string that **ends** in the pack in which the disc's own string ends is stored under track 1, 2, 3 and so on instead of the disc's first track onward; a string that only starts there and ends in a later pack is right. With short strings a title can be lost or moved as well. Of 1,302 generated discs (disc string 0 to 30 bytes, track strings 1 to 14, first track 1, 2 or 5) the decoder is right on all 434 numbered from 1 and wrong on 159 of 434 numbered from 2 and on 159 of 434 numbered from 5. That is a separate libcdio defect, not changed here; a one-statement change decodes all of them right. Not checked: CDemu's encoder, the wording of the standard, a pressed disc.
- **A mixed-mode disc numbered above 1:** track 5 audio (300 sectors), track 6 data (MODE1/2352, 225 sectors), track 7 audio (450 sectors), with CD-TEXT, with and without 10 s of audio before track 5. (Its disc-level CD-TEXT strings were chosen so that the defect above does not strike; this disc does not test it.)

  | | master | our gvfs, library B | our gvfs, library A |
  |---|---|---|---|
  | listing | nothing | Tracks 5 and 7 | the same |
  | Track 5: file info | refused | 705,712 bytes, its own title and artist, 4 s | the same, but **0 s** |
  | Track 7: file info | refused | 1,058,512 bytes, its own title and artist, 6 s | the same |
  | Tracks 5 and 7 read by name | the image's audio | the image's audio, sector for sector | the same |
  | Track 6 (data): file info, read | refused; the read **hangs** | both refused at once (not found) | the same |
  | `Track 0`, disc without pregap | the read **hangs** | refused | refused |
  | `Track 0`, disc with pregap | file info refused; read gives the pregap | 1,764,112 bytes, the pregap's audio | the same |

  Track 7 has its own title, artist and duration although a data track lies between: the metadata index counts every track of the disc, as the list it indexes does.
- **Names with a vertical tab** (3.8), on two discs numbered 1 to 3, one without an initial pregap and one with: with the backend as it was before the digit check, `gio cat` and a read through the FUSE path of `Track \v1.wav` and `Track \v+1.wav` return track 1, and `Track \v-0.wav` returns the pregap where there is one; nothing in front of the backend rejects such a name. With the final backend each is "No such file" (7 to 17 ms through `gio`, about 1 ms through FUSE).
- **Open path on the final daemon:** `gio cat` of `Track 1junk.wav`, `Track 257.wav`, `Track +1.wav`, `Track 99.wav` and of `Track 0.wav` on a disc without pregap: each refused within 10 ms with "No such file"; `Track 1.wav` reads with the size file info gave; on the disc with a pregap, `Track 0.wav` has file info of 1,764,112 bytes and reads that many.
- **Through gvfsd-fuse:** `ls` of the mount shows Tracks 1 to 3 and not Track 0; `stat` of `Track 0.wav` by name gives 1,764,112 bytes; reading it by name, `cp` and `gio cat` give the same bytes (one SHA-256); `Track 4.wav` and `Track 1junk.wav` give "No such file or directory".
- **Leak checker on the daemon** (run with the backend as it was before the digit check): one record names the backend, the 72 bytes of section 7, item 5; the same before and after the change of 3.9.
- **Stand-in harness, final code against the code without the changes of 3.8 and 3.9:** 70 of 70 output blocks, 12 of 12 Track 0 cases and 6 of 6 image blocks identical (those blocks hold no broken range and no vertical tab); the call counts of 3.8; a sweep of 1,173 names (every single byte before, after and inside the number; pairs of whitespace and sign bytes before it; boundary numbers) in which no accepted name is anything but digits, on GLib 2.80, 2.88 and 2.91; no leak report on the bad-name, valid and broken-range paths, with a deliberate leak caught as a control.

### 6.4 The 13-track disc with the final gvfs code (2027-01-01)

The comment to be posted says what the 13-track disc showed "with the two commits", so the disc was read with the final code, on 2027-01-01 (and before that on 2026-12-18 and 12-27 with the code of those days, with the same results for what existed then). Ubuntu's gvfs `1.54.4-0ubuntu1~24.04.5` with the merged read-ahead change and the two commits as they are now was built in a container against the same library versions as the laptop's (libcdio 2.1.0, libcdio-paranoia 10.2+2.0.1, GLib 2.80); as a control, the previous build was first rebuilt by the same recipe and came out bit-identical. On the laptop, with the same disc (its listing byte-identical to that of 12-18) and the running backend's checksum read from the process:

- refused in 13 to 16 ms each: Track 0, 00, 14, 99, 100, 257, 4294967297, 1junk, +1, -2, a name with two spaces before the number, one with no number, and the three names with a vertical tab of 3.8;
- file info refused for Track 0 and Track 14 ("The file does not exist or isn't an audio track") and for `Track 1junk.wav` ("No such file");
- all 13 tracks read through gio and through `cd-paranoia`: 13 of 13 identical in PCM, with the same checksums as on 12-18 and 12-27; `Track 01.wav` equals `Track 1.wav`;
- **before and after the digit check, on this disc:** with the build of 12-27, `gio cat` of `Track \v1.wav` returned 54,503,010 bytes, the whole of track 1, and `gio info` gave that size; with the final build it is "No such file" in 15 ms, and `Track 1.wav` still reads its 54,503,010 bytes.

The disc has no initial pregap, is numbered from 1 and has no broken range, so it shows nothing about those cases.

### 6.5 A broken sector range (3.9)

- **A reviewer's image, with the real libraries.** A BIN of 1,800 sectors and a CUE sheet with three audio tracks numbered 5 to 7, of which tracks 5 and 6 have the same start (`INDEX 01 00:10:00`, after an `INDEX 00 00:00:00` of track 5): libcdio-paranoia gives track 5 the sectors 750 to 749, a range of no length. The backend compiled unchanged from each tree against libcdio 2.2.0 and against libcdio main, the job functions replaced by stand-ins:

  | | master | before 3.9 | now |
  |---|---|---|---|
  | listing | nothing | Tracks 5, 6, 7 | Tracks 6, 7 |
  | file info, Track 5 | refused (not found) | size 114 (112 with libcdio main: the WAV header holds the library's version string), can-read | refused, error naming libcdio |
  | open, Track 5 | opens sectors 750 to 749 | refused | refused |

  The same sheet numbered 1 to 3: master and the revision before 3.9 list the broken track with a header-only size; now it is left out and its file info is refused. Tracks 6 and 7, and `Track 0` (the pregap, sectors 0 to 749), are the same before and after.
- **The same through the real daemon on the virtual drive** (CDemu carries the sheet unchanged), all daemons with libcdio B:

  | Numbered 5 to 7 | master | before 3.9 | now |
  |---|---|---|---|
  | `gio list -l` | nothing | Tracks 5 (112 bytes), 6, 7 | Tracks 6 and 7 |
  | `gio info`, Track 5 | exit 2, does not exist | size 112, can-read | exit 2, error naming libcdio |
  | `gio cat`, Track 5 | exit 0, 112 bytes (a WAV header) | exit 2, error naming libcdio | the same |

  Numbered 1 to 3, master lists the broken track with 112 bytes and `gio cat` of it gives those 112 bytes with exit 0. **That is a visible difference from master on a disc numbered from 1:** a track of no length was an empty WAV file there and is an error now, for open since the first form of this commit, for file info and the listing since 3.9. Healthy tracks and `Track 0` read the same from all three daemons.
- **Simulated drive, six set-ups** (last sector before the first by one and by two; first sector negative; last sector negative; the track after the last), nine broken tracks in all: before 3.9 each was listed with a size, five times a negative one shown as a huge unsigned number (for example 18446744073709549378), once a header-only 114 bytes, three times a plausible-looking size (for example 7,999,266 bytes) for a track that open refuses. Now none gets a size, and valid tracks are unchanged.
- **Leaks on the new paths:** none; as a control, with the release in the new skip branch of the listing removed, the same run reports a leak.
- **Limits:** on the virtual drive only the range of no length could be produced; reversed ranges and negative sectors only on the simulated drive. Nothing here shows that pressed discs with such a table exist. On the noise-filled test image the healthy tracks came back with the two bytes of every sample swapped, identically from master and from our commits; the cause was not examined (libcdio-paranoia chooses a byte order from the audio).

## What remains untested or unchanged, with the reason

1. **No physical disc with an initial pregap, numbered above 1, or with a data first track.** None at hand. These
   layouts are tested with disc images and on a virtual drive (CDemu, changed locally to keep an image's track
   numbers, because it renumbers from 1).
2. **An audio first track does not prove that the pregap holds audio** (the CD-i Ready format; we have no such
   disc). Every build, commit 2 included, returns such bytes as `Track 0.wav`. gvfs master does so today; the
   commit does not change it and its texts do not claim otherwise.
3. **A track of no length is an error with commit 2, where master gives an empty WAV file** (6.5; produced
   only with a sheet whose two tracks have the same start). We know of no pressed disc with such a table.
6. **Neither project's CI has run on this.** gvfs's runs after a push, libcdio's on a pull request.

The daemon on the virtual drive was built from Ubuntu's gvfs 1.54.4 with the backend file replaced, not from
master; master with both commits was built, not run as a daemon.

## Texts to post

### 8.1 gvfs, replies to the maintainer's four review notes

On `has_pregap()`:

> Done: `has_pregap()` takes the first and last sector, and `do_open_for_read()` looks them up once.
> `do_query_info()` does the same now and passes them to `set_info_for_track()`.

On Track 0:

> Done: `query_info` now answers for `Track 0.wav` when there is an initial pregap before an audio first track (a
> regular `audio/x-wav` file with its size, no track metadata). It is still not listed. `has_pregap()` now also
> requires the first track to be audio: libcdio-paranoia reports a Track 0 range for a data first track that
> starts above sector 0 too, and opening it returned those data sectors as a WAV stream from a BIN/CUE image and
> hung on a virtual drive.

On the libcdio report:

> Reported with a fix and a test: <link to the libcdio pull request>. The function compares the track number with
> the track count, also when it decides which track is the last.

On the separate leak commit:

> Done: the leak fixes are the first commit now. While splitting I found one more of the same kind, the busy
> error in `do_unmount()`, and added it there.

### 8.2 gvfs, the comment with the push

> Sorry for the late reply; I missed the notification. Pushed two commits, rebased on master: the leak fixes, and
> the change itself with the points above. Both build on master without warnings. On my 13-track
> disc (no initial pregap), with the two commits on Ubuntu's gvfs 1.54.4, the invalid names are refused at once and
> the PCM of all 13 tracks matches direct cd-paranoia reads. I have no disc with an initial pregap or
> numbered above 1, so those are tested with BIN/CUE images, and with gvfsd-cdda (Ubuntu's 1.54.4 with these commits) mounted on a CDemu virtual drive in a VM. CDemu
> renumbers tracks from 1, so for numbering above 1 I changed it locally to keep the image's track numbers. On
> the virtual drive, `gio info` then `gio cat` of `Track 0.wav` gives the pregap with a matching size, discs numbered 2 to 4 and 5 to
> 7 list and read, and Track 0 is refused when the first track is data. Through gvfsd-fuse, `Track 0.wav` is not listed and can
> be stat'ed and read by name. One difference from master also on a disc numbered from 1: a track of no
> length, which read as a WAV header alone, is refused now (I could produce that only with an image).

### 8.3 gvfs, an update appended to the merge-request description (the existing description stays)

> **Update, January 2027** (after the second review)
>
> - Two commits now: the leak fixes on failure paths first, then this change.
> - `Track 0.wav` (the hidden pregap) is kept: it opens when the disc has an initial pregap before an audio first
>   track, `query_info` answers for it, and it is not listed. On a disc without such a pregap it is refused.
> - Track numbers are parsed strictly (digits only, 0 to 99), and the sector range of a track is looked up once
>   per open or query.
> - Track durations come from `cdio_get_track_sec_count()` for every track but the last; that function is wrong
>   for discs numbered above 1, which is reported to libcdio with a fix: <link>. Until libcdio has it,
>   such a disc shows some wrong durations with this change too (on the test discs: 8 s for a 2 s track with libcdio 2.3.0, 2.4.0 and main at `dac414ae`; 0 s for
>   tracks 5 and 6 of a disc numbered 5 to 7). On the test discs the file sizes matched the bytes read: they come
>   from the track's sector range, not from that function. Titles and artists are looked up by the right track;
>   on such discs short CD-TEXT strings can still be missing or belong to another track, because libcdio's
>   CD-TEXT decoder numbers some of them from 1 (on both audio-only test discs numbered above 1 the first track's artist was missing; a
>   separate bug, not changed here).
> - On a disc numbered above 1, master loses the tracks whose number is above the track count: they are missing
>   from the listing and file information is refused for them, though one opened by name is read. Numbered 2 to
>   4, it lists 2 and 3, each with the metadata entry of the track after it; numbered 5 to 7, it
>   lists nothing. With this change all audio tracks of these layouts are listed and can be
>   queried and read. Tested on a CDemu virtual drive changed locally to keep the image's track numbers; I have
>   no such disc.
> - If libcdio reports a negative sector, or a last sector before the first, for an ordinary audio track,
>   opening it and asking for its file info fail with an error naming libcdio, and the track is left out of the
>   listing. Until now such a track, when listed, got a size computed from the bad range; a track of no length
>   read as a WAV file holding only its header.
> - One translatable string is new, `Error from “libcdio” on drive %s`, beside the existing one for “paranoia”;
>   the CDDA backend no longer uses `File doesn’t exist`.
> - Tested as in the comment of the push, with libcdio-paranoia 10.2+2.0.1. gvfs accepts much older releases of
>   it; some of those misreport or refuse a disc numbered above 1, which this change cannot help.

## Sources, if you check yourself

- gvfs: `gitlab.gnome.org/GNOME/gvfs` (mirrored on GitHub as `GNOME/gvfs`), master `7e915c7b`;
  `daemon/gvfsbackendcdda.c`, `daemon/gvfsjob.c`.
- libcdio: `github.com/libcdio/libcdio-C`, main `dac414ae`; `lib/driver/track.c`, `lib/driver/cd_types.c`,
  `lib/driver/FreeBSD/freebsd.c`, `lib/driver/image/cdrdao.c`, `lib/driver/image/bincue.c`,
  `test/driver/bincue.c`, `test/driver/track.c`, `src/cddb.c`, `src/cd-info.c`, `.github/workflows/`.
- libcdio-paranoia: `github.com/libcdio/libcdio-paranoia`, `lib/cdda_interface/toc.c`.
- CDemu: `github.com/cdemu/cdemu`.
