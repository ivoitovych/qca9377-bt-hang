# !369, the final revision of 2026-12-18 (after review round 7 and the owner's "do the homework")

**Nothing is pushed or posted.** Two commits on gvfs master `926dd3cd` (the patch files here); they rebase onto
master `32c17da9` without conflict, the file byte-identical.

1. `cdda: Fix leaks on failure paths` (`1dc3993b`): six sites.
2. `cdda: Refuse to open invalid and non-audio tracks` (`41e3904f`): the pushed commit plus the maintainer's requests
   of 12-10, and two points raised in round 7 that were investigated and then folded in:
   - Track 0 only when the first track is audio. On a disc image with a data track after a pregap, master, the
     pushed commit and the reviewed revision all returned the data track's pregap as audio; with this, refused.
   - File info looks a track's sectors up once.

## Tests

- **Simulated drives and images, in containers:** against the reviewed revision, 70 of 70 matrix blocks identical;
  12 Track 0 cases identical in output (file-info lookups 2 instead of 4); six images identical except the
  data-first image with a pregap, where Track 0 is now refused. Builds with `--werror`, no warning.
- **A real disc, on the laptop, this exact code** (`real-drive-summary.txt`; Ubuntu's `1.54.4-0ubuntu1~24.04.5` source
  with the merged read-ahead change and these two commits; backend SHA-256 `4e2e33c7…0aa630`; the 13-track disc of
  2026-12-02, no initial pregap): Track 0, 00, 14, 99, 100, 257, 4294967297, 1junk, +1 and −2 refused at once; file
  info refused for Track 0 and Track 14; the listing identical to that of 12-02; **13 of 13 tracks identical to a
  direct `cd-paranoia` read**; `Track 01.wav` the same as `Track 1.wav`.

## Limits

- No disc with an initial pregap, none numbered above 1, no mixed-mode disc: Track 0 and those layouts are tested on
  simulated drives and images only.
- The leak fixes are checked by reading; no leak checker was run, and `do_unmount()` is in no test.
- The rebased tree was built with upstream's new GLib requirement lowered to what the container has.
- Not fixed, on purpose: file info and listing for an ordinary track with a bad sector range answer where open
  refuses; changing that changes what is listed.

The libcdio report the maintainer asked for is a pull-request-ready commit:
`../../X5-libcdio-track-sec-count-first-track/`. The laptop now runs this backend; the previous one is kept beside
it (`gvfsd-cdda.before-20261218`).
