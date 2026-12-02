# Follow-up research request: do audio CDs in the wild number their tracks out of sequence?

Self-contained. It follows an earlier question on stricter track checks in GNOME's audio-CD backend.

## Background
- **The backend:** GNOME's gvfs exposes an audio CD as `cdda://sr0/Track N.wav`, reading the table of contents (TOC)
  with libcdio and the audio with libcdio-paranoia.
- **A fix under review** lists and opens the tracks from the disc's first to its last track number, as libcdio
  reports them. It refuses numbers outside that range, tracks the TOC flags as data, and bad sector ranges.
- **Known so far, with evidence:** discs whose first track is above 1 exist. Disc 2 of a 1991 two-CD set reports
  tracks 11–20; Lunar, *There Is No 1*, starts at 2. IEC 60908:1999, clause 17.5.1, allows numbering to continue
  across the discs of one program.
- **Also known:** discs with phantom or repeated entries and out-of-order start sectors (copy protection, faulty
  reads), and discs with many very short or silent tracks (Nine Inch Nails, *Broken*; Korn, *Follow the Leader*).
  All of those stay within 1..99 and in order.
- **The rule:** IEC 60908 says track numbering "shall start with the value 01 and shall increment by one".
- **libcdio:** it reports a first and a last track number. It appears to assume that the numbers in between are
  consecutive (track count = last − first + 1), and it reads one TOC entry per number.

## Questions
For each, cite evidence (TOC dumps such as `cd-info`, `cdrecord -toc`, `cd-paranoia -Q` or EAC logs; bug reports;
disc databases; source code). Say plainly what was not found.

1. **Gaps.** Does any real disc, pressed or burned, have a TOC whose track numbers skip, for example 1, 2, 5, 7? What
   do drives report for it, and what do libcdio (`cd-info`), cdparanoia and other readers do with it?
2. **Duplicates or descending numbers.** Does any real disc have the same track number twice, or numbers going down,
   in its TOC? This is about the numbers (the TOC's POINT field), not the start sectors.
3. **Numbers that are not BCD 01–99** in a TOC entry of a real disc, other than the lead-in (00), the lead-out (AA)
   and the A0/A1/A2 pointers. For example hexadecimal values such as 0A, or values above 99.
4. **Within a session:** a first track number in a later session that does not continue from the previous session's
   last one.
5. **Authoring tools:** can cdrdao, cdrecord, a cue sheet or professional mastering software (for example Sonoma,
   SADiE, Pyramix) write any of 1–4 on purpose? Has anyone done it, for art or for copy protection?
6. **libcdio on Linux:** what does it do with such a TOC? Does reading the TOC fail, are the numbers renumbered, or do
   they come through as they are? A pointer to the relevant code (`lib/driver/gnu_linux.c`, `lib/driver/track.c`)
   with a short explanation is enough.
7. **Your verdict:** can any of 1–4 reach the backend as something a person could play today, so that a check of
   first ≤ N ≤ last with 1 ≤ first ≤ last ≤ 99 would take it away?
