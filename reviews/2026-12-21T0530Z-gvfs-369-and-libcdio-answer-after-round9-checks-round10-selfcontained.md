# gvfs audio-CD backend and libcdio: the answer to the maintainer's review, after the checks of round 9 (review round 10)

Written 2026-12-21. Self-contained: all code, all test results and all texts to post are on this page. Nothing here
has been pushed, posted or opened.

## What we ask of you

Please review this as you see fit. We would like your view of each piece: the two gvfs commits, the three libcdio
commits, and each text to be posted (sections 4 to 6 and 9). Corrections of any kind are welcome, and so is
anything else you notice, whether or not it fits a heading here. If you disagree with a choice of ours or with
what an earlier round concluded, please say so. Treat every statement on this page as a claim to check; where you
checked one yourself, say against which source. If something should be tested that was not, say what.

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

## 2. What the earlier rounds settled

| Round | Outcome |
|---|---|
| 7 | Both gvfs commits could be pushed; our first libcdio report was outdated. Two code points in gvfs that most reviewers advised leaving were investigated by experiment; both were real and are fixed: Track 0 is offered only when the first track is audio (a data track's pregap had been returned as a WAV stream), and file info looks a track's sectors up once |
| 8 | No code defect in any commit. One suggestion, a range guard in libcdio, we declined without measuring; that was a mistake. An experiment (section 3) showed that the fix had dropped a refusal the old code made, that the suggested guard refused valid tracks, and that a per-track guard was right |
| 9 | No code defect. Four sentences of ours were wrong or unchecked, and several questions needed data. Each was put to an experiment (section 3). The gvfs commits are unchanged; the libcdio fix is unchanged in code; two libcdio commits were added |

## 3. What changed since round 9, and the experiments behind it

**3.1 The guard in the libcdio fix (from round 8, unchanged).** The fix compares the track number with the disc's
first and last track numbers. A driver that reports its own numbers stood in for back ends we cannot run: 9 first
tracks x 6 counts x 256 track numbers = 13,824 cases, under AddressSanitizer and UBSan, with a driver that checks
its index and one that does not. Without a guard the fix answered for 598 cases the old code refused (track 0 with
a first track of 0: 4; track numbers of 100 and above: 594). A guard on the whole range (refuse when first or last
is outside 1 to 99) removed them but refused 503 tracks that are valid. A guard on the track asked for (refuse a
track number outside 1 to 99) removed them and refused no valid track. That one is in the fix.

**3.2 Our sentence about what the old code refused was wrong.** We wrote that the fix "keeps refusing track 0 and
track numbers above 99, as the comparison with the count did". The old code always refused track 0; it refused a
number above 99 only when that number was above the track count. The guard on numbers above 99 is new behaviour.
The commit message and the pull-request text now say so (sections 6.1 and 9.4).

**3.3 The signed overflow is reachable.** The function ends with a subtraction of two signed 32-bit values. We
had written that no back end can supply values that overflow it, because track starts come from minute, second
and frame fields. That is true of the Linux, NetBSD, Solaris and Windows drivers and of NRG and BIN/CUE images.
It is false for two back ends: the FreeBSD driver takes each start as a 32-bit value from the drive
(`freebsd.c:783`), and in the cdrdao image driver a sum of track lengths can wrap (`cdrdao.c:1001`). Observed:
libcdio's FreeBSD driver code, run in a FreeBSD 15.1 guest with the `ioctl()` answers supplied by the test
program, reports `track.c: runtime error: signed integer overflow: 2147483647 - -1 cannot be represented in type
'lba_t' (aka 'int')`; a crafted cdrdao TOC file does the same. Not shown: that a physical drive hands such a table
through FreeBSD's kernel. The third libcdio commit subtracts as unsigned (section 6.3).

**3.4 The BIN/CUE test does not protect the guard line.** With the guard line removed, `bincue` and the existing
`track` test still pass, because the image drivers never report a track number outside 1 to 99. The second
libcdio commit adds a small driver to `test/driver/track.c` (section 6.2): without the guard line it fails with
eight lines such as "Incorrect: track 100 of a disc with 99 tracks from 2 has 100 sectors, not 0."; with it, it
passes.

**3.5 A count that did not add up.** We had reported 1,372 out-of-bounds reads on the old code with the unchecked
driver. A reviewer computed 2,127. Both are right: the driver now records every index it is asked for; 2,127
cases index outside the table, the memory checker reported 1,372 of them, and the other 755 read 108 to 1,016
bytes before the table, inside another live allocation where the checker cannot see it. With the fix: 0 and 0.

**3.6 The `make check` documentation error was our own set-up.** `doc/version.texi` is built only in maintainer
mode, which the project's `autogen.sh` switches on and we had not. Configured as the project does, `make check`
exits 0 with and without the fix. The sentence about the error is gone from the pull-request text.

**3.7 The other caller benefits.** `cdio_guess_cd_type()` in `cd_types.c` uses the function to bound its reads
of a data track. On images with a real ISO 9660 data track: numbered from 1, no change; for audio-audio-data
numbered 2 to 4 and 5 to 7, and data-audio-audio numbered 5 to 7, the old code does not recognise the file system
(the length is 0) and the fix does; data-audio-audio numbered 2 to 4 is recognised by both. No sanitizer report.

**3.8 A reviewer's 4,851 combinations.** All 16.7 million combinations of first track, count and track number
through the real function: with the fix, 4,851 cases with a track number in 1 to 99 are refused because the last
track computes to 255, the library's error value. In none of them are first, last and track all within 1 to 99.
The old code refused 82,075 cases in which all three are within 1 to 99; the fix refuses none.

**3.9 Other platforms.** FreeBSD 15.1 (clang 19) and NetBSD 11.1 (gcc 12) in QEMU, and a MinGW cross build under
Wine: on each, `bincue` passes on main and with the fix and fails with only the test part, with the same eight
lines as on Linux (FreeBSD: autotools and Meson; NetBSD: autotools; Wine: `bincue.exe` alone).

**3.10 gvfs: the real daemon on a virtual CD drive.** Until now unusual disc layouts were tested with a harness
that compiles parts of the backend, and with images through the library. Now the real `gvfsd-cdda` was mounted
on a CDemu virtual drive in a QEMU guest and driven with `gio`; results in section 7.1. No gvfs code changed.

**3.11 Has the libcdio defect been reported before?** The project's issues and pull requests, open and closed,
were searched. Several concern numbering above 1 in individual drivers (#85, #115, #122, #129, #132) and #34 is
the change that brought the second error; none covers this function.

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

## 5. gvfs commit 2 of 2, in full (on commit 1; unchanged since round 9)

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

## 6. The three libcdio commits, in full (on `libcdio-C` main `643d9b5b`)

Commit 1 is the fix of rounds 8 and 9 with a reworded message and one typo corrected in the comment it edits
("an the next"); its code is unchanged. Commits 2 and 3 are new. Each can be taken or dropped on its own, except
that the test case in commit 3 uses the driver of commit 2.

### 6.1 Commit 1 of 3

```
Date: Fri, 18 Dec 2026 10:52:33 +0100
Subject: [PATCH 1/3] cdio_get_track_sec_count: use the disc's track numbers,
 not their count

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
the one that ends at the lead-out.

Keep refusing track 0, and explicitly refuse track numbers above 99
even when the driver reports a larger range: several back ends take
the first and last track numbers from the drive without checking them.

Say in the doc comment that the first track need not be 1.

test/driver/bincue.c checks the sector count of every track of sheets
that start at track 1, 2, 5 and 97, and that the track numbers next to
them have none.

Found through gvfs's audio-CD backend, which takes track durations
from this function for every track but the last.
---
 lib/driver/track.c   | 14 ++++++++----
 test/driver/bincue.c | 54 +++++++++++++++++++++++++++++++++++++++++++-
 2 files changed, 62 insertions(+), 6 deletions(-)

diff --git a/lib/driver/track.c b/lib/driver/track.c
index bb9c56fd..df66dbdf 100644
--- a/lib/driver/track.c
+++ b/lib/driver/track.c
@@ -403,18 +403,22 @@ cdio_get_track_preemphasis(const CdIo *p_cdio, track_t u_track)
 }
 
 /**
-  Return the number of sectors between this track an the next.  This
+  Return the number of sectors between this track and the next.  This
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

### 6.2 Commit 2 of 3

```
Date: Mon, 21 Dec 2026 06:18:51 +0100
Subject: [PATCH 2/3] test: check cdio_get_track_sec_count() with a driver that
 reports odd numbers

The image drivers refuse track numbers outside 1 to 99, so a test with
BIN/CUE images can't tell whether cdio_get_track_sec_count() answers 0
for such a track when a driver reports it, as the check on u_track
against CDIO_CD_MIN_TRACK_NO and CDIO_CD_MAX_TRACKS makes it do.

Add a small driver to test/driver/track.c that reports the first track
and the number of tracks it is told to, and check every track number
from 0 to 255 on discs that start at track 1, 0, 2 and 97, and on one
that starts at 250. Tracks 1 to 99 of the driver's range have their
length, any other track has 0. This needs lib/driver for cdio_private.h
when building the test.
---
 test/driver/Makefile.am |  1 +
 test/driver/meson.build |  2 +-
 test/driver/track.c     | 72 ++++++++++++++++++++++++++++++++++++++++-
 3 files changed, 73 insertions(+), 2 deletions(-)

diff --git a/test/driver/Makefile.am b/test/driver/Makefile.am
index 2bb40388..3218a9e9 100644
--- a/test/driver/Makefile.am
+++ b/test/driver/Makefile.am
@@ -52,6 +52,7 @@ nrg_LDADD        = $(LIBCDIO_LIBS) $(LTLIBICONV)
 osx_LDADD        = $(LIBCDIO_LIBS) $(LTLIBICONV)
 
 track_SOURCES      = track.c
+track_CPPFLAGS     = $(AM_CPPFLAGS) -I$(top_srcdir)/lib/driver
 track_LDADD        = $(LIBCDIO_LIBS)
 
 solaris_LDADD    = $(LIBCDIO_LIBS) $(LTLIBICONV)
diff --git a/test/driver/meson.build b/test/driver/meson.build
index 2e6983ca..c9ac9897 100644
--- a/test/driver/meson.build
+++ b/test/driver/meson.build
@@ -23,7 +23,7 @@ driver_tests = {
 foreach name, extra : driver_tests
   exe = executable('driver-' + name, name + '.c', extra,
     c_args: driver_test_c_args,
-    include_directories: test_inc,
+    include_directories: test_inc + [include_directories('../../lib/driver')],
     dependencies: libcdio_dep,
   )
   test(name, exe,
diff --git a/test/driver/track.c b/test/driver/track.c
index 7a2cf791..cb5b60c7 100644
--- a/test/driver/track.c
+++ b/test/driver/track.c
@@ -19,7 +19,7 @@
    Regression test for lib/driver/track.c
 
    To compile as standalone program:
-gcc -g3 -Wall -DHAVE_CONFIG_H -I../.. -I../../include track.c ../../lib/driver/.libs/libcdio.a -o track
+gcc -g3 -Wall -DHAVE_CONFIG_H -I../.. -I../../include -I../../lib/driver track.c ../../lib/driver/.libs/libcdio.a -o track
 */
 
 #ifdef HAVE_CONFIG_H
@@ -43,6 +43,7 @@ gcc -g3 -Wall -DHAVE_CONFIG_H -I../.. -I../../include track.c ../../lib/driver/.
 #include <cdio/cdio.h>
 #include <cdio/cd_types.h>
 #include <cdio/logging.h>
+#include "cdio_private.h"
 
 #ifndef DATA_DIR
 #define DATA_DIR "../data"
@@ -60,12 +61,72 @@ log_handler (cdio_log_level_t level, const char message[])
   }
 }
 
+/* A driver that reports the first track and the number of tracks it is
+   told to, and whose tracks are 100 sectors long. Like the real drivers
+   it only answers for the tracks it reports and for the lead-out. */
+static track_t fake_first, fake_num;
+
+static track_t
+fake_get_first_track_num(void *p_env)
+{
+  return fake_first;
+}
+
+static track_t
+fake_get_num_tracks(void *p_env)
+{
+  return fake_num;
+}
+
+static lba_t
+fake_get_track_lba(void *p_env, track_t i_track)
+{
+  if (CDIO_CDROM_LEADOUT_TRACK == i_track)
+    return 100 * fake_num;
+  if (i_track < fake_first || i_track >= fake_first + fake_num)
+    return CDIO_INVALID_LBA;
+  return 100 * (i_track - fake_first);
+}
+
+/* A CD has tracks 1 to 99, so the sector count of any other track number
+   is 0 even if a driver reports it; the tracks that the driver reports
+   within 1 to 99 have their length, wherever the numbering starts */
+static int
+check_sec_count(track_t i_first, track_t i_num)
+{
+  CdIo_t cdio;
+  unsigned int u;
+  int ret = 0;
+
+  memset(&cdio, 0, sizeof(cdio));
+  cdio.op.get_first_track_num = fake_get_first_track_num;
+  cdio.op.get_num_tracks = fake_get_num_tracks;
+  cdio.op.get_track_lba = fake_get_track_lba;
+  fake_first = i_first;
+  fake_num = i_num;
+
+  for (u = 0; u < 256; u++) {
+    unsigned int want = (u >= 1 && u <= 99 && u >= i_first
+                         && u < (unsigned int) i_first + i_num) ? 100 : 0;
+    unsigned int got = cdio_get_track_sec_count(&cdio, u);
+
+    if (got != want) {
+      printf("Incorrect: track %u of a disc with %u tracks from %u has %u "
+             "sectors, not %u.\n", u, (unsigned int) i_num,
+             (unsigned int) i_first, got, want);
+      ret = 1;
+    }
+  }
+  return ret;
+}
+
 int
 main(int argc, const char *argv[])
 {
   CdIo_t *cdObj;
   track_t i_track;
   lsn_t lsn;
+  int ret;
 
   cdio_log_set_handler (log_handler);
 
@@ -108,5 +169,14 @@ main(int argc, const char *argv[])
 
   cdio_destroy(cdObj);
 
+  /* first track 0, the first track above 1, and numbers above 99 */
+  ret = check_sec_count(1, 3);
+  ret |= check_sec_count(0, 3);
+  ret |= check_sec_count(2, 99);
+  ret |= check_sec_count(97, 4);
+  ret |= check_sec_count(250, 5);
+  if (ret)
+    return 5;
+
   return 0;
 }
```

### 6.3 Commit 3 of 3

```
Date: Mon, 21 Dec 2026 06:19:03 +0100
Subject: [PATCH 3/3] cdio_get_track_sec_count: subtract as unsigned

cdio_get_track_sec_count() subtracts two lba_t values and converts the
result to unsigned int. lba_t is signed, and the subtraction overflows
when a track's start is negative and the next start is large:

  track.c: runtime error: signed integer overflow: 2147483647 - -1
  cannot be represented in type 'lba_t' (aka 'int')

Two back ends can supply such a pair. The FreeBSD driver takes each
start as a 32-bit value from the drive's table of contents, and in the
cdrdao image driver the sum of the track lengths of a TOC file can wrap
to a negative start.

The function has returned 0 by then unless the next start is above the
track's own, so the difference is below 2^32. Subtract as unsigned,
which is well defined and gives that difference.

test/driver/track.c gets a case with such a pair. The returned bits
are the same before and after, so the case fails only in a build
where an UBSan report is fatal, as in the clang-ubsan workflow.
---
 lib/driver/track.c  |  4 +++-
 test/driver/track.c | 37 +++++++++++++++++++++++++++++++++++++
 2 files changed, 40 insertions(+), 1 deletion(-)

diff --git a/lib/driver/track.c b/lib/driver/track.c
index df66dbdf..aa0b69fb 100644
--- a/lib/driver/track.c
+++ b/lib/driver/track.c
@@ -439,5 +439,7 @@ cdio_get_track_sec_count(const CdIo_t *p_cdio, track_t u_track)
   if (next_lba <= start_lba)
     return 0;
 
-  return (unsigned int)(next_lba - start_lba);
+  /* next_lba > start_lba here, so the difference is below 2^32; subtract
+     as unsigned so that it is well defined also when it exceeds INT_MAX. */
+  return (unsigned int) next_lba - (unsigned int) start_lba;
 }
diff --git a/test/driver/track.c b/test/driver/track.c
index cb5b60c7..18bf6d2a 100644
--- a/test/driver/track.c
+++ b/test/driver/track.c
@@ -40,6 +40,8 @@ gcc -g3 -Wall -DHAVE_CONFIG_H -I../.. -I../../include -I../../lib/driver track.c
 #include <string.h>
 #endif
 
+#include <limits.h>
+
 #include <cdio/cdio.h>
 #include <cdio/cd_types.h>
 #include <cdio/logging.h>
@@ -65,6 +67,7 @@ log_handler (cdio_log_level_t level, const char message[])
    told to, and whose tracks are 100 sectors long. Like the real drivers
    it only answers for the tracks it reports and for the lead-out. */
 static track_t fake_first, fake_num;
+static int fake_extreme;
 
 static track_t
 fake_get_first_track_num(void *p_env)
@@ -81,6 +84,12 @@ fake_get_num_tracks(void *p_env)
 static lba_t
 fake_get_track_lba(void *p_env, track_t i_track)
 {
+  if (fake_extreme) {
+    /* the first track starts at sector -1, the next one at INT_MAX */
+    if (CDIO_CDROM_LEADOUT_TRACK == i_track)
+      return INT_MAX;
+    return i_track == fake_first ? -1 : INT_MAX;
+  }
   if (CDIO_CDROM_LEADOUT_TRACK == i_track)
     return 100 * fake_num;
   if (i_track < fake_first || i_track >= fake_first + fake_num)
@@ -120,6 +129,33 @@ check_sec_count(track_t i_first, track_t i_num)
   return ret;
 }
 
+/* Sector numbers that are far apart: the length of track 1 is 2^31
+   sectors, which an int can't hold. The subtraction must not overflow
+   (a build with -fsanitize=undefined -fno-sanitize-recover=undefined
+   stops at the overflow) and gives the length as an unsigned number */
+static int
+check_extreme(void)
+{
+  CdIo_t cdio;
+  unsigned int got;
+
+  memset(&cdio, 0, sizeof(cdio));
+  cdio.op.get_first_track_num = fake_get_first_track_num;
+  cdio.op.get_num_tracks = fake_get_num_tracks;
+  cdio.op.get_track_lba = fake_get_track_lba;
+  fake_first = 1;
+  fake_num = 2;
+  fake_extreme = 1;
+  got = cdio_get_track_sec_count(&cdio, 1);
+  fake_extreme = 0;
+  if (got != 2147483648u) {
+    printf("Incorrect: track 1 from sector -1 to sector %d has %u sectors, "
+           "not 2147483648.\n", INT_MAX, got);
+    return 1;
+  }
+  return 0;
+}
+
 int
 main(int argc, const char *argv[])
 {
@@ -175,6 +211,7 @@ main(int argc, const char *argv[])
   ret |= check_sec_count(2, 99);
   ret |= check_sec_count(97, 4);
   ret |= check_sec_count(250, 5);
+  ret |= check_extreme();
   if (ret)
     return 5;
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
  | data track 1 at sector 0: `Track 1` | hangs | refused | refused |
  | data track 1 after a pregap: `Track 0` | hangs after two zero sectors | hangs the same way | refused |
  | audio track 1 whose pregap holds data-like bytes: `Track 0` | returned | returned | returned, and info answers |

  After one hang every later request in that session hung, until the daemon was restarted. Through the library
  alone (BIN/CUE image, earlier rounds) the data track's pregap came back as a WAV stream; this virtual drive
  refuses to read data sectors as audio, hence the hang. Either way commit 2 refuses it.
- **The leak fixes in the real daemon** (new; AddressSanitizer and LeakSanitizer builds of the daemon on that
  drive). Master leaks at `do_open_for_read`, at three places of `do_query_info`, at `do_unmount` (busy) and in the
  name parser; commit 2 at none of them. One leak remains on every build: 72 bytes in 3 objects per mount, from
  `fetch_metadata()` (the track structures are never freed), an older defect not touched here.

### 7.2 libcdio

- **The defect, three BIN/CUE images of 300, 150 and 450 sectors:**

  | Image | 2.2.0 | main | main + the commit |
  |---|---|---|---|
  | tracks 1 to 3 | 300, 150, 450 | 300, 150, 450 | 300, 150, 450 |
  | tracks 2 to 4 | 300, 150, **0** | 300, **600**, **0** | 300, 150, 450 |
  | tracks 5 to 7 | **0, 0, 0** | **0, 0, 0** | 300, 150, 450 |

  History, read in the repository: 2.1.1 and 2.2.0 have the simple form; commit `a790e8c2` (2025-09-04) rewrote
  the function and added the second error; 2.3.0, 2.4.0 and main are identical.

- **Each of the three commits checked out and tested exactly** (Ubuntu 26.04 container; configured as the
  project's `autogen.sh` does):

  | Commit | autotools `make check` | Meson `meson test` |
  |---|---|---|
  | 1, the fix | exit 0; driver tests 16: 9 pass, 7 skipped; `bincue` and `track` pass | 43 ok, 1 expected failure, 13 skipped |
  | 2, the test with a small driver | the same | the same |
  | 3, subtract as unsigned | the same | the same |

  With only the test part of commit 1, `bincue` fails with eight lines (track 3 of tracks 2 to 4 has 3 sectors,
  not 1; track 4 has 0, not 2; tracks 5, 6, 7 of 5 to 7 have 0; tracks 97, 98, 99 of 97 to 99 have 0).
  With commit 2 and the guard line removed, `track` fails with eight lines (section 3.4).
- **Commit 3 under the project's own UBSan job.** Built with the flags of the `clang-ubsan` workflow (clang,
  `-fsanitize=undefined -fno-sanitize-recover=undefined`, `halt_on_error=1`): with the one-line change reverted,
  `make check` exits 2 and `track` fails with the overflow report; with it, exit 0. With gcc and no sanitizer the
  test passes either way, because the returned bits are the same.
- **The sanitizer grid** (13,824 cases, driver styles careful and careless, ordinary and extreme start values;
  27 crafted images). Commit 1: no answer outside the disc's tracks, no memory report, 314 overflow reports in
  each variant with extreme values. Commit 3 before its test case was added (same library code): 0 overflow
  reports, every return value equal to commit 1's, the 27 images identical.
- **`cd-info`:** its output is the same with and without the commits (they do not touch its loops; see 8.5).

## 8. What remains untested or unchanged, with the reason

1. **No physical disc with an initial pregap, numbered above 1, or with a data first track.** None at hand. These
   layouts are tested with disc images and on the virtual drive of 7.1.
2. **An audio first track does not prove that the pregap holds audio** (the CD-i Ready format, named by three
   reviewers in round 8; we have no such disc). The last row of the table in 7.1 shows it: every build, commit 2
   included, returns such bytes as `Track 0.wav`. gvfs master does so today; the commit does not change it and
   its texts do not claim otherwise.
3. **File info and the listing still answer for an ordinary track whose sector range is broken,** where open
   refuses it (seen on simulated discs with an inconsistent table of contents). Left for a separate change,
   because refusing there changes what is listed.
4. **libcdio's Solaris, AIX, OS X and Windows drive back ends were read, not run.** The FreeBSD driver's code ran
   with supplied `ioctl()` answers, not with a drive. NetBSD was not run with Meson (it could not be installed in
   the guest); under Wine only `bincue.exe` ran.
5. **Defects found on the way and not fixed here,** each for a change of its own. gvfs: `track_free()` does not
   free the track structure (the leak of 7.1); `do_seek_on_read()` reports the requested offset instead of the new
   position. libcdio: `cddb_discid()` starts at track 1, so the CDDB disc id is wrong for a disc numbered above 1;
   `cd-info` loses its session and ISO 9660 lines on such a disc; the FreeBSD driver's table-of-contents loop runs
   the track number up to the track count, so on such a disc it loses entries (numbered 2 to 4, track 3 is
   reported with 600 sectors instead of 150 with or without our commits).
6. **Neither project's CI has run on this.** gvfs's runs after a push, libcdio's on a pull request. Of libcdio's
   jobs we reproduced the Linux gcc and clang-UBSan ones locally; the macOS, MSVC and MSYS2 jobs were not run.
7. **On the virtual drive,** the pushed commit was not run under the leak checker, and master's leaks for a track
   above the range and for a data track could not be measured, because master's daemon hangs there.
8. **The sanitizer grid was not run again on the final third commit;** it differs from the tree the grid ran on
   only in the added test case.

## 9. Texts to post

### 9.1 gvfs, replies to the maintainer's four review notes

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

### 9.2 gvfs, the comment with the push

> Sorry for the late reply; I missed the notification. Pushed two commits, rebased on master: the leak fixes, and
> the change itself with the points above. Master with them builds with its current dependencies. On my 13-track
> disc (no initial pregap), with the two commits on Ubuntu's gvfs 1.54.4, the invalid names are refused at once and
> the PCM of all 13 tracks matches direct cd-paranoia reads. Track 0 and discs numbered above 1 I can only test
> without a physical disc: with BIN/CUE images, and with gvfsd-cdda mounted on a CDemu virtual drive in a VM. There
> `gio info` then `gio cat` of `Track 0.wav` gives the pregap with a matching size, a disc numbered 5 to 7 lists
> and reads, and Track 0 is refused when the first track is data.

### 9.3 gvfs, an update appended to the merge-request description (the existing description stays)

> **Update, revision of December 2026** (after the second review)
>
> - Two commits now: the leak fixes on failure paths first, then this change.
> - `Track 0.wav` (the hidden pregap) is kept: it opens when the disc has an initial pregap before an audio first
>   track, `query_info` answers for it, and it is not listed. On a disc without such a pregap it is refused.
> - Track numbers are parsed strictly (digits only, 0 to 99), and the sector range of a track is looked up once
>   per open or query.
> - Track durations come from `cdio_get_track_sec_count()` for every track but the last; that function is wrong
>   for discs numbered above 1, which is reported to libcdio with a fix: <link>.
> - On a disc numbered above 1, master lists no tracks and refuses file information for them, though it reads one
>   opened by name. With this change such a disc lists and reads normally (tested on a virtual drive; I have no
>   such disc).
> - Tested as in the comment of the push.

For reference, the sentence that the bullet on discs numbered above 1 qualifies, as it stands in our draft of the
description (the posted text will be compared with it before anything is posted): "The bounds are the disc's
first and last track numbers rather than the track count, because a disc may number its tracks from above 1, and
master reads such tracks."

### 9.4 libcdio, the pull request (for three commits; a paragraph goes if its commit goes)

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
> The first commit compares with the disc's first and last track numbers and uses the lead-out for the actual last
> track. It preserves the rejection of track 0 and explicitly rejects track numbers above 99: several back ends
> take track numbers from the drive without validating their range. `test/driver/bincue.c` gets a check for sheets
> starting at track 1, 2, 5 and 97; it fails without the fix and passes with it. `cdio_guess_cd_type()`, the other
> caller, now recognises an ISO 9660 data track on such a disc; nothing changes for discs numbered from 1.
>
> *(second commit)* The image drivers never report a track number outside 1 to 99, so the BIN/CUE check cannot
> tell whether that rejection works. The second commit adds a small driver to `test/driver/track.c` for it. It
> includes `cdio_private.h`; if you would rather have that done differently, or not at all, the commit can be
> dropped.
>
> *(third commit)* The third commit is independent of the other two: the function's final subtraction is done on
> a signed type and overflows for a negative start with a large next start, which the FreeBSD driver (32-bit
> values from the drive) and the cdrdao image driver (a wrapping sum) can both supply. UBSan reports it; the
> returned bits do not change. It adds a case to the second commit's test, which fails without the change in
> the clang-ubsan job and passes with it.
>
> Tested with the autotools tests and `meson test` on Linux (also in ASan and UBSan builds), on FreeBSD 15.1 and
> NetBSD 11.1 in QEMU (NetBSD: autotools only), and `bincue` cross-built with MinGW under Wine. Found through
> gvfs's audio-CD backend ([GNOME/gvfs!369](https://gitlab.gnome.org/GNOME/gvfs/-/merge_requests/369)), which
> takes track durations from this function for every track but the last. I have no physical disc numbered above
> 1; this is tested with BIN/CUE images and with drivers that report chosen numbers.
>
> Not changed here, seen while testing: for the same images `cd-info` prints a different CDDB disc id for each
> numbering (`cddb_discid()` in `src/cddb.c` starts at track 1); on a disc with a data track its session and
> ISO 9660 lines are missing when the first track is above 1; and the FreeBSD driver's table-of-contents loop
> runs the track number up to the track count, so it loses entries on such a disc.

## Sources, if you check yourself

- gvfs: `gitlab.gnome.org/GNOME/gvfs` (mirrored on GitHub as `GNOME/gvfs`), our base `926dd3cd`, master `32c17da9`;
  `daemon/gvfsbackendcdda.c`, `daemon/gvfsjob.c`.
- libcdio: `github.com/libcdio/libcdio-C`, main `643d9b5b`; `lib/driver/track.c`, `lib/driver/cd_types.c`,
  `lib/driver/FreeBSD/freebsd.c`, `lib/driver/image/cdrdao.c`, `test/driver/bincue.c`, `test/driver/track.c`,
  `src/cddb.c`, `src/cd-info.c`, `.github/workflows/`.
- libcdio-paranoia: `github.com/libcdio/libcdio-paranoia`, `lib/cdda_interface/toc.c`.
- CDemu: `github.com/cdemu/cdemu`.
