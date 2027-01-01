# Project knowledge review, 2027-01-01 13:57 UTC

Written from memory, without opening any file, at the owner's request, to keep the understanding of this working
stretch (2026-12-25 to 2027-01-01). It continues the reviews of 2026-12-21 and 2026-12-25
(`2026-12-21T0437Z-project-knowledge-review.md`, `2026-12-25T0728Z-project-knowledge-review.md`); what they say
about older work stands unless this page says otherwise. Statements are marked where I am unsure. A clarification
addendum (same date-time in its name) checks the doubtful ones; this page stays as written.

## Part 1. Summary of the project and its present state

**What the project is.** It finds and fixes the Bluetooth defects met in daily use of one laptop, and every other
defect met on the way; each is registered with evidence, traced in source, and answered upstream with a tested
change. The owner sends everything himself; nothing is sent, posted, opened or filed without his own yes.

**What this stretch was.** One piece of work took all of it: the answer to the gvfs maintainer's review of
2026-12-10 of merge request !369 (the audio-CD backend), together with the libcdio fix he asked us to report. It
went through seven exchanges with outside reviewers in eight days. None found a defect in the library fix. Several
found real things elsewhere, each by running code, and each was confirmed by a run of ours before it changed
anything:

- a name that does not parse reached the drive's track range before being refused (one condition);
- file info and the listing published a size for a track whose sector range is broken, while open refused it
  (a check of about fifteen lines);
- GLib's strict number parser lets a vertical tab through, so `Track \v1.wav` read track 1, on the real disc too
  (one condition);
- our own libcdio test could not see two kinds of mistake, because its small driver, and the BIN/CUE driver,
  answered in ways that hid them (the driver rewritten to answer for every track number; one more disc).

The code was rebased five times onto moving upstream heads, and the 13-track disc was read three times with the
code of the day.

**Where it stands at this minute.** Nothing has been sent. The maintainer has been waiting since 2026-12-10. The
current code is: gvfs, two commits (`c6c9c758`, `b8609089`) on master `7e915c7b`; libcdio, three commits
(`730ec230`, `ce0553d5`, `69746248`) on main `dac414ae`. The current self-contained page for reviewers is
`reviews/2027-01-01T0531Z-gvfs-369-and-libcdio-answer-to-maintainer-review-selfcontained.md`, with three parts.

On 2027-01-01 the owner said the set has become overweight and asked for it to be cut into independent
contributions, for a follow-up page for the reviewers, and for the issues we could file. The follow-up page
(`reviews/2027-01-01T1323Z-…-follow-up-changes-split-plan-and-issue-texts.md`) proposes the cut; nine reviewers
answered it an hour ago. They agree on most of it and disagree on one point: whether the broken-range check in
file info and the listing leaves !369. I have built a three-commit gvfs branch that serves either answer and
started two runs: one tests its middle commit, one produces reproduction packets for the issue texts, because
libcdio's bug template asks for input, output and environment and our texts had only descriptions. Neither has
reported. The owner has not yet decided the cut.

**Everything else waits**, as it did a week ago: the Qualcomm reply, the second version of the SCO fix, the kernel
fix for a timeout reported as an authentication failure, the backport requests, the headset that reconnects. The
owner's remark of 2026-12-25 that the project was stuck in housekeeping was answered by leaving housekeeping; the
present risk is the opposite one, polishing a single contribution while a maintainer waits.

## Part 2. Table of contents

1. The shape of this stretch, and what it taught about the work
2. The owner's decisions and wishes, with their scope
3. gvfs !369: the code as it is, and how each part got there
4. libcdio: the three commits as they are, and how each part got there
5. What the reviewers found, who was right, and how each point was settled
6. Evidence: what was run, on what, and what it does not show
7. The cut into smaller contributions: the facts, the positions, my recommendation
8. Issue texts: their state and what they still lack
9. Defects registered on the way (X10 to X25) and the private ones
10. The reviewers as an instrument: what works, what does not
11. Mistakes of this stretch and what they teach
12. Open questions and decisions
13. Workstreams
14. Operational knowledge

## Part 3. Short form

**1. Shape.** Seven exchanges, five rebases, three disc reads, one contribution, nothing sent. Each exchange was
justified by a real finding in the one before. The findings came from reviewers who ran code, never from those
who only read; and never in the library fix itself.

**2. Owner.** 12-25: contributions lead. 12-27: factual correctness is the judge, not consensus; do the homework,
leave nothing for the maintainer; the disc is mine to use; "increase the budget 25 %".
12-30: a page for clean reviewers, no reference to our repository, expecting no more significant change.
01-01: the set is overweight; cut it into independent pieces; a follow-up page; the issues. Not decided by him:
the cut itself; another round or send; filing issues; the libcdio policy for a driver's range beyond 1 to 99.

