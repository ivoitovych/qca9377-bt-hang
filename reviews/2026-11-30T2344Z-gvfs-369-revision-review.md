# GNOME gvfs merge request !369, "cdda: Refuse to open invalid and non-audio tracks": the revision after the maintainer's review, for an outside review (2026-11-30)

**What this is.** A self-contained review request. It covers:
- the bug, how it was found and how it was tested;
- the merge request as posted and the maintainer's review;
- the facts gathered for one of its questions;
- the revised patch and how it was tested;
- the replies proposed, and the questions still open.

Everything a reviewer needs is in this page. Nothing has been pushed or posted yet. The author pushes the revision to
the merge request and posts the replies himself, after this review.

**What we ask of you:** read the revised patch (§6) against the maintainer's notes (§4), and the proposed replies
(§8), then answer the questions in §10. Please answer "push", or give each change and its reason.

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

The motivation is plain: a desktop that a family uses every day, and a habit of fixing what is found, upstream,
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

## 5. Facts for note 4: can an audio CD's first track number be other than 1?

Marked **[quoted]** from the primary source, **[inferred]**, or **[not found]**.

1. **ECMA-130** (the CD format, 2nd ed. 1996), clause 22.3.3, item 1, track number: "The first Information Track of
   the user Data area of a disk shall have Track Number 01." A plain Red Book disc starts at 1. **[quoted]**
2. **MMC** (the drive command set, X3T10/1048D rev 11, 1997), READ DISC INFORMATION: "The first track number is not
   required to be one. A disc may start with any valid track number." Valid numbers are 01h to 63h. The SCSI-2 CD-ROM
   command set says the same for READ TOC. **[quoted]**
3. **libcdio:**
   - `cdio_get_first_track_num()` returns the driver's first track number, or `CDIO_INVALID_TRACK` (0xFF);
   - `cdio_get_last_track_num()` is first + count - 1;
   - the Linux driver reads the first track from the kernel's TOC header, and does not assume 1. **[quoted, libcdio
     master `lib/driver/track.c`, `lib/driver/gnu_linux.c`]**
4. **libcdio-paranoia**, the interface gvfs uses, indexes its table by track number minus the first track. It returns
   -401 outside first..last. Its `tracks` field is a count, not the last number. **[quoted, `toc.c`,
   `cddap_interface.c`]**
5. **A real disc:** an audio CD with tracks 4 to 6 ("first: 4 last 6") was reported on the libcdio-devel list
   (Thomas Schmitt, 2018-12-09). cd-paranoia's own TOC display looped from 1 to the count and printed wrong starts:
   the same class of bug as gvfs's. Whether that disc was made on purpose is not stated. **[quoted]**
6. **Mixed-mode discs** (data track first) start at 1, with audio from 2. That is not a first track above 1, and gvfs
   already skips non-audio tracks. **[quoted, GNOME bug 768596]**
7. **A shipped single-session audio CD whose first track is above 1:** none found. **[not found]**

**In gvfs master, the places that assume tracks start at 1:**
- `do_enumerate()` lists 1..count.
- `set_info_for_track()` takes metadata at `track_num - 1`. `fetch_metadata()` already builds that list from the first
  track, so on a disc numbered 2 to 4, Track 2 gets track 3's title.
- `do_query_info()` compares the number with the count.

**Conclusion:** rare, not impossible; allowed by the drive standard; and libcdio and libcdio-paranoia already use the
real numbers. Dropping `first_track` from the check instead would refuse Track 4 on a disc numbered 2 to 4, which
master opens and reads. **The revision supports a first track above 1 everywhere.**

## 6. The revised patch

**What changed, note by note:**
- **Note 1:** `get_track_range()` returns FALSE if either the first or the last track number is
  `CDIO_INVALID_TRACK`. Before, an invalid first track was refused only indirectly, because 0xFF is above every valid
  number.
