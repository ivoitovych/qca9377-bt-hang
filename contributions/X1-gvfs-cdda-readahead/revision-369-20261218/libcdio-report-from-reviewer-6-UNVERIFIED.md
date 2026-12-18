# cdio_get_track_sec_count() is wrong for a disc whose first track number is above 1

`cdio_get_track_sec_count()` in `lib/driver/track.c` compares the track number with the
number of tracks instead of with the disc's track numbers. Track numbers need not start
at 1 (a disc of a multi-disc set may continue the numbering), and the CUE parser accepts
such sheets.

Current code (master `b4d38cf1`; the same in 2.3.0 and 2.4.0):

```c
  const track_t u_tracks = cdio_get_num_tracks(p_cdio);
  ...
  if (u_track < 1 || u_track > u_tracks)
    return 0;
  ...
  /* For the last track, use the leadout track to calculate sector count */
  if (u_track == u_tracks) {
    next_lba = cdio_get_track_lba(p_cdio, CDIO_CDROM_LEADOUT_TRACK);
```

Both tests take `u_tracks` for the last track number. So:

- a valid track whose number is above the track count gets 0;
- the track whose number equals the track count is taken for the last one and gets
  everything up to the lead-out. This second effect came with the last-track fix in
  `a790e8c2`; 2.2.0 and earlier only have the first.

## To reproduce

`first2.cue`, with a `first2.bin` of 900 × 2352 zero bytes (for the second case, tracks
05 to 07):

```
FILE "first2.bin" BINARY
  TRACK 02 AUDIO
    INDEX 01 00:00:00
  TRACK 03 AUDIO
    INDEX 01 00:04:00
  TRACK 04 AUDIO
    INDEX 01 00:06:00
```

```c
#include <stdio.h>
#include <cdio/cdio.h>

int main(int argc, char **argv)
{
  CdIo_t *p = cdio_open(argv[1], DRIVER_BINCUE);
  track_t t, first, last;

  if (!p) return 1;
  first = cdio_get_first_track_num(p);
  last = cdio_get_last_track_num(p);
  for (t = first; t <= last; t++)
    printf("track %d: %u sectors\n", t, cdio_get_track_sec_count(p, t));
  cdio_destroy(p);
  return 0;
}
```

| Disc | Track | Expected | 2.1.0 | master `b4d38cf1` |
|---|---|---|---|---|
| 2 to 4 | 2 | 300 | 300 | 300 |
| | 3 | 150 | 150 | **600** |
| | 4 | 450 | **0** | **0** |
| 5 to 7 | 5 | 300 | **0** | **0** |
| | 6 | 150 | **0** | **0** |
| | 7 | 450 | **0** | **0** |

A disc numbered from 1 gives the expected counts on both.

Found through gvfs's audio-CD backend, which takes the duration of every track but the
last from this function. I have no physical disc numbered above 1.

## Possible fix

```diff
--- a/lib/driver/track.c
+++ b/lib/driver/track.c
@@ -411,10 +411,12 @@ cdio_get_track_preemphasis(const CdIo *p_cdio, track_t u_track)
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
@@ -422,7 +424,7 @@ cdio_get_track_sec_count(const CdIo_t *p_cdio, track_t u_track)
     return 0;
 
   /* For the last track, use the leadout track to calculate sector count */
-  if (u_track == u_tracks) {
+  if (u_track == u_last_track) {
     next_lba = cdio_get_track_lba(p_cdio, CDIO_CDROM_LEADOUT_TRACK);
   } else {
     next_lba = cdio_get_track_lba(p_cdio, u_track + 1);
```

With it, all nine tracks of the three images above give the expected count.
