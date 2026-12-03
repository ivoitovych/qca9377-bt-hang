# CO-43 series of 2026-12-03: two patches, after upstream took the leak fix

**Why this exists.** The three-patch series of 2026-11-23 (`../series-20261123/`) began with our leak fix for
deferred TX URBs. Another author's fix for the same leak, Bilal Yazıcıoğlu's "Bluetooth: btusb: free skb and setup
packet of deferred TX URBs" (`0aed540213bb`, 2026-11-30), is now in bluetooth-next and bluetooth master. It adds
`btusb_free_deferred()` and frees at the same four places. So:
- our 1/3 is dropped;
- 2/3 ("Anchor a deferred URB under txlock", the old E) is unchanged;
- 3/3 is rebased onto `btusb_free_deferred()` (it used our helper) and becomes 2/2.

**Base:** bluetooth-next `738af1958d2e7205008ca818352199ae8e454509` (2026-12-02).

**Files:**
- `0001-…Anchor-a-deferred-URB-under-txlock.patch`: unchanged from 2/3 of 11-23, same patch-id.
- `0002-…Drop-deferred-URBs-under-txlock-on-a.patch`: the rebased 3/3. Our helper becomes `btusb_free_deferred()`, and
  the message adds that the free may now run with interrupts disabled, as it already does at the end of
  `play_deferred()`.
- `0000-cover-letter-DRAFT.txt`: a draft. Still to do: the line count and diffstat placeholders and the test notes below `---` of patch 2.
  ("Four CPUs" in the draft is right.)
- `evidence-qemu-20261203/`: the specs and summaries of the three test kernels.

**Is upstream's `kfree_skb()` in `btusb_free_deferred()` safe?** Yes, by reading (bluetooth-next `738af1958d2e`):
- the three call sites are process context or under `spin_lock_irq` (interrupts off, not hardirq);
- `skb_release_head_state()` warns only in hardirq and only with a destructor;
- `hci_send_frame()` orphans the skb before the driver sees it;
- btusb's own TX completions already use `kfree_skb()`.

Our old `dev_kfree_skb_any()` would only defer the free to a softirq. No defect.

**Checks (2026-12-03):**
- checkpatch `--strict` in the project's container image: only "Missing Signed-off-by";
- `btusb_main.o` at W=1 on tip + both patches: no warning.

**QEMU** (the 11-23 harness: an emulated `13d3:3503` over usbip, the real btusb, kmemleak, KASAN and lockdep,
debug-only fault injection; 3 runs per case, 4 CPUs per guest. Corrected 2026-12-03: an earlier line said 3; the
guest logs say "Brought up 1 node, 4 CPUs", because the requested 3 was not passed through to the wrapper):

| case | tip | tip + 1 | tip + 1 + 2 |
|---|---|---|---|
| `bt24`, failed resume with a second sender | anchor NOT empty ×3 (FAIL) | NOT empty ×3 | **empty ×3 (PASS)** |
| `bt23`, the widened window | FAIL ×3 | PASS ×3 | PASS ×3 |
| multi-URB discard (a command plus 2 ACL) | PASS ×3, 0 leaked objects | same | same |
| dead device, then close | 0 leaked ×3 | same | same |
| `inject1` | scenario_ok=False ×3 | same | same (as on 11-23 for every kernel, base included) |

- **Checked on copy:** the `bt24` and `bt23` verdict lines in the three summaries are as above.
- **`bt23`'s verdict line** also prints `class_write_0x0c24_sent_at_the_next_resume=False` on both the failing and the
  passing side. So that field alone is not the verdict: the harness's own criterion decides PASS/FAIL. Per the run's
  report, on the tip the command is parked and times out (0x05 after about 2.0 s, "Resetting usb device"); with
  patch 1 it is sent at that resume (0x00 after 0.4 s). That is quoted from the run's report, not re-read from the
  raw logs here.
- **No leaks on the tip:** every leak case is 0, now that `0aed540213bb` is in.
- **Not re-run:** the stress run and the other 11-23 cases.
- **Raw logs** are kept privately with their SHA256SUMS.

**Still to do before a send:** the cover, the patch-2 notes, the operator's `Cc: stable` call, his Signed-off-by, and
a dry run.
