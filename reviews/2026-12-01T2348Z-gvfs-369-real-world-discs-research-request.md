# Research request: can a stricter track check in GNOME's audio-CD backend take away audio that people play today?

Self-contained. This is a request for research, not for a code review: what exists in the wild, with evidence.

## 1. Background
- **The backend:** GNOME's gvfs exposes an audio CD as files `cdda://sr0/Track N.wav`. Nautilus, Rhythmbox and
  Totem read them; `gio cat` and `gio list` do too.
- **Its libraries:** libcdio reads the TOC (track numbers, start sectors, audio or data flag), and libcdio-paranoia
  reads the audio.
- **A fix under review:** a merge request ("cdda: Refuse to open invalid and non-audio tracks") makes the backend
  check a track before opening it.
- **What triggered it:** on a normal 13-track disc, `Track 99.wav` kept the drive busy for more than five minutes,
  and `Track 257.wav` played track 1. Track numbers are 8-bit, so 257 wraps to 1.
- **What the fix does:** before reading, the backend now requires that
  - the file name is "Track N.wav" with N from 1 to 99 (leading zeros allowed);
  - libcdio reports a first and a last track number, with 1 ≤ first ≤ last ≤ 99;
  - N lies between them;
  - the track's TOC entry is flagged audio, not data;
  - libcdio-paranoia gives a sector range whose start is ≥ 0 and whose end is ≥ its start.
- **On a disc numbered from N above 1:** the listing shows Track N to the last track, instead of 1 to the count.
- **The worry:** a person who today plays a disc that breaks one of these rules, perhaps without knowing it, would
  find it refused after the update. Factory discs, carelessly mastered discs, copy-protected discs and home-burned
  discs may all break rules.

## 2. What the fix refuses that the current code opened
| Case | Before | After |
|---|---|---|
| Track number not on the disc (e.g. Track 14 of 13) | opened at a wrong sector: hang, error or wrong audio | refused |
| Track 0 | opened (see §3) | **refused** |
| Data track of a mixed-mode or CD-Extra disc | opened; data played as noise | refused |
| Disc for which libcdio reports no usable first/last number, first 0, last above 99, or first > last | opened with whatever numbers resulted | whole disc refused, empty listing |
| A track whose TOC flag says data but which holds audio (if such discs exist) | played | **refused** |
| Negative or inverted sector range from the library | read from a wrong place | refused with an error |

## 3. A case found while preparing this request: Track 0 and the hidden track before track 1
- **In libcdio-paranoia** (`lib/cdda_interface/toc.c`, `cdda_track_firstsector()` and `cdda_track_lastsector()`),
  track number 0 means the pregap of the first track: from sector 0 to the sector before track 1 starts. It returns
  an error when there is no such pregap.
- **This is how cdparanoia reaches a "hidden track one audio" (HTOA):** audio placed in the pregap before track 1,
  which a CD player reaches only by rewinding from the start of track 1.
- **Today:** gvfs never lists Track 0. But a user who typed `Track 0.wav` on an HTOA disc probably got the hidden
  audio, because the current code does not check the number. [inferred from the source; not tried on such a disc]
- **After the fix:** Track 0 is refused.

## 4. Questions
For each, cite evidence (standards, documentation, source code, forum or bug reports, disc databases such as
MusicBrainz or discogs). Distinguish what is documented from what is believed.

1. **Hidden track one audio.**
   - How common is it on pressed CDs?
   - Is there a list or a database tag of such releases?
   - How do players and rippers expose it: cdparanoia's track 0, EAC, dBpoweramp, foobar2000, VLC, GStreamer's
     cdda source, KDE's audiocd:/ worker, Windows, macOS?
   - Does any Linux desktop expose it?
   - Can common drives read sectors before track 1 at all?
2. **First track number above 1 on pressed discs.** IEC 60908:1999, clause 17.5.1, allows numbering to continue
   across a multi-disc program. Are there real releases (box sets, multi-disc albums) whose second disc starts at a
   number above 1? Give examples, if any can be verified.
3. **Audio tracks flagged as data, or data flagged as audio.** Does either occur on real discs, through mastering
   errors or copy protection? Which drives or libraries then play the audio anyway?
4. **Copy-protected audio CDs** (for example Cactus Data Shield, Key2Audio, XCP, MediaMax).
   - What do their TOCs look like to a Linux drive and to libcdio: the first and last track numbers, extra sessions,
     data tracks, lead-out errors?
   - Would any of them fail the rules in §1 for audio tracks a person can play today in Linux?
5. **TOC values outside the rules.**
   - Does any real disc, or any drive's TOC report, give a first track 0, a number above 99, first > last, or a
     negative or inverted sector range for a playable track?
   - Can multisession or CD-Extra discs report numbers that look like this through libcdio?
6. **Home-burned discs.**
   - Do common burners (Brasero, K3b, cdrdao, Nero, ImgBurn, Windows Media Player, iTunes) produce audio discs that
     break these rules?
   - Specifically: a first track above 1, audio flagged as data, odd pregaps, or an audio session after a data
     session.
7. **Other software's choices.** For the same cases, what do cdparanoia, libcdio's `cd-paranoia`, VLC, GStreamer and
   KDE's audiocd:/ do? Refuse, play, or something else? This shows the de facto expectation.
8. **Your verdict.** Which real discs, if any, would a user play today in GNOME and lose after this fix? How likely
   is each? What should the backend do about Track 0 / HTOA?
   - keep refusing it (it was never listed);
   - offer it only when the pregap exists and is audio;
   - leave it for a separate change.

## 5. Not needed
No review of the code style. No guesses presented as facts. An honest "not found" is useful.
