**Pull request B. Title:** sync_patchwork: clean up the pull requests when no series is new

**Body:**

When no patch at all is new in the project, the Sync step fails, and no pull request is closed:

- `Patchwork.get_series_by_state()` returns `series`, a name that is not assigned at that point (`UnboundLocalError`);
- with that fixed, `sync_patchwork.main()` returns before `cleanup_pullrequest()`.

So the pull requests of the last series to be applied, superseded or archived stay open with their branches until some other series turns up as new.

**Commits 2 and 3** fix those two places: an empty list is returned, and the cleanup runs with it.

**Commit 1 comes first because of what commit 3 makes possible.** With no new series, `cleanup_pullrequest()` closes every pull request created from a series and deletes its branch, and a closed pull request is not created again. Today an answer of patchwork that is not a list is not noticed by `get_all()`: `{}` or an empty string gives no items. And `get_series_by_state()` skips a patch that has no `series` field, which drops its series from the result. With the two lines fixed and nothing else, such an answer reads as "no new series". I ran that: with every pull request one day old and the list of new patches answered by `200` and `{}`, the step exits 0 after closing all 24 pull requests and deleting their branches, 22 of them for series with every patch new. Commit 1 makes both cases an error, so the run fails and closes nothing, as it does today.

**Commit 4** adds unit tests (`python3 -m unittest discover -s tests`): the answers `get_all()` and `get_series_by_state()` accept and refuse, and `main()` with a fake GitHub.

**One thing I left for you to decide.** After this, one valid empty answer from patchwork closes every pull request made from a series. That is the same trust the cleanup already puts in a non-empty answer, but the cost of a wrong answer is higher. If you would rather have each closure confirmed first by reading that series' patches, I can add it.

**Relation to the mail fix.** The pull request "cleanup_pr: don't tell submitters that an applied series was never applied" leaves a series with no new patch to this cleanup. The two are independent: each applies and passes its tests alone. With only that one, the pull request of an applied series stays open while no patch is new. With only this one, it is still closed by the age check with the old mail.

**Testing.** I ran the whole action in the CI image (`cleanup`, then `patchwork`) against local stand-ins for the GitHub API, Patchwork and the SMTP server, with no network, with patchwork holding no new patch:
- unmodified: the patchwork step fails;
- with these commits: it exits 0; together with the mail fix it closes the pull request of the applied series and deletes its branch.

It was not run on GitHub itself. I can share the replay setup.