- **Note 2:** one helper, `is_audio_track()` (range plus audio check), used by both `do_open_for_read()` and
  `do_query_info()`. `do_query_info()`'s separate "File doesn’t exist" branch is merged into its existing "The file
  does not exist or isn’t an audio track". The old string is still used by other backends.
- **Note 3:** a new translatable string, `Error from “libcdio” on drive %s`, with a translator comment. The
  "paranoia" string stays on the failed paranoia read in `do_read()`.
- **Note 4:** `do_enumerate()` lists from the first to the last track number; `set_info_for_track()` takes a track's
  metadata by its offset from the first track.
- **Unchanged from the posted version:** the parser, the leak fixes, the bad-sector-range error.

**The single commit for the force-push**, on gvfs master `cb179822` (which includes !368); +61 −21 in one file:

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
Track 4294967297.wav, which sscanf("%d") cannot represent, also opened
track 1 on the tested build. Track 0 opens too, and so would the data
tracks of a mixed-mode disc.

Parse the number with g_ascii_string_to_unsigned(), which rejects
signs, trailing characters and numbers above 99. Leading zeros still
work: Track 01.wav is track 1. query_info uses the same parser, so a
name such as Track 1junk.wav, which it treated as track 1, is now
refused there too.

Open only audio tracks between the disc's first and last track
numbers; the first need not be 1. Check this in one helper shared
with do_query_info(), which compared the number only with the track
count. Refuse a disc whose first or last track number libcdio cannot
report. If libcdio still reports a bad sector range, fail with an
error naming libcdio instead of reading.

As the first track need not be 1, list the tracks from the first to
the last track number in do_enumerate(), and look up the metadata of a
track by its offset from the first track in set_info_for_track().

This also fixes two leaks: the failure path allocated a GError it
never freed, and the parser did not free its copy of the name when the
name did not match.

With this change, Track 0, 14, 99, 257 and 1junk fail at once with
"No such file", and Track 1 to 13 still read.

Fixes: https://gitlab.gnome.org/GNOME/gvfs/-/work_items/894
```

```diff
diff --git a/daemon/gvfsbackendcdda.c b/daemon/gvfsbackendcdda.c
index cb5f648e..74a75467 100644
--- a/daemon/gvfsbackendcdda.c
+++ b/daemon/gvfsbackendcdda.c
@@ -446,18 +446,49 @@ do_unmount (GVfsBackend *backend,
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
+                                      1, CDIO_CD_MAX_TRACKS, &n, NULL))
+        track_num = n;
     }
 
