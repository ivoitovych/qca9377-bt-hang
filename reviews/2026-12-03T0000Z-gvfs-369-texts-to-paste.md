# gvfs !369: the texts to paste (2026-12-03)

The same texts as the push-ready page (`reviews/2026-12-02T2140Z-gvfs-369-round4-findings-and-PUSH-READY-texts.md`),
approved in rounds 4 and 5, laid out for copying:
- each of the maintainer's comments is quoted word for word, so the right thread can be matched;
- each reply is in a code block, with one line per paragraph, so GitLab adds no line breaks of its own.

Merge request: https://gitlab.gnome.org/GNOME/gvfs/-/merge_requests/369

**Status (2026-12-03): comments 1–5 are ALREADY POSTED.**
- **Replies 1–4** are in the review threads.
- **The force-push comment** is posted as a separate comment on the MR.
- **Do not post them again.** They stay below for the record only.
- **The only pending action** is the description update, in the block headed "FINAL: the update to append". Jump
  straight to it.

---

## Comment 1 of 5

Ondrej Holy, on `daemon/gvfsbackendcdda.c` at the new lines 627 to 629:

```c
+  /* Only audio tracks on the disc can be opened */
+  if (track_num == -1 || last_track == CDIO_INVALID_TRACK ||
```

> It would be good to check CDIO_INVALID_TRACK also for first_track

**ALREADY POSTED 2026-12-03 — for the record, do not post again:**

```text
Done. Both the first and the last track number are now checked against CDIO_INVALID_TRACK, and the range must lie within 1 to 99.
```

---

## Comment 2 of 5

Ondrej Holy, at the new lines 629 to 631:

```c
+  if (track_num == -1 || last_track == CDIO_INVALID_TRACK ||
+      track_num < first_track || track_num > last_track ||
+      !cdio_cddap_track_audiop (cdda_backend->drive, track_num))
```

> do_query_info() still validates only track_num > drive->tracks, so it would be good to share this check between both

**ALREADY POSTED 2026-12-03 — for the record, do not post again:**

```text
Done. The check for numbered tracks is one helper, is_audio_track(), shared by do_open_for_read() and do_query_info(). The existing "The file does not exist or isn’t an audio track" message covers both cases.
```

---

## Comment 3 of 5

Ondrej Holy, at the new lines 646 to 648:

```c
+      g_vfs_job_failed (G_VFS_JOB (job), G_IO_ERROR, G_IO_ERROR_FAILED,
+                        /* Translators: paranoia is the name of the cd audio reading library */
+                        _("Error from “paranoia” on drive %s"), cdda_backend->device_path);
```

> This failure comes from the libcdio, not from paranoia

**ALREADY POSTED 2026-12-03 — for the record, do not post again:**

```text
Done. The sector lookup failure now has its own string, "Error from “libcdio” on drive %s", with a translator comment. The "paranoia" string stays on the failed read in do_read().
```

---

## Comment 4 of 5

Ondrej Holy, at old line 619 / new line 624 and the new line 625:

```c
   track_num = get_track_num_from_name (job->filename);
-  if (track_num == -1)
+  first_track = cdio_get_first_track_num (cdda_backend->drive->p_cdio);
```

> If the first track really need not be 1, then do_enumerate() and set_info_for_track() needs to be changed as well.

**ALREADY POSTED 2026-12-03 — for the record, do not post again** (three paragraphs):

```text
I went with using the disc's actual first track number for opening, querying, enumeration and metadata indexing. IEC 60908:1999, clause 17.5.1, lets track numbering continue across the discs of a multi-disc program, and MMC says the first track number is not required to be one. libcdio-paranoia already indexes its track table by track number minus the first track, and fetch_metadata() builds its list from the first track.

do_enumerate() now lists from the first to the last track number, and set_info_for_track() indexes the metadata from the first track. On a simulated disc numbered 2 to 4, master could read Track 4 by name but left it out of the listing and gave Track 2 the metadata of track 3; with the revision all three are listed, with the metadata taken from the corresponding track entries. A disc numbered 1 to 3 behaves as before. I have no physical disc whose first track is above 1, so that case is tested with a simulated drive only.

Separate and not changed here: cdio_get_track_sec_count() checks the track number against the track count, so durations can still be wrong on a disc numbered above 1. On a simulated disc numbered 5 to 7, tracks 5 and 6 get 0 s. Master computed the same values but never showed them, because it listed nothing on such a disc.
```

---

## Comment 5 of 5

Ondrej Holy, general comment:

> Looks ok, except for the mentioned.

**ALREADY POSTED 2026-12-03 as a separate comment on the MR — for the record, do not post again.** The force-push
comment, five paragraphs:

```text
Force-pushed: rebased on current master, and the commit now covers the four review notes.

One case you have not seen yet: Track 0. libcdio-paranoia maps it to the initial pregap before the first track, where some discs hide a recording. As on master, Track 0 is not listed and query_info refuses it. It opens only when the disc's track numbers are valid and it has a pregap. The audio-track check is not used for it because libcdio's Linux driver rejects track numbers below the first track. Without a pregap it is now refused, instead of passing libcdio-paranoia's -402 on as a sector. On a test image with a 10 s pregap, this revision returned the same 1,764,000 bytes of pregap audio as master; the posted patch refused that name.

Retested on the original USB drive and 13-track disc: invalid names fail at once, the listing is unchanged, and the PCM of all 13 tracks is identical to direct cd-paranoia reads.

New string: "Error from “libcdio” on drive %s".

Thanks for the review!
```

---

## FINAL: the update to append to the merge-request description (after round 6, 2026-12-03)

