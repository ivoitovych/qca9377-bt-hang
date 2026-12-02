# gvfs !369: research on real-world discs — findings, our checks and the decision it supports (2026-12-02)

The request is `reviews/2026-12-01T2348Z-gvfs-369-real-world-discs-research-request.md`.
- **Answers:** six. Reviewers 1, 2, 3, 6 and 7 answered, plus one extra answer, marked "3′" here. 3′ was first
  relayed as reviewer 3 by mistake.
- **Storage:** the full answers are kept privately; this page keeps findings only.
- **Status of the claims:** they are opinions with sources. What we checked ourselves is marked **checked**.

**Update after reviewers 3 and 7 (same day):**
- **Reviewer 7 tested the read path on a disc image.** It ran libcdio-paranoia 10.2+2.0.2 on a BIN/CUE image with
  10 s of known samples before track 1. Track 0 gave sectors 0–749. Through gvfs's own paranoia mode, seek and read
  calls, all 1,764,000 pregap bytes came back identical.
  - **What it establishes:** below gvfs, on an image, the hidden audio comes back. Not checked by us; there was no
    `gio cat` and no physical drive.
  - **The same reviewer's data-only image:** `cdio_cddap_open()` returned −403, so a disc whose only track is
    flagged data does not mount.
- **Peter Gabriel, *OVO*, disc 2** (reviewer 7, from a MetaBrainz thread): audio track 1 in session 1, then data
  track 2 and audio track 3 in session 2. The fix's per-track rule keeps track 3. A "stop at the first data track"
  rule would lose it.
- **Reviewer 3** adds a python-discid test fixture for Korn, *See You on the Other Side*, with pre-gap audio (track 1
  at sector 5475). It also points to the Lunar fixture (first 2, last 11).
- **Track 0:** all five reviewers, and 3′ unless a disc test says otherwise, keep refusing it in !369.
  - **Reviewers 2, 3 and 7** ask that the cost be stated to the maintainer, not hidden. Reviewer 7: "I would not tell
    the maintainer that nobody loses access."
  - **The proposed sentence in §4 is reworded to say so.**

## 1. Where all four agree
- **Nothing the GNOME listing shows today is lost.** No reviewer found a disc whose listed tracks the fix takes away
  (reviewers 1 and 6 say so outright; 2 and 3′ find no demonstrated gvfs regression).
- **Every loss is on the direct-open path, for a typed name.** Today `do_enumerate()` lists only audio tracks, and
  `do_query_info()` refuses a number above the count and a track not flagged audio (**checked**: gvfs master
  `daemon/gvfsbackendcdda.c:922`, `:929`, `:963`). Only `do_open_for_read()` skips the checks.
- **FUSE stats before it opens** (reviewer 6; **checked**: `client/gvfsfusedaemon.c` `vfs_open()` calls
  `g_file_query_info()` at `:1120` before `open_common()`). Programs that go through `/run/user/…/gvfs`, so most
  players, could never open the cases below. Only GIO clients that open without a stat could, such as `gio cat`.
- **A first track above 1 is a gain, not a loss.** Real discs exist:
  - the reviewers cite a MusicBrainz community thread of August 2026 with `cd-paranoia` and `cdrecord` output for a
    disc numbered 11 to 20;
  - reviewer 1 cites Lunar, *There Is No 1* (2000), which starts at track 2.

  The titles and catalogue numbers are not checked by us. On master such a disc lists wrongly or not at all: on an
  11–20 disc every number 1..10 is outside the TOC, so the listing is empty (reviewer 6). The fix lists the real
  numbers.
- **Bad ranges, first 0, last above 99, first > last:** no reviewer found any of these on a playable disc.
  - **Negative starts:** libcdio-paranoia's `FixupTOC()` sets a negative TOC start to 0, and an out-of-order one to 0
    (**checked**: `lib/cdda_interface/common_interface.c:199-216`). So a valid track does not come back with a
    negative start.
  - **Other values:** negative values from `cdda_track_firstsector()` are error codes (−401, −402), not addresses
    (**checked**, `toc.c`).
  - **libcdio master (reviewer 6):** it now refuses a first track outside 1..99 or last < first when it reads the
    TOC (`59bfac5`, 2026-11-25). Not checked by us.

## 2. Hidden track one audio (HTOA): real, and the one credible loss
- **The audio is real.** Commercial discs carry it: Blur, *Think Tank*; Queens of the Stone Age, *Songs for the
  Deaf*; Bloc Party, *Silent Alarm*, and others from Wikipedia's pregap list. Home burners can make it too: K3b's
  "hide first track", cdrdao `INDEX 00`.
