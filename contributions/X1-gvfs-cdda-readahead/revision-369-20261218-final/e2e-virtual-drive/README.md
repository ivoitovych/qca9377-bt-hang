# !369, final revision: the real gvfs daemon against a virtual CD drive (2026-12-21)

Made to close limits of the earlier tests: so far the unusual disc layouts were tested with a harness that compiles
parts of the backend, and with images through the library. Here the real `gvfsd-cdda`, a real kernel CD device and
the real `gio` client are used, inside a QEMU guest. Nothing ran on the laptop itself.

## Set-up

- Guest: Ubuntu 24.04 (cloud image, kernel 6.8), under QEMU with KVM.
- Virtual drive: CDemu built from source in the guest (its kernel module, daemon and image library). **Two local
  changes to CDemu were needed for a first track number above 1** (`cdemu-local-patches.diff`): its CUE reader
  renumbers tracks from 1, and its daemon reports first track 1 in the table of contents whatever the image says.
  So for the "numbered 5 to 7" images, what is shown is that gvfs handles such a table of contents, not that
  CDemu produces one by itself.
- gvfs: Ubuntu's 1.54.4 source with `daemon/gvfsbackendcdda.c` replaced whole by the file of upstream master
  (`926dd3cd`), of our pushed commit (`5b722652`) and of the final revision (`c1ed15b9`); cdda backend only.
- Images: A (3 audio tracks, track 1 at sector 0), B (a 10 s pregap with known audio before track 1), C5 and C5p
  (numbered 5 to 7, without and with that pregap), D (data track 1 at sector 0, then audio), E (data track 1 after
  a 10 s pregap, then audio), F (13 audio tracks), G (an audio first track whose pregap holds data-like bytes).
  For each, the guest's kernel and libcdio see the intended table of contents, and a direct `cd-paranoia` read of
  every audio track and audio pregap matches the generator's hash.

## Results (through `gio`, every case with a time limit; "hangs" = killed at the limit)

Tracks that exist read identically on all three builds, with the expected audio. What differs:

| Case | master | pushed | final |
|---|---|---|---|
| A, F: `Track 0`, `Track 99` on a disc without a pregap | hangs | refused at once | refused at once |
| A, F: `Track 257`, `Track 1junk` | returns track 1 | refused | refused |
| A: `Track 4`; F: `Track 14` (one past the last) | an empty 114-byte file | refused | refused |
| A: `Track 14` (further past the last; leak-checker run) | hangs | not run | refused |
| B, C5p: `Track 0`, file info then read | info refused; read returns the pregap audio | the same | **info answers, size 1,764,114 = bytes read, audio = the pregap** |
| C5, C5p: the listing | **empty** | tracks 5, 6, 7 | tracks 5, 6, 7 |
| C5, C5p: tracks 5, 6, 7 | not offered | read correctly | read correctly |
| D: `Track 1` (data) | hangs | refused | refused |
| E: `Track 0` (the data track's pregap) | **hangs** after two zero sectors | **hangs** the same way | **refused** |
| G: `Track 0` (data-like bytes before an audio track) | returned | returned | returned, and info answers |

After one hang, every later request in that session hung too, until the daemon was restarted.

**Leak checker, the real daemon** (AddressSanitizer and LeakSanitizer; `leak-checker-summary.txt`): master leaks
at `do_open_for_read`, at three places of `do_query_info`, at `do_unmount` (busy) and in the name parser; the
final revision at none of them. **One leak remains on every build:** 72 bytes in 3 objects from `fetch_metadata()`
at mount, which is the defect registered as X10 (the track structures are never freed), now measured.

## What this adds, and its limits

- The Track 0 sequence a client uses (file info, then open) works on the final revision through a mounted file
  system; on the pushed commit file info fails while the read works.
- Image E behaves differently here than through the library alone (there the data pregap came back as a WAV
  stream; here the read hangs, because this virtual drive refuses to read data sectors as audio). Either way the
  final revision refuses it. What a real drive does with such a disc is not shown.
- Image G shows what the audio-first-track condition does not catch: bytes that are not music before an audio
  first track are returned by every build. No build was expected to refuse them.
- A virtual drive is not a pressed disc: it answers only the commands the kernel and the library send here; real
  drives often cannot read the pregap before track 1 at all.
- Not run: the pushed build under the leak checker; master's leak paths for a track above the range and for the
  data track, because master's daemon hung there and wrote no report.

Checked here: the Track 0 table (`track0-table.txt`) and the leak summary recomputed from the raw results with the
helper's scripts; the host's system packages unchanged. The scripts, images and raw results are on the machine
only (the work area `gvfs-e2e-20261221`).

## Added the same day: tracks of a disc numbered 5 to 7, opened by name

`open-by-name-table.txt`. Upstream master lists nothing on such a disc and refuses file info for Track 5, 6 and 7,
but `gio cat` of each returns the right audio; `Track 2.wav` and `Track 3.wav` (within the count, not tracks of
the disc) hang. The pushed commit and the final revision list the three tracks, answer file info with a size equal
to the bytes read, and return the right audio.