**3. gvfs.** Commit 1: five leaked errors and one string freed. Commit 2: strict name parser whose number must
start with a digit; open only for audio tracks between the disc's first and last number; `Track 0` (the pregap)
only before an audio first track, with file info, unlisted; sectors looked up once; listing and metadata by the
disc's own numbers; and, since 12-27, file info and listing refuse a track with a negative or reversed sector
range. The commit the maintainer reviewed already had the parser, the range helper, the listing by the disc's
numbers and the metadata offset.

**4. libcdio.** Commit 1: `cdio_get_track_sec_count()` compares with the disc's first and last track numbers,
uses the lead-out for the actual last track, refuses a requested track outside 1 to 99; BIN/CUE test. Commit 2: a
small driver in the `track` test that answers for every track number, six discs. Commit 3: unsigned subtraction.

**5. Reviewers.** Section 4.5 has the table of findings and how each was settled.

**6. Evidence.** Real disc (13 tracks, no pregap, numbered from 1); a harness with stand-ins; the real daemon on a
virtual drive whose emulator we changed to keep track numbers; libcdio's suites, mutations, sanitizers, three
other platforms. No pressed disc with a pregap, numbered above 1, or mixed mode.

**7. The cut.** Facts: what he reviewed already holds the numbering work. Proposal: only the broken-range check
leaves !369; libcdio as fix-plus-test and, later, the subtraction; other findings as issues. Reviewers: six for
moving the check out, one strongly against, one for a third commit, one conditional on what the cut tree
publishes (it publishes nonsense sizes). My recommendation: a third commit inside !369.

**8. Issues.** Nine drafts; corrections from the reviewers pending; reproduction packets being produced.

**9. Register.** X10 to X25, and two private leads.

**10. Reviewers as an instrument.** Clean readers who run code find things; rounds of the same readers converge
on wording; a page cut in parts passes filters that stop the whole.

**11. Mistakes.** Section 4.11.

**12. Open.** Section 4.12.

**13. Workstreams.** Section 4.13.

**14. Operational.** Section 4.14.

## Part 4. Detailed form

### 4.1 The shape of this stretch, and what it taught

The sequence, as I hold it:

| Date | What went to reviewers | What came back that mattered |
|---|---|---|
| 12-25 | a self-contained page for readers with no earlier context, on heads moved by 37 libcdio commits | (answers arrived 12-27) |
| 12-27 morning | the same on newer heads | no defect; a malformed name reaches the range lookup; libcdio test commit should use upstream's own include convention; releases 2.3.0 and 2.4.0 affected; nobody had shown per-track metadata with both fixes |
| 12-27 midday | a revised page, and the same cut in three parts for a reviewer who could not take it whole | the part-1 reader: a broken sector range is listed with a size but cannot be opened; the part-3 reader: the extreme test case cannot fail for a wrong lead-out |
| 12-27 afternoon | a short page holding only the differences | wording; one reviewer's count withdrawn; Solaris: our fix changes a 0 into another wrong number |
| 12-30 | a page for clean readers, telling the work as it stands, no reference to our repository | the vertical tab; the small driver hides a missing range check; an older libcdio-paranoia limit; "no new translated string" false |
| 01-01 early | the same revised | one more hole in the test (no disc numbered above 1 reached the lead-out branch); BIN/CUE wording; dates |
| 01-01 midday | a follow-up: the delta, a plan to cut, issue texts | corrections to issue texts; agreement on most of the cut; one disputed piece |

What I take from it:

