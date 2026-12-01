# gvfs !369 revision: outside review round 1 — findings, checks and what changes (2026-12-01)

The review request is `reviews/2026-11-30T2344Z-gvfs-369-revision-review.md`. Five reviewers answered: 1, 2, 3, 6
and 7. Their full answers are stored privately; this page keeps the findings only.

**Verdicts:**
- **Reviewers 1, 3 and 7:** push the code.
  - Reviewer 3 asks to correct the note-4 reply first.
  - Reviewer 7 asks to change the note-4 reply first.
- **Reviewer 2:** a minor revision, then push.
- **Reviewer 6:** not yet. There is no bug in the code, but two changes and three text fixes are needed before the
  push.

**No reviewer found a defect that affects a conforming disc.**

## 1. Agreed by all five
| Question (§10) | Answer | Our check |
|---|---|---|
| 1. First track above 1 | Support it everywhere. | Agreed. See §2 for the stronger source. |
| 2. Merge the two `do_query_info()` messages | Yes. The surviving message covers both cases, and malformed names still get "No such file". | Agreed. |
| 3. Fallback when the range is unknown | An empty listing. Never `1..count`, which would list files that open and query refuse. | Agreed. See §3a for the wording. |
| 4. Pass the first track into `set_info_for_track()` | No. It needs only the first number. | Agreed. |
| 5. Commit message | Accurate, and the length is acceptable. | Small edits, see §3. |

## 2. The source for a first track above 1 (reviewers 2, 3 and 7)
- **Our review request was wrong here.** It cited ECMA-130, a CD-ROM standard, for audio discs (reviewers 2, 3 and 7).
- **The audio-CD standard is IEC 60908:1999.**
  - **Reviewers 2 and 7** quote its clause 17.5.1.
  - **We checked the text ourselves**, in the definition of TNO (track number): "The track numbering shall start with
    the value 01 and shall increment by one. In the case of a program stored on several discs, the numbering may be
    continued." (`pdftotext` of the second edition, 1999; the clause heading reads "17.5.1 Mode 1 for DATA-Q".)
  - **Page number:** the printed page was not checked, so the reply cites the clause only. No link is posted.
- **The reply now rests on three points:** IEC 60908, MMC's "not required to be one", and libcdio-paranoia indexing
  by track number minus the first track (reviewer 3: its header documents that subtraction).
- **Dropped from the reply:** the ECMA-130 sentence and the December 2018 libcdio-devel report.

## 3. Changes adopted (package `revision-369-20261202/`, being built)
a. **Explicit empty range in `do_enumerate()`** (reviewers 2 and 6): `first_track = 1; last_track = 0;` with a
   comment.
   - Today the loop is empty only because `first_track` is 0xFF. That is the same indirect reasoning note 1 objected
     to.
   - Reviewer 6 notes that libcdio's getters fail together, so this changes readability only.
b. **Range bounds in `get_track_range()`** (reviewer 2): it keeps both sentinel checks and adds
   `first >= CDIO_CD_MIN_TRACK_NO`, `first <= last` and `last <= CDIO_CD_MAX_TRACKS`.
   - **Why:** without these bounds, the listing could produce a name that the 1..99 parser refuses.
   - **Scope:** defensive only, since a conforming TOC cannot reach these cases. Adopted because it costs three lines
     and keeps listing, open and query consistent.
c. **Commit message** (reviewers 6 and 7):
   - say that `do_query_info()` used the track count as its upper bound;
   - drop the `4294967297` / `sscanf` sentence, which describes one build's behaviour;
   - add that a disc numbered above 1 was not at hand, so listing and file info were checked against a simulated
     drive.
d. **Tests** (reviewers 2, 3, 6 and 7):
   - each sentinel alone and both together;
   - first track 0, a last track above 99, first > last;
   - negative and inverted sector ranges on an audio track, with paranoia never started;
   - equal first and last sectors.
   - **The listing test's titles** (reviewer 6, **confirmed**): `tests/gvfs-cdda-listing-test.py` seeds the metadata
     list itself ("Title n"), so `fetch_metadata()` is not exercised.
     - The fix: a variant on durations (`xattr::org.gnome.audio.duration`) through the real `fetch_metadata()`, if the
       simulator allows it.
     - The reply says "metadata", not "title".
