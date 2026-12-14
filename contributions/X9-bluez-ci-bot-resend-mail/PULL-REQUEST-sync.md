**Pull request B, opened as a draft. Title:** sync_patchwork: clean up the pull requests when no series is new

**Body:**

**Why a draft.** This changes when pull requests are closed, and one part of it is a decision for you ("What this does not solve" below). It is the fix for the limit named in the pull request "cleanup_pr: don't tell submitters that an applied series was never applied". The two are independent: each applies and passes its tests alone. I have not seen this state in production: the [Sync run of 2026-12-12](https://github.com/bluez/bluez/actions/runs/48951866457) processed 168 series, and patchwork listed over 400 new patches in the project on 2026-12-14. I reproduced it in a local replay of the action.

When no patch at all is new in the project, the Sync step fails, and no pull request is closed:

- `Patchwork.get_series_by_state()` returns `series`, a name that is not assigned at that point (`UnboundLocalError`);
- with that fixed, `sync_patchwork.main()` returns before `cleanup_pullrequest()`.

So the pull requests of the last series to be applied, superseded or archived stay open with their branches until some other series turns up as new.

**Commits 2 and 3** fix those two places: an empty list is returned, and the cleanup runs with it.

**Commit 1 comes first because of what commit 3 makes possible.** With no new series, `cleanup_pullrequest()` closes every pull request created from a series and deletes its branch, and a closed pull request is not created again. Today an answer of patchwork that is not a list is not noticed by `get_all()`: `{}` or an empty string gives no items. And `get_series_by_state()` skips a patch that has no `series` field, and does not check the id of a series, in the patch or in the answer for it, although the cleanup compares that id as a number. Each of these drops a series from the result. With the two lines fixed and nothing else, such an answer reads as "no new series" or as fewer series. I ran that: with every pull request one day old and the list of new patches answered by `200` and `{}`, the step exits 0 after closing all 24 pull requests and deleting their branches, 22 of them for series with every patch new. Commit 1 makes these cases an error, so the run fails and closes nothing. For `{}` that is what happens today, by accident of the undefined name. A patch without its `series` field is skipped today, and when no other new patch names its series, the pull request of that series can be closed: commit 1 corrects that as well.

**Commit 4** adds unit tests (`python3 -m unittest discover -s tests`): the answers `get_all()` and `get_series_by_state()` accept and refuse, and `main()` with a fake GitHub.

**What this does not solve, and a decision for you.** Commit 3 extends the cleanup to the case of no new series at all. The list of new patches can be well-formed and wrong (an empty list, a page that is not followed), and no check of its form can see that. The cleanup already trusts a list that is merely too short; with an empty one, every pull request made from a series is closed and its branch deleted. I ran that as well: `200` and `[]` while the patches are new closes all 24. The sync closes pull requests in a dry run too (`f102fd6`, 2022), so this holds for a dry run as well. Whether each closure should first be confirmed by reading that series' patches is your decision. I can add that, or cut this pull request down to commit 1, which stands by itself: it keeps a malformed answer from closing pull requests today.

**Relation to the mail fix.** That pull request leaves a series with no new patch to this cleanup. With only that one, the pull request of an applied series stays open while no patch is new. With only this one, it is still closed by the age check with the old mail.

**Testing.** I ran the whole action in the CI image (`cleanup`, then `patchwork`) against local stand-ins for the GitHub API, Patchwork and the SMTP server, with no network, with patchwork holding no new patch:
- unmodified: the patchwork step fails;
- with these commits: it exits 0, and closes the pull request of an applied series that is one day old, deleting its branch. An old one is still closed first by the age check, unless the mail fix is in as well.

It was not run on GitHub itself. I can share the replay setup.