- **Where defects were found.** Never in `cdio_get_track_sec_count()` as we changed it. Twice in gvfs code that
  was ours and new (the range lookup before refusal; the vertical tab, which is GLib's behaviour under our claim).
  Once in gvfs behaviour our own change exposed (the broken range). Three times in our tests (the extreme case;
  the refusing driver; the missing disc). The tests were the weakest part of the work, and mutation (change the
  library on purpose, see whether a test fails) is what showed it.
- **Who found them.** Readers who compiled and ran. Readers who only read agreed with us or corrected sentences.
  One reader twice reported a defect that is not in the commit; reading the commit settled it both times.
- **The cost.** A maintainer waiting three weeks. Each exchange was locally justified; the sum is what the owner
  named on 01-01 as overweight. I did not see it as a whole while inside it.
- **Upstream does not wait.** libcdio's main moved by about eighty commits while we reviewed, with an active
  author in the very driver our test uses. Every rebase was clean, which is luck as much as design.

### 4.2 The owner's decisions and wishes in this stretch

His words are from our exchanges of those days; where I paraphrase I say so.

- **12-25.** The project was "stuck in housekeeping"; contributions and reviews lead. He wanted renewed
  self-contained documents for fresh reviewers, the gvfs answer first.
- **12-27.** "Please use factuall correctness as the final judgement, not a consensus." I apply it as: a reviewer's
  point changes something only after the code or a run confirms it, however many say it; and a point one reviewer
  makes alone is checked the same way.
- **12-27, on the disc run** (paraphrased closely): if we have homework to do we do it; nothing is left undone for
  the maintainers; no work, no problem, no compromise for them; "the CD-ROM is connected, so please, it's yours".
  Scope as I read it: permission to install a newly built audio-CD backend on the laptop and read the disc, for
  this work; I used it again on 01-01 for the same purpose and told him each time. It is not a permission for
  anything else on the laptop.
- **12-27.** Raise the capture archive's budget by 25 %: done for the store that was at 93 %, 24 to 30 GB.
- **12-27.** He asked for a timer to check on long runs (5, then 10, then 15 minutes, each for one run). I set
  each and removed it when the run was delivered. It is a tool for a run, not a standing arrangement.
- **12-27.** Reviewers should get the differences, "a very concentrated diff", not the whole again; and he told
  me which version they had actually read.
- **12-30.** A new self-contained page for clean reviewers, all information in it, no reference to our
  repository, "I expect it to make no more significant change". That expectation failed: the clean readers found
  the vertical tab and the test gap.
- **01-01.** On a reviewer who could not take one of the parts: split further, or word it more plainly.
- **01-01.** "It gets too heavy, it gets too fat": if the set holds orthogonal changes, split them into
  independent contributions, even though a review is already open; a follow-up page for the reviewers; the issues
  we could submit; and he asked whether that is reasonable. I answered yes and wrote the page. **He has not yet
  said which cut to make.**
- **Standing, unchanged:** nothing upstream without his yes; he sends; maintainers get finished work; reasoning
  over rules; deletions need a list and a yes.

**Mine, not his:** every recommendation in 4.7 and 4.12.

### 4.3 gvfs !369 as it is

**Commit 1, "cdda: Fix leaks on failure paths"** (`c6c9c758`, unchanged since 12-18 except by rebases).
`g_vfs_job_failed_from_error()` copies the error it is given, so the caller's error leaked in five places (one
open failure, three file-info failures, the busy unmount) and the name parser leaked its copy of the name on the
failure path. The commit uses `g_vfs_job_failed()` where it can, frees after the copy in the unmount path, and
adds one `g_free (basename)` before `return -1`. It does not touch the success path's free. (A reviewer twice read
the hunk as removing that free. It does not.)

**Commit 2, "cdda: Refuse to open invalid and non-audio tracks"** (`b8609089`). What it holds, and where each
part came from:

| Part | Since | Why |
|---|---|---|
| Name parsed with `g_ascii_string_to_unsigned()`, 0 to 99 | the commit he reviewed | `sscanf("%d")` took `1junk` for 1; the library's track type is 8 bits, so 257 became 1 |
| The number must start with a digit | 01-01 | GLib's function skips a vertical tab and then takes a sign |
| `get_track_range()`, `is_audio_track()`, shared by open and file info | reviewed | the disc's first track need not be 1; master compared with the count |
| `track_num > 0 &&` before `is_audio_track()` in open | 12-27 | a failed parse (-1) asked for the range before being refused: three driver calls, now none |
| `has_pregap()` takes the two sectors; sectors looked up once | his request | |
| `Track 0` needs an audio first track | 12-18 | libcdio-paranoia gives "track 0" a range before a data first track too |
| File info for `Track 0` | his request | |
| Listing from the first to the last track; metadata by the offset from the first track | reviewed | master lists 1 to the count and indexes `track_num - 1` |
| Open fails with an error naming libcdio on a negative or reversed sector pair | reviewed | |
| File info fails the same way and the listing omits such a track | 12-27 | otherwise a file is advertised that open refuses; on discs numbered above 1 our listing makes it visible |

**Mechanisms worth keeping.**
- libcdio-paranoia's "track 0" is sectors 0 to the first track's start minus one whenever that start is above 0,
  and an error code (-402) otherwise; it does not look at the track's type.
- `fetch_metadata()` builds its list from the disc's first track, one entry per track including data tracks, so
  the index is `track_num - first_track`. Durations come from `cdio_get_track_sec_count() / 75` for every track
  but the disc's last, for which the lead-out's and the start's whole seconds are subtracted. File sizes come
  from libcdio-paranoia's sector pair. So on a disc numbered above 1 sizes are right and durations need the
  libcdio fix.