e. **Text of the review request §7** (reviewer 6, partly right):
   - Ubuntu 24.04's package is `10.2+2.0.1-1.1build2`, as §2 says. The `10.2+2.0.0` in §7 is the version that
     pkg-config reports for it. Both are now given.
   - "Refused: Track 4" names its disc (1–3).
   - "3,528,000 bytes" is to say whether it is payload or the whole WAV stream (reviewer 2).
f. **§6 of the request** (reviewer 7): `do_enumerate()` also calls `set_info_for_track()`, after its range check and
   the audio flag. `g_list_nth_data()` takes an unsigned index, so a negative offset becomes a huge index and NULL, not
   a crash (reviewers 2, 6 and 7). No code change.

## 4. Not adopted
- **Adding IEC 60908 to the commit message** (reviewer 2): the reply carries the reason. Reviewers 6 and 7 would
  rather shorten the message.
- **Failing the listing with an I/O error instead of an empty one** (reviewers 2 and 3 mention it): a user-visible
  change, outside this merge request.
- **Reviewer 1's "nothing missing on this push"** stands for the code. The extra tests above cost nothing to the patch.

## 5. The real drive (split: reviewers 2 and 6 before the push; 3 and 7 optional; 1 not needed)
- `do_enumerate()`, `do_query_info()` and `set_info_for_track()` changed after the last real-drive run.
- The commit message's final paragraph ("Track 0, 14, 99, 257 and 1junk fail at once …, and Track 1 to 13 still
  read") was observed on the posted build, not on this revision (reviewer 6, **confirmed**).
- **Recommended:** one run on the laptop's drive with the same 13-track disc, the old `gio cat` cases, plus
  `gio list -a 'xattr::*'` and `gio info` on Track 13 and Track 14. This needs the operator's word and the disc.
- **Otherwise:** the paragraph is reworded to say which build it describes.

## 6. Replies, round 2 text (the author edits and posts them)
> **Note 1.** Done. Both the first and the last track number are now checked against CDIO_INVALID_TRACK.

(If §3b stays, append: "and the range must lie within 1 to 99.")

> **Note 2.** Done. The check is one helper, is_audio_track(), shared by do_open_for_read() and do_query_info(). The
> existing "The file does not exist or isn’t an audio track" message covers both cases.

> **Note 3.** Done. The sector lookup failure now has its own string, "Error from “libcdio” on drive %s", with a
> translator comment. The "paranoia" string stays on the failed read in do_read().

> **Note 4.** I went with supporting a first track other than 1, everywhere. IEC 60908:1999, clause 17.5.1, lets
> track numbering continue across the discs of a multi-disc program, and MMC says the first track number is not
> required to be one. libcdio-paranoia already indexes its track table by track number minus the first track, and
> fetch_metadata() builds its list from the first track.
>
> do_enumerate() now lists from the first to the last track number, and set_info_for_track() indexes the metadata
> from the first track. On a simulated disc numbered 2 to 4, master could read Track 4 by name but left it out of the
> listing and gave Track 2 the metadata of track 3; with the revision all three are listed, each with its own
> metadata. A disc numbered 1 to 3 behaves as before. I have no physical disc whose first track is above 1, so that
> case is tested with a simulated drive only.

**With the force-push** (it replaces the separate "Thank you" reply):

> Force-pushed: rebased on current master, and the commit now covers the four review notes.
> New string: "Error from “libcdio” on drive %s".
> Thanks for the review!

The "New string" line is kept (reviewer 6): it matters for a stable branch under string freeze.

Add the real-drive result here if that run is done.

## 7. The next round
After the package of `revision-369-20261202/` is built and tested, round 2 goes to the same reviewers. It covers the
changed code (§3a, §3b), the new tests and the text above. Rounds continue until no reviewer finds anything.