- **How common:** uncommon. There is no census.
  - Short pregaps of 32 to 37 frames are common, and they are silence.
  - CD-i Ready discs put data in the first pregap.

  So "a pregap exists" does not mean "a hidden song exists" (reviewers 1, 2 and 6).
- **Who exposes it:**
  - **rippers do:** cd-paranoia track 0, dBpoweramp, whipper, XLD, CUERipper, EAC by range;
  - **no desktop file layer does:** KDE `audiocd:/` refuses numbers below 1, GStreamer numbers from 1, VLC's 0
    means the whole disc.
- **Drive support varies.** Some drives return the audio, some silence, some errors or a hang.
- **Today in gvfs:** a typed `gio cat 'cdda://sr0/Track 0.wav'` probably returns it. Our §3 inference is confirmed
  by all four reviewers from the same source, and is not tested on a disc.
  - It is never listed.
  - Reviewer 6 says query_info refuses it too: libcdio gives no audio format for a number below the first track.
    Not checked by us.
- **The verdict on the loss:** it is credible, with negligible reach. It is a real hidden recording, available only
  through a typed GIO open on a drive that reads the pregap.

## 3. Audio flagged as data: real on copy-protected discs, already invisible in GNOME
- **The discs:** Halderman (2002) measured commercial copy-protected discs.
  - On SunnComm MediaCloQ (Charley Pride, *A Tribute to Jim Reeves*), tracks 1–15 were music marked as data, with
    correct starts.
  - Cactus Data Shield and Key2Audio showed wrong flags and starts, depending on the drive.
  - cdparanoia of 2002 extracted them on one of two drives.
- **In GNOME today:** such tracks are already absent from the listing and refused by query_info. After the fix, a
  typed direct open is refused too.
- **If no track is flagged audio,** libcdio-paranoia may refuse the disc at open ("403: No audio tracks"; the code is
  checked, its effect on mounting is not).
- **The verdict:** negligible. It is one scheme from about 2001, and the tracks are already invisible.

## 4. Track 0: what the four recommend
| Reviewer | In !369 | Later |
|---|---|---|
| 1 | keep refusing | a separate change: a length floor, not the 32–37-frame silences, named so it is not "the first song" |
| 2 | keep refusing, and say so (option C) | a separate feature with a real-disc test |
| 6 | keep refusing | a separate change: a length floor, a drive check, and the type taken from the subchannel (CD-i Ready) |
| 3′ | keep a guarded direct Track 0 only if a real-disc test shows master returns the audio; otherwise separate | enumeration as a separate change |
| 3 | keep refusing, and document HTOA as a known compatibility exception | an intentional feature, perhaps `Track 0.wav`, only when the pregap is well defined and readable |
| 7 | keep refusing, and acknowledge the direct-URI cost | offer the pregap only with evidence that it is audio (CD-i Ready and i-trax put data there) and that the drive reads it |

**Our reading:** keep refusing Track 0 in !369, say so to the maintainer in one sentence, and register HTOA access as
its own item (X6). It was never listed or stat-able, and no desktop layer offers it. A guarded exception would add a
new code path to a merge request that is about refusing what is not a track.

Reviewer 3′'s real-disc test stays the way to settle it. With a known HTOA disc or a K3b-burned CD-R:
1. `cd-paranoia 0` as the reference;
2. `gio cat` of Track 0 on master and on the revision;
3. compare the PCM.

**Proposed sentence for the force-push comment or the note-4 reply** (reworded after reviewers 3 and 7, to state the
cost):
> Track 0 is now refused like any other number outside the TOC. libcdio-paranoia uses track 0 for the pregap before
> track 1, where some discs hide a recording, so on a drive that can read the pregap this removes an unlisted way to
> reach that recording by typing its name. It was never listed; offering it on purpose would be a separate change.

## 5. Not settled here
- Reviewer 7's image test, not reproduced by us. It could be repeated in a container with a BIN/CUE image: the same
  10 s pregap, track 0 through the backend's read calls on master, and refused on the revision.
- The 11–20 disc's title and pressing; the reviewers name different releases.
- libcdio master's new TOC checks (`59bfac5`).
- Whether query_info refuses Track 0 on master.
- All drive behaviour. Nothing was tested on hardware by the reviewers or by us.
