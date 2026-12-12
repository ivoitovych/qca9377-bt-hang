**Title:** cleanup_pr: don't ask to resend a series that has been applied

**Body:**

I got this mail for a patch that had been applied two days earlier:

> This series was picked up by the CI more than 2 weeks ago and the pull
> request created for it is still open, which means the series was never
> applied to the tree.

The patch is bluez.git 766f9ec42a39, the pull request is bluez/bluez#2935.

`cleanup_pr.py` only checks the age of a pull request created from a patchwork series. `sync_patchwork.py` closes the pull request of an applied series without a mail, but it runs after the cleanup. Here the state changed after the Sync run of 2026-12-11 16:29 UTC, the next run was on 2026-12-12 08:22 UTC, and the pull request got older than 2 weeks in between, so the cleanup handled it first.

- The first commit reads the state of the patches. If none of them is pending, the pull request is left to `sync_patchwork.py`, which also deletes its branch.
- The second commit is for a series that was applied partly, as in bluez/bluez#2926 (2 of 4 patches). The mail lists the patches that are still pending instead of saying that the series was never applied.

The mail for a series with all its patches pending is unchanged.

Tested with fake GitHub and mail objects in the CI image: with the two series above read from patchwork.kernel.org, there is no mail for the first one and the second one lists its patches 3 and 4. It was not run in the Sync workflow itself. I have a small unit test for `cleanup_pr.py` and can add it if you want tests in this repository.