Keep the posted description exactly as it is. Edit the merge request
(https://gitlab.gnome.org/GNOME/gvfs/-/merge_requests/369/edit), click after its last line ("Independent of !368 …"),
paste this block, and save.

- **This text** merges the round-6 reviewers' edits (`reviews/2026-12-03T0130Z-gvfs-369-round6-findings-and-final-append.md`).
- **Checked for it:** the attached program, unchanged, against the pushed commit (all seven table rows match), and CI
  on `5b722652` (success).
- **The divider** is `***`, not `---`. Placed directly under the last line of the existing description, `---` would
  turn that line into a heading if the blank line before it got lost; `***` always renders as a divider. Still
  check the Preview tab before saving.

```markdown

***

**Update after the review (force-push of 2026-12-03)**

The description and test results above refer to the revision posted on 2026-11-07. The rule above, opening only audio tracks between the disc's first and last track numbers, still applies to numbered tracks; Track 0 is the one exception, described below.

The force-pushed commit covers the four review notes:
- the first and last track numbers are both checked against CDIO_INVALID_TRACK, and the range must lie within 1 to 99;
- one helper, is_audio_track(), is shared by do_open_for_read() and do_query_info() for numbered tracks;
- the sector lookup failure has its own string, "Error from “libcdio” on drive %s";
- do_enumerate() lists from the first to the last track number, and set_info_for_track() indexes the metadata from the first track.

It also fixes the GError leaks in do_query_info()'s failure paths.

Track 0 is libcdio-paranoia's initial pregap before the first track. Master opens it by name; the revision keeps that direct read when the disc has a pregap and valid track numbers. Track 0 stays unlisted, and query_info still refuses it, as on master. On a disc without a pregap, such as the 13-track disc above, it is refused. On a BIN/CUE disc image with a 10 s pregap, the revision returned the same 1,764,000 bytes of pregap audio as master.

Retested with the revised patch on the same drive and 13-track disc: the invalid names tested fail at once, the listing is unchanged, and the PCM of all 13 tracks is identical to direct cd-paranoia reads. The attached program, unchanged, gives the table above with the revised patch. An extended version of it was used for listing, file info and Track 0.

!368 has since been merged as cb179822. The independence statement above describes the two patches as posted; this commit is rebased on a master that contains !368. The patch still applies cleanly to gnome-46, -47, -49 and -50.
```

## SUPERSEDED — historical drafts below. DO NOT USE; nothing below this line is to be posted.

The only text to post is the FINAL block above. What follows is kept for the record: the first append draft (before
round 6) and, under it, the earlier replacement description.

### The first append draft (before round 6) — superseded

Why the description is appended to and not replaced: the operator noticed that the replacement drafted further down
would delete the posted description's real information:
- the link to the attached test program;
- the real-drive test list, the table, and how to run the program;
- the statement that !368 and !369 are independent.

The maintainer would see the description shrink without explanation. The first append draft was (SUPERSEDED, do not
paste):

```markdown

---

**Update after the review (force-push of 2026-12-03)**

The commit now also covers the four review notes:
- the first and last track numbers are both checked against CDIO_INVALID_TRACK, and must lie within 1 to 99;
- one helper, is_audio_track(), is shared by do_open_for_read() and do_query_info();
- the sector lookup failure has its own string, "Error from “libcdio” on drive %s";
- do_enumerate() lists from the first to the last track number, and set_info_for_track() indexes the metadata from the first track;
- the GError leaks in do_query_info()'s failure paths are fixed too.

Track 0 is libcdio-paranoia's initial pregap before the first track. It still opens as on master when the disc has a pregap and valid track numbers, and it stays unlisted. On a disc without a pregap, such as the 13-track disc above, it is refused.

Retested with this commit on the same drive and 13-track disc: invalid names fail at once, and the PCM of all 13 tracks is identical to direct cd-paranoia reads. The attached program covers the open path. Listing, file info and Track 0 were tested with an extended version of it and with a BIN/CUE disc image. The commit still applies cleanly to gnome-46, -47, -49 and -50.
```

**About the review of this text:** the reviewers approved the replacement below, not this append. Every statement in
the append comes from texts they did approve: the four replies, the force-push comment and the replacement. Three
facts were checked for it:
- **The branches:** the final commit applies cleanly to gnome-40, 42, 45, 46, 47, 49 and 50, checked read-only on
  2026-12-03 in `/root/exp/gvfs-369-push` (`tmp/gvfs-369-port/branch-apply-check.sh`).
- **"Refused on a disc without a pregap":** the real-drive run of this commit.
- **"Extended version of it":** the test programs of the revision packages.

### The replacement description — SUPERSEDED, DO NOT USE

Kept for the record; it was the draft before the operator's decision above.

```markdown
**cdda: Refuse to open invalid and non-audio tracks**

Closes #894.

do_open_for_read() passed whatever number it found in the file name to libcdio. With a 13-track disc, Track 99.wav kept the drive busy for more than five minutes and Track 257.wav returned track 1.

This change:
- parses the number strictly (0 to 99, leading zeros allowed);
- opens only numbered audio tracks between the disc's first and last track numbers, with one check shared with do_query_info(). The first track need not be 1;
- lists the audio tracks from the first to the last track number, and indexes their metadata from the first track;
- keeps Track 0, libcdio-paranoia's initial pregap, opening as on master when the disc has valid track numbers and a pregap; it stays unlisted;
- fails with an error naming libcdio when the sector range is bad;
- fixes the GError leaks in these failure paths, and the parser's leak.

Tested:
- on a USB drive with a 13-track disc: bad names fail at once, and the PCM of all 13 tracks matches direct cd-paranoia reads;
- with a simulated libcdio driver: discs numbered from above 1, mixed-mode discs, bad track-number ranges and bad sector ranges;
- with a disc image that has a pregap: Track 0 returns the same audio as master.
```
