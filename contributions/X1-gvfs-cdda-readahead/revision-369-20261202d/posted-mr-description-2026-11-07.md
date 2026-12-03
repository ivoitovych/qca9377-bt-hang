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
