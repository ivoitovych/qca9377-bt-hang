**Pull request A. Title:** cleanup_pr: don't tell submitters that an applied series was never applied

**Body:**

On 2026-12-12 at 08:23 UTC the CI closed bluez/bluez#2935 and mailed:

> This series was picked up by the CI more than 2 weeks ago and the pull
> request created for it is still open, which means the series was never
> applied to the tree.

Patchwork had marked that patch accepted on 2026-12-11 at 16:40 UTC (`766f9ec42a39`).

`cleanup_pr.py` only checks the age of a pull request created from a patchwork series. `sync_patchwork.py` closes the pull request of a series that has no new patch, without a mail, but it runs after the cleanup. Here the Sync run before the mail started at 16:29 UTC on 2026-12-11, eleven minutes before patchwork changed the state. The next one started at 08:22 the next day: the workflow is scheduled every 5 minutes, but GitHub starts it far less often. The pull request crossed the age limit in between, so the cleanup handled it first.

**The first commit** reads the state of the patches, with the condition `sync_patchwork.py` uses (new and not archived).
- If no patch is pending, the pull request is left to `sync_patchwork.py`, which also deletes its branch. That covers a series that is applied, superseded, rejected, under review and so on.
- If the series or a patch cannot be read, or the answer is not what patchwork sends for them, nothing is done until the next run.
- This changes one existing case: a series that could not be read had its pull request closed without a mail.

**The second commit** changes the mail. It no longer says that the series was never applied, which the CI cannot know: a patch that patchwork has as new can be in the tree. In bluez/bluez#2926 (v4 of a series) all four changes were in bluez.git since 2026-11-25. Patchwork matched the commits to v3 and found "no matching commit" for v4's patches 3 and 4, where a comment is laid out differently, so they stay new. I compared the other mails of that kind from 2026-12-03 to 12-12 with bluez.git: of 24, seven were about changes that were already in the tree by commit date (#2935, #2926, and #2851, #2856, #2872, #2925 and six of the seven patches of #2930, applied from another version of their series). Patchwork had only #2935's patch as accepted; for the other six it still listed patches as new.

The mail now reads, for #2926:

```
This is an automated email and please do not reply to this email.

Dear Submitter,

This series was picked up by the CI more than 2 weeks ago and the pull
request created for it was still open.

   Series:       [BlueZ,v4,1/4] shared/bap: Remove broadcast sink PACs in bt_bap_remove_pac()
   Pull Request: https://github.com/bluez/bluez/pull/2926
   Created:      2026-11-25 22:47:39+00:00

When the CI checked, patchwork listed the following as new:

   [BlueZ,v4,3/4] bap: Don't leak the io of a PA sync that failed
   [BlueZ,v4,4/4] bap: Close a pending PA or BIG sync when a sink session ends

The pull request has been closed and the CI takes no further action on
this series.

If any of the above has not been applied and should still be considered,
it must be resent to the Linux Bluetooth mailing list
(linux-bluetooth@vger.kernel.org) so that the CI picks it up again.

---
Regards,
Linux Bluetooth
```

**The third commit** adds unit tests for `cleanup_pr.py` with fake GitHub, Patchwork and email objects (`python3 -m unittest discover -s tests`).

Pull requests opened by people are handled as before.

**A limit that this does not change.** `sync_patchwork.py` does not get to its cleanup when no patch at all is new in the project: `get_series_by_state()` returns a name that is not assigned, and `main()` returns before `cleanup_pullrequest()`. In that case the pull request of an applied series now stays open until some patch is new, where before it was closed with the false mail. That is a separate fix with a risk of its own, and I am sending it separately.

**Why the two steps are not swapped instead.** The order is set in the workflows of the repositories that use this action, and swapping would not help the series whose patches stay new in patchwork.

**Testing.** Besides the unit tests, I ran the whole action in the CI image (`cleanup`, then `patchwork`, as in bluez/bluez's `sync.yml`) against local stand-ins for the GitHub API, Patchwork and the SMTP server, with no network. The data is the 24 series above; each patch's state at the time of its mail is reconstructed from commit and repost dates, not recorded.
- Unmodified, the action closes the 24 pull requests and sends the 24 mails it really sent (compared after their `Created:` line, which the replay shifts).
- With these commits there is no mail for #2935, which `sync_patchwork.py` then closes, deleting its branch. The other 23 mails go to the same recipients in the same threads and list the patches that count as new.
- If patchwork returns 502 for a series during the cleanup, that pull request is left open and the others are handled as usual. The next run without the error closes it with its mail. If the error lasts into the patchwork step, that step fails, as it does today.
- If a series is gone from patchwork (404), the cleanup leaves its pull request and `sync_patchwork.py` closes it.

It was not run on GitHub itself. I can share the replay setup.
