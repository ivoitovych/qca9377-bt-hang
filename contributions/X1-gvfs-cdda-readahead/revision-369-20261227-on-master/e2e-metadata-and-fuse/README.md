# Both fixes together on the virtual drive: each track's own metadata, the open path, the FUSE path (2026-12-27)

Run with the real `gvfsd-cdda` on a CDemu virtual drive in a QEMU guest, after reviewers of the revision asked
whether each track gets its own title, artist and duration on a disc numbered above 1, and for `Track 0.wav`
through `gvfsd-fuse`. The account, with what is observed and what is read, is section 6.3 of
`reviews/2026-12-27T1108Z-gvfs-369-and-libcdio-answer-to-maintainer-review-revised-selfcontained.md`.

- `tables.txt`: per disc (numbered 1 to 3, 2 to 4, 5 to 7), per daemon (`r14` = the revision in
  `../../revision-369-20261227-r14-on-master/`, `final` = the revision before its last one-line change, `master`)
  and per libcdio build (A = unfixed main `de2cb63a`, B = with the three commits of X5): what is listed, the mount
  root's attributes, and each track's title, artist, duration and size against the expected values.
- `regtable.txt`: `gio info` and `gio cat` of malformed, out-of-range and valid names on the revised daemon, with
  times; disc A has no initial pregap, disc B has one before an audio first track.

The patches in this folder's parent (`0001`, `0002`) are the revision of the morning of 2026-12-27; the later ones
with the one-line change are in `../../revision-369-20261227-r14-on-master/`.

Found on the way and registered in `docs/issues.md`: X19 (the first track's artist is lost on discs numbered above
1: libcdio's CD-TEXT decoder) and X20 (`gvfsd-fuse` crashes when started before any gvfs daemon).
