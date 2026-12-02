
**Real drive, this exact commit** (2026-12-02).
- **Setup:**
  - the laptop's USB DVD drive (ASUS SDRW-08D2S-U), with a 13-track audio CD;
  - track 1 starts at sector 0, so the disc has no initial pregap: `cd-paranoia -Q` lists tracks 1–13, 300,793
    sectors;
  - the backend was built from Ubuntu's `1.54.4-0ubuntu1~24.04.5` with !368 and this commit;
  - the cases were run as the desktop user through `gio`.
- **`gio cat`, refused at once with "No such file", nothing read:** Track 0, 00, 14, 99, 100, 257, 4294967297, 1junk,
  +1 and −2.
- **`gio info`:** Track 0 and Track 14 are refused with "The file does not exist or isn’t an audio track".
- **`gio list -a 'standard::size,xattr::*'`:** Track 1 to 13, identical to the previous build's listing.
- **All 13 tracks read in full through `gio cat`.** For every track, the PCM is identical to a direct
  `cd-paranoia -w` read of the same track: 13 of 13. `Track 01.wav` returns the same PCM as `Track 1.wav`.
- **Not tested on a real drive:** a disc with a pregap (none at hand), a disc numbered above 1, a mixed-mode disc.
