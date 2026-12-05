# CO-44: data for the `Cc: stable` decision (2026-12-05)

The research request that uses these files is `reviews/2026-12-05T0300Z-co44-complete-record-and-stable-research.md`
(Part B). Everything here is read-only analysis of public git history and lore's mail archives.

| file | what |
|---|---|
| `bt-fixes-v7.1..v7.3.tsv` | Every non-merge Bluetooth commit of mainline 7.2 and 7.3 (304). Columns: stable tag, `Fixes:` targets, author, committer, and for 6.18, 6.12, 6.6 and 6.1 whether the bug is in the branch and which stable commit backported it (with GKH/SL sign-off). Made by `scripts/sample.py`. |
| `bt-fixes-summary.txt` | `sample.py`'s printed summary: 245 of 246 tagged fixes reached their affected branches, against 247 of 280 with `Fixes:` only. |
| `bt-failed-stable2.tsv` | The 48 Bluetooth FAILED-to-apply mails on the stable list (lore `stable/2`, 2026-10-24 to 12-05), each with its replies, later backport mails, the stable team's review-series mail, and the mainline commit's tag and `Fixes:`. Made by `scripts/failed.py`. |
| `bt-failed-summary.txt` | `failed.py`'s printed summary, per patch and branch. |
| `apply-on-queue-v6.6.163.txt`, `apply-on-queue-v6.1.193.txt` | CO-44 applied to `net/bluetooth/mgmt.c` of 6.6.163 and 6.1.193, before and after the RFKILLED backport and its prerequisite as queued on the stable list on 2026-12-04. It applies in both cases (offset 2 lines). Made by `scripts/apply-on-queue.sh`. |

**Trees:**
- `cache/linux`: shallow before v7.0. The stable branches' own histories are complete back to their base releases.
- `cache/lore-stable-2.git`: fetched 2026-12-05.

**A correction made on the way:** `failed.py`'s first run matched mainline commits by a `--grep` that also hit merge
commits, whose messages list titles. So it reported "no tag" for patches that have one. The lookup now excludes merges
and requires the subject itself to match. Only the corrected output is kept here.
