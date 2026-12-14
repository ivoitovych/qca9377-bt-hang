**Pull request A. Title:** cleanup_pr: don't tell submitters that an applied series was never applied

**Body:**

On 2026-12-12 at 08:23 UTC the CI closed bluez/bluez#2935 and mailed:

> This series was picked up by the CI more than 2 weeks ago and the pull
> request created for it is still open, which means the series was never
> applied to the tree.

Patchwork had reported that patch as applied on 2026-12-11 at 16:40 UTC (`766f9ec42a39`).

`cleanup_pr.py` only checks the age of a pull request created from a patchwork series. `sync_patchwork.py` closes the pull request of a series that has no new patch, without a mail, but it runs after the cleanup. Here the [Sync run before the mail](https://github.com/bluez/bluez/actions/runs/48825494483) started at 16:29 UTC on 2026-12-11, eleven minutes before patchwork's report, and the [next one](https://github.com/bluez/bluez/actions/runs/48951866457) nearly 16 hours later. The pull request crossed the age limit in between, so the cleanup handled it first.

**The first commit** reads the state of the patches, with the condition `sync_patchwork.py` uses (new and not archived).
- If no patch meets it, no mail is sent and the pull request is left to the cleanup of `sync_patchwork.py`, which closes it and deletes its branch when that cleanup runs (see the limit below).
- If the series or a patch cannot be read, or the answer is not what patchwork sends for them or is about another series or patch, the cleanup step leaves the pull request alone and goes on. That is logged as an error and does not fail the step, so that the patchwork step after it still runs.
- This changes one existing case: a series that could not be read had its pull request closed without a mail.

**The second commit** changes the mail. It no longer says that the series was never applied, which the CI cannot know: a patch that patchwork has as new can be in the tree.
- bluez/bluez#2926 is v4 of a series whose four changes are in bluez.git in commits dated 2026-11-25. Patchwork matched the commits to v3 and reported "no matching commit" for v4's patches 3 and 4, where a comment is laid out differently. They stayed new, and the mail of 2026-12-11 said the series was never applied.
- It happened repeatedly in the ten days I looked at. Of the 24 such mails on the list from 2026-12-03 to 12-12, at least seven were about series whose changes, in whole or in part, were public in bluez.git before the mail: bluez/bluez#2935, bluez/bluez#2926, bluez/bluez#2851, bluez/bluez#2856 and bluez/bluez#2872 in full, six of the seven patches of bluez/bluez#2930, and bluez/bluez#2925 with one line different (`strcmp` in the patch, `strcasecmp` in the commit). Only bluez/bluez#2935 had no patch listed as new, so the state check alone would have stopped one of the seven.

When an email configuration is present, the whole mail is composed before the pull request is closed and sent only after it. If it cannot be composed from what patchwork sent, the pull request is left alone in that run instead of being closed without its mail. For bluez/bluez#2926 the mail would read:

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

**An existing limit of the sync, with a changed outcome here.** `sync_patchwork.py` does not get to its cleanup when no patch at all is new in the project: `get_series_by_state()` returns a name that is not assigned, and `main()` returns before `cleanup_pullrequest()`. In that case the pull request of an applied series now stays open until some patch is new, where before it was closed with the false mail. I reproduced it. The fix for that path changes when pull requests are closed, so it is not in this pull request: I am opening it as a separate draft, "sync_patchwork: clean up the pull requests when no series is new".

**Why the two steps are not swapped instead.** The order is set in the workflows of the repositories that use this action, and swapping would not help the series whose patches stay new in patchwork.

<details>
<summary>Testing</summary>

Besides the unit tests, I ran the whole action in the CI image (`cleanup`, then `patchwork`, as in bluez/bluez's `sync.yml`) against local stand-ins for the GitHub API, Patchwork and the SMTP server, with no network. The data is the 24 series above. Each patch's state at the time of its mail is reconstructed from commit and repost dates, not recorded.

- Unmodified, the action closes the 24 pull requests and sends the 24 mails it really sent (compared after normalizing their `Created:` line, which the replay shifts).
- With these commits there is no mail for bluez/bluez#2935, which `sync_patchwork.py` then closes, deleting its branch. The other 23 mails go to the same recipients in the same threads and list the patches that count as new.
- With patchwork answering 502 for one series during the cleanup, that pull request was left open and the others were handled as usual; the next run without the error closed it with its mail. When the error lasted into the patchwork step, that step failed, as it does unmodified.
- With one series and its patches removed from patchwork (404), the cleanup left its pull request and `sync_patchwork.py` closed it.

It was not run on GitHub itself. I can share the replay setup.

</details>
