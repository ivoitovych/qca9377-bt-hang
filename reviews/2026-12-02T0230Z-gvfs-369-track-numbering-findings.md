# gvfs !369: follow-up research on out-of-sequence track numbers — findings (2026-12-02)

The request is `reviews/2026-12-02T0029Z-gvfs-369-track-numbering-followup-research-request.md`.
- **Answers:** four, from reviewers 1, 2, 3 and 6. Reviewer 7 was unavailable.
- **Storage:** the full answers are kept privately; this page keeps findings only.
- **Status of the claims:** they are opinions with sources. What we checked ourselves is marked **checked**.

## Agreed by all four
- **No real disc found with any of the odd forms:** gaps (1, 2, 5, 7), two tracks with one number, descending
  numbers, non-BCD numbers, or a later session that does not continue the numbering. None was found pressed, burned,
  or as a TOC dump of a disc anyone plays. A MetaBrainz thread of February 2026 asked collectors for exactly such
  discs, and none was named.
- **The standards forbid them:**
  - IEC 60908: start at 01 (or continue across discs) and increment by one;
  - MMC and SCSI-2 READ TOC: the numbers from first to last are contiguous and ascending, though the first may be
    above 1;
  - ECMA-168: a session's first track is the previous session's last + 1;
  - ECMA-394: CD-R PMA track numbers are contiguous.
- **Authoring tools write consecutive numbers:**
  - **cdrdao:** each `TRACK` adds one; `cue2toc` ignores cue numbers; raw mode refuses "Wrong track number
    sequence".
  - **cdrecord's cue support:** the first may be above 1, then the numbers must be sequential.
  - **libburn and the libcdio cue reader:** they reject numbers out of sequence.
  - **Roland's CD recorders:** they cannot skip numbers.
  - **Mastering suites (SADiE, Pyramix; Sonoma not found):** no control for arbitrary numbers.
- **Linux cannot present a sparse table anyway.**
  - **libcdio's `read_toc_linux()`** reads first and last, sets count = last − first + 1, and asks the kernel for
    every number in between. One failure fails the whole TOC.
  - **The kernel's `sr_read_tocentry()`** sends READ TOC for the requested number and does not compare the returned
    descriptor's number with it.
  - **Not checked by us:** no kernel source of `drivers/scsi` is cached here.
  - **libcdio-paranoia indexes `disc_toc[n − first]` and refuses numbers outside first..last.** Checked:
    `lib/cdda_interface/toc.c:40-60`.
- **The verdict:** `1 ≤ first ≤ N ≤ last ≤ 99` is the model libcdio already uses, so the check takes away no track
  that libcdio can present. A gapped disc would either fail to mount (before and after the fix), or show a
  zero-length phantom track, which plays nothing today and is refused by the sector-range check (reviewer 6's
  derivation).

## Near misses, recorded
- **Copy protection across sessions:** a Midbar/Macrovision patent (US20030099354) designs a data session whose TOC
  claims the audio session's track numbers again, with other addresses and types. The patent exists; no shipped
  retail disc with that exact layout is documented (reviewers 2 and 3). Halderman's measured discs keep their
  numbers consecutive.
- **Hand-edited lead-ins:** Kaspersky, *CD Cracking Uncovered*, describes edited images with track 1 followed by 9,
  or two track 1s, as copy-protection experiments. Most drives refused them, and copies came back renumbered
  (reviewer 1).
- **Drives that report the TOC in BCD:** an old Plextor, and quirks in old Linux ide-cd and cdu31a. This is a drive
  fault that breaks every reader. The current `sr_ioctl.c` has no such quirk (reviewer 6).
- **"0A" in a TOC listing:** binary 10, i.e. track 10 after the MMC conversion. It is not an invalid BCD value.
- **POINT values A0–A2, AA, B0–B4, C0, C1:** pointers, not tracks.
- **Raw Q repeats each TOC item three times:** normal redundancy, not duplicate tracks.

## For !369
Nothing changes. The research supports the range check as written. The two-step reasoning ("no such disc found;
and if one existed, libcdio could not present it") can go into a reply if the maintainer asks.