- The WAV header holds libcdio's version string, so a header is 112 bytes with one build and 114 with another.
- A name with a vertical tab reaches the backend through `gio` and through the FUSE path; nothing in front
  rejects it.
- Against master, commit 2 adds one translatable string ("Error from “libcdio” on drive %s") and stops using
  "File doesn't exist" in this backend. I had claimed "no new translated string"; that was true only against our
  own earlier push.

**What it does to behaviour that a maintainer may ask about.** A track of no length (two tracks with the same
start) read as a WAV header alone on master; it is an error now. A data track's pregap read as a WAV on master
(or hung on a drive); refused now. `Track 1junk.wav` had file info on master; refused now.

### 4.4 libcdio as it is

**The defect.** `cdio_get_track_sec_count()` compared the track number with the track count. Since `a790e8c2`
(releases 2.3.0 and 2.4.0) it also took "the track whose number equals the count" for the last. Three tracks of
300, 150 and 450 sectors: numbered 2 to 4, it answers 300, 600, 0; numbered 5 to 7, 0, 0, 0. Releases 2.1.1 and
2.2.0 answer 300, 150, 0 for 2 to 4.

**Commit 1** (`730ec230`, subject now "track: use the disc's track numbers in cdio_get_track_sec_count()",
because upstream's subjects are "area: summary"). Compares with `cdio_get_first_track_num()` and
`cdio_get_last_track_num()`; the lead-out for the actual last track; returns 0 when either is the invalid value,
or the track asked for is outside 1 to 99 or outside the range. New refusals against the old code: a track below
the disc's first that was within the count (it went on to the driver); any track when the count was the invalid
value; a track above 99 that was within the count. Its message names the two drive back ends it does not fix.
Test: BIN/CUE sheets starting at 1, 2, 5 and 97 on a four-sector image.

**The choice it embodies.** For a driver that reports a range leaving 1 to 99 (first 97, four tracks), tracks 97
to 99 are still answered, and for track 99 the driver is asked for the start of track 100. Alternatives: refuse
only that request; refuse the whole disc (gvfs's own `get_track_range()` does that). The grid experiment of 12-19
showed a whole-range guard refuses 503 in-range requests. Two reviewers prefer a stricter policy; the pull-request
text states the choice and how to reverse it. It concerns only tables no valid disc has.

**Commit 2** (`ce0553d5`, "test: check cdio_get_track_sec_count() with out-of-range track numbers"). One file.
A `CdIo_t` on the stack with three callbacks, as upstream's `mmc_timeout.c` does, `cdio_private.h` included by
relative path. The driver has a start for every track number, 100 sectors apart, and the numbers above the last
reported track start 50 after the lead-out, so that one of them used for the lead-out is noticed. Six discs:
(1,3), (0,3), (2,99), (97,3), (97,4), (250,5). Why each property: a driver that refuses out-of-range tracks
itself hides a missing range comparison in the library (that was our first driver, and it is what the BIN/CUE
driver does); and the BIN/CUE driver answers a lookup of the number after the last track with the lead-out's
position, so a sheet cannot tell "asked for the lead-out" from "asked for track last+1"; and without (97,3) no
disc numbered above 1 had a last track that the 1-to-99 check lets through.

**Commit 3** (`69746248`, "track: subtract as unsigned in cdio_get_track_sec_count()"). `(unsigned int) next -
(unsigned int) start` after the check `next > start`. The signed form overflows for a negative start and a large
next start; the FreeBSD driver can supply such a pair (seen with supplied `ioctl()` answers, not a drive). Its
test case uses the driver in an "extreme" mode where only the first track (-1) and the one after (`INT32_MAX`)
have a start. It fails without the change only where a sanitizer report is fatal. A negative start is not
refused, because that would change results that are defined today (-1 to 99 is 100 sectors).

**Mutation table, on `dac414ae`** (failing lines of `track`; library changed as named): 1-to-99 check removed 8;
both range comparisons removed 485; lower only 292; upper only 193; lead-out for every track 107 (and `bincue`
fails); lead-out never used 3; lead-out only when the first track is 0 or 1: 1; lead-out not used for track 99: 1.
With the first, refusing driver the three comparison removals passed. Without the disc (97,3) the last two passed.
One reviewer notes that in commit 2 alone "lead-out for every track" gives 106, since one line is commit 3's case;
I have not run that.

**Other upstream facts our texts rely on, read at `dac414ae`:** `cd-info`'s data-track loop runs to the count
(line 1267) and two nearby calls use track 1 (1249, 1261); `cddb_discid()` loops from 1 and ignores what its
lookups return, on locals that start uninitialised; the Linux driver keeps its table by position, so our fix is
enough there; the FreeBSD driver loops to the count and bounds its lookups by the count (720) or count plus one
(755, 780), and asks for the lead-out separately; the Solaris driver stores the last track number as the count,
fills its table at `i - first` and reads it at `i_track - 1`; `cdrdao.c` adds `START` to a signed start unchecked
(line 1171); `cdio_lsn_to_lba()` adds 150 unchecked; `example/flac-decoder.c` prints our function for every
track.

### 4.5 What the reviewers found, who was right, and how each was settled

| Point | Raised | Settled by | Outcome |
|---|---|---|---|
| A failed parse reaches `is_audio_track()` | one reviewer, by reading | a simulated drive that counts calls: 3 before, 0 after | code changed |
| libcdio test should include the private header as upstream's newer tests do | one | reading upstream; out-of-tree build | test commit became one file |
| Releases 2.3.0 and 2.4.0 carry the faulty form | three | tags containing the commit | texts |
| "also in ASan and UBSan builds" not backed by a full-suite run | three | ran both suites under sanitizers on main and tip | true now |
| Each track's own metadata with both fixes never shown | two | virtual drive, two libcdio builds, mapped paths read | shown; master gives the next track's entry |
| A broken sector range is listed with a size, open refuses | one (part-1 reader), with the real libraries | repeated in the harness and through the daemon | code changed |
| The extreme case passes when the lead-out is taken wrongly | one (part-3 reader) | mutation | driver tightened |
| `make distcheck` fails on plain main | one | read the Makefiles; he withdrew it (he had run out of tree); later it passed in-tree with a stub | not a finding |
| A second count in section 3.7 (161,799) | one, quoted by me unchecked | recount: 156,849 | corrected |
| Solaris: the last track's count changes from 0 to 1050 | one | the driver's index arithmetic in a harness | stated in commit message and text |
| **Leak left in gvfs commit 1** | one, twice | read master and the commit | **not there** |
| **A vertical tab gets through** | one (clean reader), ran GLib | GLib 2.80, 2.88, 2.91; harness; daemon; the real disc | code changed |
| **The small driver hides a missing range comparison** | one (clean reader), ran mutations | mutation: 0 failing lines before, 389 after | driver rewritten |
| Old libcdio-paranoia returns wrong ranges | one | the getters alone reproduce his table; the whole library behaves otherwise (0.90 wrong differently, 0.93 to 0.94 refuse to open, 2.0.0 right) | a stated limit |
| "No new translated string" | two | `git grep` on master | false against master; corrected |
| Commit subjects should be "area: summary" | one | upstream's log | retitled |
| No disc numbered above 1 reaches the lead-out branch in the test | one (clean reader) | two mutations passed, fail with one more disc | test line added |
| BIN/CUE driver answers for last+1 | one | read `_get_lba_track_bincue()` | message and text exact |
| The libcdio policy for a range beyond 1 to 99 | two | not a fact; stated as a choice | text |
| Refuse a negative start instead | two | it would change defined results | text says why not |

The pattern in the bold rows: a reader with no history, running code, finds what six readers with history did
not. And one confident reader can be wrong twice about one hunk.

### 4.6 Evidence, and what it does not show

- **The 13-track disc** (no initial pregap, numbered from 1), on the laptop, with Ubuntu's gvfs 1.54.4 plus the
  merged read-ahead change plus our two commits, built in a container against the laptop's library versions.
  Read on 12-18, 12-27 and 01-01, each time with the code of that day; each time 13 of 13 tracks identical in PCM
  to direct `cd-paranoia` reads, with the same checksums. The build recipe reproduced the earlier binary bit for
  bit each time before the new one was built. On 01-01: 15 names refused in 13 to 16 ms; and, before the new
  build was installed, `Track \v1.wav` read 54,503,010 bytes, the whole of track 1.
  It shows nothing about a pregap, numbering above 1, mixed mode, or a broken range.
- **The harness:** the backend's functions compiled unchanged against real libcdio and libcdio-paranoia, the job
  functions replaced. 70 output blocks, 12 Track 0 cases, 6 images; call counts; a sweep of 1,173 names; leak
  cases with a deliberate leak as control. It is not the daemon.
- **The virtual drive:** CDemu in a QEMU guest, changed locally in two places so that it keeps an image's track
  numbers (it renumbers from 1). The real `gvfsd-cdda` from Ubuntu's 1.54.4 with the backend file replaced, not
  from master. Discs: three audio tracks numbered 1 to 3, 2 to 4, 5 to 7 with CD-TEXT; with and without a
  pregap; data first; two tracks with one start (the range of no length; CDemu carries that sheet unchanged);
  audio, data, audio numbered 5 to 7. Two libcdio builds, the loaded one read from the daemon's memory map.
  Also the FUSE path. Master hangs on reading a data track and on `Track 0` without a pregap there.
- **libcdio:** each commit checked out exactly under autotools and Meson; the mutation table; both suites under
  ASan and UBSan on main and tip; a grid of 4 x 13,824 cases and 27 hand-made images, equal case by case across
  five bases; an out-of-tree build; an in-tree `make distcheck` with the ChangeLog rule stubbed; FreeBSD 15.1,
  NetBSD 11.1, MinGW under Wine; the FreeBSD driver's code with supplied `ioctl()` answers; the Solaris driver's
  index arithmetic in a harness.
- **Not shown anywhere:** a pressed disc numbered above 1, with a hidden track, or with a data first track; a
  drive on FreeBSD or Solaris; the macOS and MSVC jobs; gvfs master run as a daemon; whether CDemu's CD-TEXT
  packing is what a pressed disc has.
- **A loose end:** on a noise-filled image the healthy tracks came back with the two bytes of each sample
  swapped, identically from master and from our code. Unexamined; the guess is libcdio-paranoia's choice of byte
  order from the audio.

### 4.7 The cut into smaller contributions

**The fact that decides it.** The commit the maintainer reviewed (pushed 2026-12-03) already has the strict
parser, the range helper shared with file info, the listing by the disc's own numbers, the metadata offset, the
failing open on a bad range, and the leak fixes. I had thought of the numbering work as an addition; it is not.
Against that commit the backend now differs by 80 added and 31 removed lines.

**What is new since his review:** his four requests; the audio-first-track condition; `track_num > 0`; the
digit check; the broken-range check in file info and listing.

**My first proposal (the follow-up page):** only the broken-range check leaves !369, for a request of its own.
One of my reasons was wrong, as three reviewers said: I wrote that it "changes what master does on an ordinary
disc (a track of no length stops being an empty WAV)". That change is the open path's, which stays. What the
check changes is that file info and the listing stop advertising a track open refuses.

**Positions of the nine:** move it out (six); keep it where it is, strongly, because the cut tree advertises a
readable file that cannot be opened, on discs where master shows nothing (one); keep it in !369 as a third,
separately reviewable commit (one, who accepts either); decide by what the cut tree publishes for reversed and
negative ranges (one).

**What the data say.** We have run that tree's behaviour before: it is the state before the check. On the
reviewer's image it lists the broken track with a header-only size; on the simulated drive it publishes negative
sizes that show as huge numbers, and in three cases a plausible size for a track open refuses. By the conditional
reviewer's own test the check should stay.

**My recommendation now: a third commit inside !369**, "cdda: Don't list or describe a track that can't be
opened". It keeps the final tree identical to the one tested and read from the disc; it makes commit 2 exactly
"his requests plus three small corrections"; it gives the maintainer a piece he can take or leave without a
second merge request and without a known-inconsistent state in between. The cost is testing the middle tree,
which is the earlier state plus the digit check. I have built that branch; its final tree equals the tested one.
If the owner prefers the six reviewers' cut, the same branch serves: its first two commits are that cut.
This is my recommendation; the decision is his.

**libcdio.** Pull request A: the fix and the test commit (two commits; two reviewers would fold them, one would
put the subtraction third and open no second request). Pull request B: the subtraction, after A, because its test
needs A's driver. The "not changed here" list becomes issues. Whether A links them or they link A: most say the
issues link A; only the FreeBSD and Solaris ones concern A, and those two are already in commit 1's message.

**Other contributions, each on its own:** the CD-TEXT decoder fix (several say: a pull request, not an issue,
since a fix and a test set exist); gvfs durations from sectors; the track structures never freed; the seek
result; the udev object lifetimes.

### 4.8 The issue texts

Nine drafts are on the follow-up page. What the reviewers corrected, as far as I hold it:

- **GLib:** the conversion runs first and the first-character checks after, not the reverse; the signed variant
  has the same hole (two ran it); gvfs master does not use the function, so say it was found while testing a
  proposed parser; search GLib's tracker first.
- **`cddb_discid()`:** the locals are uninitialised, so a failed lookup is an uninitialised read, not a stale
  value; say the three images have identical starts, lead-out and count; one reviewer computes the right id as
  `10000c03` (not checked by me); the id is printed only in a build with CDDB support.
- **`cd-info`:** title it by the CD Analysis Report; "any layout with a data track"; line 1261 too; the check at
  1249 is described differently by two reviewers (the code comment speaks of CD-i Ready, the flag it sets is the
  hidden-track one).
- **FreeBSD:** line 720 bounds by the count, 755 and 780 by the count plus one; the lead-out is asked for
  separately and stored in the next slot; say which library produced the numbers, since on main the generic
  function alone gives 600 and 0; the 600 survives our fix (our run of 12-21 showed that).
- **Solaris:** both rows, and which are main's and which with our fix; the lead-out indexing; a table of first,
  count and computed last.
- **cdrdao:** the quoted operands belong to a second track's `START`; paste the exact file.
- **`cdio_lsn_to_lba()`:** the boundary is `lsn > INT32_MAX - 150`; could ride with pull request B or the cdrdao
  issue.
- **CD-TEXT:** "each following track string"; better as a pull request; add a tab-indicator case.
- **gvfs four:** the duration sentence was wrong about which track (the last *audio* track of an Enhanced CD is
  not the disc's last, so it takes the sector-count path); the whole-seconds subtraction for the last track is a
  second defect; for the seek, lead with `G_SEEK_END`, because the client turns a relative seek into an absolute
  one before it reaches the backend; an unref of NULL is a GLib critical, not a crash; 24 bytes is for 64-bit;
  file them after !369 is answered, as small merge requests.

**What none of them noticed:** libcdio has a bug-report template asking for the input, the output given, the
expected behaviour and the environment. Our texts describe; they do not reproduce. A run is producing a
reproduction packet for each.

**A caution raised by one reviewer:** for undefined behaviour while reading an image file, look for the
project's way of reporting privately before posting a reproducer. libcdio's tree has no security policy file
that I found. That is the owner's call.

### 4.9 Defects registered

X10 (gvfs track structures not freed), X11 (seek result), X12 (`cddb_discid()`), X13 (`cd-info`), X14 (FreeBSD
driver), X15 (cdrdao `START`), X16 (gvfs durations), X17 (gvfs mount lifetimes), X18 (`cdio_lsn_to_lba()`),
X19 (CD-TEXT decoder: every following string that ends in the pack where the disc's string ends is numbered
from 1; wrong on 159 of 434 generated discs numbered from 2; two equivalent one-statement fixes), X20
(`gvfsd-fuse` crashes when started before any gvfs daemon), X21 (Solaris driver), X22 (`cd-paranoia -Q` crashes
on a disc with two tracks at one start), X23 (GLib vertical tab), X24 (gvfs takes a track name under any path),
X25 (old libcdio-paranoia). Two further findings that concern memory safety in drive back ends are kept out of
the public register until a fix exists.

### 4.10 The reviewers as an instrument

- A page must be checked as its reader uses it: every embedded patch taken out and applied to a fresh upstream
  tree. Since that check exists no reviewer has had to repair a patch, and several confirmed blob ids.
- The same readers, asked again, converge on wording. New readers, and readers who run code, find defects.
- A reader who could not take the page whole could read it in three parts; when one part failed later, trimming
  it to what concerns its commit and saying the guard study in plain words is the current attempt, untested.
- After a round, the differences are what to send, against the version they actually read.
- Reviewers' numbers need the same checks as ours: one count and one report were wrong and I had quoted the
  count.
- They do not read the project's contribution rules for us: nobody mentioned the bug template.

### 4.11 Mistakes of this stretch

| Mistake | How found | What it teaches |
|---|---|---|
| The first real-disc run of 12-27 failed on every name | the log: "not mounted" (installing the backend unmounts the disc) | a run script must establish its own preconditions |
| A reviewer's count quoted on our page unchecked | three reviewers | a number is ours only after we count it |
| "No new translated string" | two clean readers | "new" needs a stated baseline; ours was our own earlier push |
| "Master does not list such a disc at all" | clean readers | one disc is one disc (again) |
| The refusing test driver; the missing disc; the extreme case | reviewers' mutations | a test is judged by the mistakes it catches, so mutate |
| One of my reasons for the cut was wrong | three reviewers | the open path's change and the listing's change are two things |
| A finished run stopped a container another run was using | a stopped container mid-run | tell each run which containers are shared; re-run what was cut |
| Issue texts without the project's template | reading the template after the drafts | read the project's own rules before writing for it |
| Seven exchanges before asking whether the set is too big | the owner | weight is a property of the whole; look at it between rounds |
| A phrase in section 2 of this page had to be removed for the rules of this repository | before saving | |

### 4.12 Open questions and decisions

1. **The cut** (4.7): a third commit in !369 (my recommendation), a separate merge request (six reviewers), or
   as it is.
2. **Send, or one more look** at whatever the cut produces. Several reviewers say: run the cut tree and send,
   no further round.
3. **libcdio pull request A:** two commits or one; B separate or third on A.
4. **Issues:** which to file, in what order, and whether the CD-TEXT one is a pull request. The packets first.
5. **The GLib report:** two reviewers expect the gvfs maintainer to ask for its link.
6. **The policy for a driver's range beyond 1 to 99:** kept; the text offers the reversal.
7. **Reporting route for the image-parsing findings.**
8. From before, still open: the order of the other contributions; U36's candidate; `Cc: stable` for CO-44; a
   scheduled refresh of the off-disk copies; the cleaning of the scratch areas.

### 4.13 Workstreams

| Workstream | State |
|---|---|
| gvfs !369 answer | code final as two commits, and as a three-commit branch awaiting its middle-tree run; texts need the cut's outcome |
| libcdio fix | three commits final on `dac414ae`; texts to shorten once the cut is decided |
| Issue texts | nine drafts; corrections known; reproduction packets running |
| Follow-up to reviewers | answered by nine; their points not yet folded into a page |
| CD-TEXT decoder fix | cause, rule, two candidate fixes, a generated test set; not yet a branch |
| Qualcomm reply, SCO fix v2, CO-44, BT-31 backports, U36 | untouched since 12-21 or earlier |
| Daily upstream check | done on each working day of the stretch; nothing new |
| Laptop | runs our newest build of the audio-CD backend; earlier builds kept beside it; the kernel moved to a newer version than our records describe (unexamined) |
| Capture archive | budget 30 GB since 12-27 |
| Scratch areas | audited 12-25, not cleaned; this stretch added about ten run directories |

### 4.14 Operational knowledge

- **Branches** (in the two working clones): gvfs `r19` = the two-commit form; `r22` = three commits with the
  same final tree. libcdio `r21` = the three commits. Upstream heads are fetched into branches named by date.
- **Pages** are generated: a facts file, a generator, a checker that applies the page's patches to fresh
  worktrees, a script that cuts three parts (part 2 trimmed). The follow-up page of 01-01 was written by hand.
- **The laptop build:** Ubuntu's source package, the read-ahead patch, our commits as patches, Meson with
  warnings as errors, the installed form of the binary; first rebuild the previous binary as a control. Install
  with the script that keeps the running build under a dated name and unmounts first; the run script mounts,
  checks the listing, and stops if the disc cannot be listed.
- **Runs** each have a written brief and a work directory of their own; a run's report is a lead until the raw
  files have been read.
- **Saving** goes through the project's save tool; its scan has refused, in this stretch, one phrase about how
  the work is carried out.
- **Upstream facts change under us:** line numbers in `cdrdao.c` moved by 170 lines in four days. Cite code by
  function and statement in anything that will be posted; keep line numbers for pages with a stated head.

## Part 5. Postscript

- **The contribution is in better shape than its history suggests.** The library fix has not changed since
  12-21 and has been reproduced independently by several readers on several versions. The gvfs backend's final
  tree has been read from a real disc. What keeps moving is the edge: tests, texts, and what to put where.
- **The maintainer asked four questions.** Whatever form the cut takes, the reply to him can be four short
  answers, a two-line push comment and a description update of five bullets. One reviewer drafted such an update;
  it is the right size. The long page was for reviewers, not for him.
- **What I would do first after a break:** read this page and its addendum; read the two runs' results (the
  middle tree of the three-commit branch; the reproduction packets); put the cut to the owner with the data of
  4.7; then write the short texts for whichever cut he chooses, check both upstream heads, and prepare the
  sending checklist. Not another round unless he asks for one.
- **A thing I believe and have not shown:** that the gvfs maintainer will not object to a third small commit.
  He asked for the leak fixes to be split out, which suggests he prefers small commits; it is one data point.
- **Something that may be forgotten:** the laptop's audio-CD backend is our build, replaced twice in this
  stretch. A package update of gvfs would replace it silently with the unfixed code.
- **Something that is easy to get wrong:** "what the maintainer reviewed" is a commit authored in November and
  pushed on 2026-12-03, not master and not our later revisions. Any statement about what is "new" in !369 has to
  be measured against that commit.
- **On the numbers in this page:** the counts of the mutation table, the disc results and the commit ids I read
  from raw results or the repositories within the last day; the positions of the nine reviewers on the cut are
  from one reading of their answers and may be off by one in either direction; the line numbers are upstream's
  at the stated heads and will move.