-  return -1;
+  g_free (basename);
+  return track_num;
+}
+
+/* Returns FALSE if libcdio can't tell the track numbers of the disc */
+static gboolean
+get_track_range (GVfsBackendCdda *cdda_backend,
+                 track_t *first_track,
+                 track_t *last_track)
+{
+  *first_track = cdio_get_first_track_num (cdda_backend->drive->p_cdio);
+  *last_track = cdio_get_last_track_num (cdda_backend->drive->p_cdio);
+
+  return *first_track != CDIO_INVALID_TRACK &&
+         *last_track != CDIO_INVALID_TRACK;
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
 }
 
 typedef struct {
@@ -608,7 +639,6 @@ do_open_for_read (GVfsBackend *backend,
                   const char *filename)
 {
   int track_num;
-  GError *error;
   ReadHandle *read_handle;
   GVfsBackendCdda *cdda_backend = G_VFS_BACKEND_CDDA (backend);
 
@@ -617,18 +647,29 @@ do_open_for_read (GVfsBackend *backend,
   read_handle = g_new0 (ReadHandle, 1);
 
   track_num = get_track_num_from_name (job->filename);
-  if (track_num == -1)
+
+  if (!is_audio_track (cdda_backend, track_num))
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
@@ -856,7 +897,9 @@ set_info_for_track (GVfsBackendCdda *cdda_backend, GFileInfo *info, int track_nu
   g_file_info_set_attribute_boolean (info, G_FILE_ATTRIBUTE_ACCESS_CAN_TRASH, FALSE);
   g_file_info_set_attribute_boolean (info, G_FILE_ATTRIBUTE_ACCESS_CAN_RENAME, FALSE); 
 
-  track = g_list_nth_data (cdda_backend->tracks, track_num - 1);
+  /* The list starts with the first track of the disc, which need not be 1 */
+  track = g_list_nth_data (cdda_backend->tracks,
+                           track_num - cdio_get_first_track_num (cdda_backend->drive->p_cdio));
   if (track) {
     if (track->title)
       g_file_info_set_attribute_string (info, "xattr::org.gnome.audio.title", track->title);
@@ -924,14 +967,7 @@ do_query_info (GVfsBackend *backend,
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
@@ -955,12 +991,16 @@ do_enumerate (GVfsBackend *backend,
   GVfsBackendCdda *cdda_backend = G_VFS_BACKEND_CDDA (backend);
   GFileInfo *info;
   GList *l;
+  track_t first_track, last_track;
   int n;
 
   //g_warning ("enumerate (%s)", filename);
 
   l = NULL;
-  for (n = 1; n <= cdda_backend->drive->tracks; n++)
+  if (!get_track_range (cdda_backend, &first_track, &last_track))
+    last_track = 0;
+
+  for (n = first_track; n <= last_track; n++)
     {
       char *name;
 
```

**Points a reader may want to check:**
- **When libcdio can't report the range,** `do_enumerate()` sets `last_track = 0`, so with `first_track` 0xFF the
  loop lists nothing.
- **`set_info_for_track()` with an invalid first track:** it calls `cdio_get_first_track_num()` directly. If that
  were 0xFF, the index would be negative and `g_list_nth_data()` would return NULL, so no metadata is set. It is only
  reached for tracks that passed `is_audio_track()`, whose range check already refuses that case.
- **`do_query_info()`'s two failure messages** are now one.

## 7. How the revision was tested

- **Build:** in an `ubuntu:26.04` container (gcc 15.2.0, glib 2.88.0, libcdio 2.2.0, libcdio-paranoia 10.2+2.0.2),
  meson with `--werror` and only the cdda backend enabled. `gvfsd-cdda` builds with **0 warnings**.
- **Track opening:** the posted patch's test program, unchanged, on 18 cases, against master, the posted patch and the
  revision.
  - The revision gives the same result as the posted patch in every case.
  - Refused: Track 0, 4, 99 and 257; a data track; and Track 1 or 5 on a disc numbered 2 to 4. Master opens those at
    wrong sectors.
  - Read in full (3,528,000 bytes, then end of file): Track 4 on a 2–4 disc, tracks 5 and 7 on a 5–7 disc, and
    track 99 on a 97–99 disc.
- **Listing and file info:** a new test. It runs the backend's `do_enumerate()` and `do_query_info()` on a simulated
  disc and checks that the two agree and that each track gets its own title:

| Disc | master | as posted | revision |
|---|---|---|---|
| tracks 1–3 | pass | pass | pass |
| tracks 2–4 | fail: lists Track 2 and 3, refuses Track 4, Track 2 has track 3's title | same as master | pass |
| tracks 5–7 | fail | fail | pass |
| tracks 1–3, track 3 data | pass | pass | pass |
| tracks 2–4, track 2 data | fail | fail | pass |

- **Ubuntu 24.04** (`ubuntu:24.04`, gcc 13.3.0, libcdio 2.1.0, libcdio-paranoia 10.2+2.0.0):
  - the commit applies without fuzz, only line offsets, to upstream tag 1.54.4 and to Ubuntu's source
    `1.54.4-0ubuntu1~24.04.5`, without !368 first;
  - it builds with `--werror` and 0 warnings on both;
  - both tests give results identical, line for line, to the master run.
- **Not tested:**
  - a real disc numbered above 1 (none at hand), and the revision on the laptop's real drive;
  - `meson test`, which has no cdda coverage;
  - gvfs's own CI job (`fedora-test` in `.gitlab-ci.yml`): its image is on GNOME's container registry, which refuses
    the machine used here;
  - the gnome-46 to gnome-50 branches;
  - CD-Text titles: the simulated drive does not parse them.

## 8. The replies proposed, one per note (the author edits and posts them)

> **Note 1.** Done. The first track number is now checked against CDIO_INVALID_TRACK together with the last one.
> Before, an invalid first track was only refused indirectly (0xFF is above every valid track number), which was not
> obvious from the code.

> **Note 2.** Done. The check is now one helper, is_audio_track(), used by do_open_for_read() and do_query_info().
> do_query_info() now refuses a track below the first or above the last track number, and a data track, with the
> existing "The file does not exist or isn’t an audio track" message. Its separate "File doesn’t exist" branch is
> gone; that string is still used by other backends.

> **Note 3.** You are right. The failure comes from libcdio's sector lookup. It now has its own string, "Error from
> “libcdio” on drive %s", with a translator comment. The "paranoia" string stays where it is, on the failed paranoia
> read in do_read().

> **Note 4.** I went with supporting a first track other than 1, everywhere. MMC says "The first track number is not
> required to be one. A disc may start with any valid track number" (valid numbers 01h to 63h), libcdio takes the
> number from the TOC, and libcdio-paranoia indexes its tables by track number minus the first track.
> fetch_metadata() already starts the metadata list at the first track. A normal Red Book disc starts at 1 (ECMA-130
> says so), so this is rare, and I have no such disc; I only found one report of an audio CD with tracks 4 to 6
> (libcdio-devel, December 2018).
>
> do_enumerate() now lists the tracks from the first to the last track number, and set_info_for_track() looks the
> metadata up by the offset from the first track; before, it used track_num - 1. I could not test with a real disc.
> With a simulated drive on a disc numbered 2 to 4, master listed Track 2 and 3, refused Track 4 and gave Track 2 the
> title of track 3; now the listing is Track 2 to 4 and each track has its own title. A disc numbered 1 to 3 behaves
> as before.

> **Note 5.** Thank you for the review.

**With the force-push:**

> Force-pushed: the branch is rebased on current master (the cdio_paranoia_cachemodel_size() change is in) and the
> commit now also covers the four review notes.
> New: one is_audio_track() helper shared by open and query_info, an explicit check of the first track number, and a
> first track other than 1 supported in do_enumerate() and set_info_for_track().
> New string: "Error from “libcdio” on drive %s"; the commit message is updated to match.

## 9. The way forward

1. This outside review of the revision and the replies, rounds until no reviewer finds anything.
2. **The author's decisions** (§10, questions 1 and 2).
3. **Optionally,** the revised build on the laptop's real drive, with the same 13-track disc and the same `gio cat`
   cases as before, before the push.
4. **The author** force-pushes the single commit to the merge request's branch and posts the replies.
5. Then the maintainer's next review. Later, as separate merge requests:
   - two more defects found in the same file, each with its own issue: GErrors leaked on four other failure paths,
     and a failed seek that is ignored and returns another sector's audio;
   - this patch's own one-based numbering assumption, if anything of it remains.

## 10. Questions for you

1. **Note 4:** is supporting a first track above 1 the right call, given that such discs are rare? Or would you drop
   `first_track` from the check and keep the 1-based assumption, which the maintainer offered as the other option?
2. **Merging `do_query_info()`'s two failure messages** into "The file does not exist or isn’t an audio track": right,
   or should "File doesn’t exist" stay for numbers outside the range?
3. **The `do_enumerate()` fallback** (`last_track = 0` when the range is unknown): acceptable, or should it keep the
   old 1..count loop in that case?
4. **`set_info_for_track()`** calls `cdio_get_first_track_num()` directly, not through `get_track_range()`: worth
   changing for symmetry?
5. **The commit message:** accurate and short enough for a force-push of a reviewed merge request?
6. **The replies:** right in tone and length for a GNOME maintainer? Anything to cut?
7. **Anything a maintainer would not need,** or anything missing?
