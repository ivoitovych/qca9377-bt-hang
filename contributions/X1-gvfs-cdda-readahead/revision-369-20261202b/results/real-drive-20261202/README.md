
**Real drive (2026-12-02).**
- **Setup:**
  - the laptop's USB DVD drive (ASUS SDRW-08D2S-U), with the same 13-track audio CD;
  - track 1 starts at sector 0, so the disc has no pregap: `cd-paranoia -Q` lists tracks 1–13, 300,793 sectors;
  - the backend was built from Ubuntu's `1.54.4-0ubuntu1~24.04.5` with !368 and this commit, and compared with the
    previous build, which carries !368 and !369 as posted;
  - the cases were run as the desktop user through `gio`.
- **Listing (`gio list -a 'standard::size,xattr::*'`):** identical on both builds; Track 1 to 13.
- **`gio info`:**
  - Track 1 and 13: the same sizes on both builds (54,503,010 and 58,529,634 bytes).
  - Track 14, 0 and 00: refused on both builds.
    - **This build:** every one gets "The file does not exist or isn’t an audio track". The parser now accepts 0, so
      Track 0 reaches the shared check.
    - **The posted build:** "File doesn’t exist" for 14, and "No such file" for 0 and 00.
- **`gio cat`, refused at once** (0.02 s, nothing read) on both builds, with "No such file": Track 0, 00, 14, 99, 100,
  257, 4294967297, 1junk, +1 and −2. Track 0 is refused because this disc has no pregap.
- **`gio cat`, read in full:**
  - Track 1, Track 01 and Track 13 read completely;
  - the audio data is identical on both builds and identical to a direct `cd-paranoia -w` read of the same tracks
    (SHA-256 of the PCM: track 1 `dda8bb98…`, track 13 `a899d4ae…`).
- **Not tested on a real drive:** a disc with a pregap (none at hand), a disc numbered above 1, a mixed-mode disc.
