**Title:** cleanup_pr: don't ask to resend a series that has been applied

**Body:**

On 2026-12-12 08:23 UTC I got this mail for a patch that was applied to bluez.git on 2026-12-10 17:38 UTC as 766f9ec42a39:

> This series was picked up by the CI more than 2 weeks ago and the pull
> request created for it is still open, which means the series was never
> applied to the tree.

The pull request is bluez/bluez#2935.

`cleanup_pr.py` only checks the age of a pull request created from a patchwork series. `sync_patchwork.py` closes the pull request of a series that has no new patch anymore, without a mail, but it runs after the cleanup. Here patchwork reported the patch as applied at 16:40 UTC on 2026-12-11, after the Sync run that started at 16:29. The next run started at 08:22 the next day, and the pull request crossed the age limit in between, so the cleanup handled it first.

- The first commit reads the state of the patches, with the condition `sync_patchwork.py` uses. If none is pending, the pull request is left to `sync_patchwork.py`, which also deletes its branch. If the series or a patch cannot be read, nothing is done until the next run. This changes one existing case: a series that could not be read had its pull request closed without a mail.
- The second commit changes the mail. It no longer says that the series was never applied, which the CI cannot know. It lists the patches that patchwork still has as new. This also covers a series that was applied partly, as in bluez/bluez#2926 (2 of 4 patches).
- The third commit adds unit tests for `cleanup_pr.py` with fake GitHub, Patchwork and email objects. Drop it if you don't want tests in this repository.

Pull requests opened by people are handled as before.

Besides the unit tests, I ran the whole action in the CI image (`cleanup`, then `patchwork`, as in bluez/bluez's `sync.yml`) against local stand-ins for the GitHub API, Patchwork and the SMTP server. The data is the 24 series that got this mail between 2026-12-03 and 2026-12-12, each patch in the state it had at that time:

- unmodified, the action sends the same 24 mails as it did;
- with these commits there is no mail for #2935, which `sync_patchwork.py` then closes; the other 23 mails go to the same recipients in the same threads and list the patches that were new, for #2926 its patches 3 and 4;
- if Patchwork returns an error for a series or for one of its patches, that pull request is left for the next run and the others are handled as usual.

It was not run on GitHub itself. I can share the replay setup.
