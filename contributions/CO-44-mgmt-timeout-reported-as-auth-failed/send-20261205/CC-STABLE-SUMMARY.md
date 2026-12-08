# CO-44: `Cc: stable` or not — one page for the operator's decision (2026-12-08)

The evidence is in `reviews/2026-12-05T0300Z-co44-complete-record-and-stable-research.md`, Part B, with data in
`../stable-research-20261205/`. This page condenses it. **The decision is the operator's.**

## The facts that matter

- **The patch:**
  - one line;
  - `Fixes: 161510ccf91c` (v5.17), so it affects 7.3, 6.18, 6.12, 6.6 and 6.1, and the stable tools can derive
    them;
  - applies to all five with 1-2 lines of offset;
  - its case fails then passes on all five, and on bluetooth-next `37d36a7c` (2026-12-08).
- **What users see:** the MGMT status changes from 0x05 (Authentication Failed) to 0x08 (Timeout) for a command that
  timed out. In bluetoothd only the logged error text changes; nothing branches on 0x05 for a timeout.
- **The closest precedent** is `7eac80614300` "Return RFKILLED for Set Powered on a blocked controller": the same
  function, a user-visible status change (one bluetoothd does branch on), `Fixes:` and no tag. It reached all five
  stable branches anyway, by the stable team's own selection, with its prerequisite pulled in as `Stable-dep-of`.
- **What happens in practice** (Bluetooth commits merged for 7.2 and 7.3; 12-05 research):
  - tagged fixes reached their affected branches 245 times out of 246;
  - fixes with only `Fixes:` reached them 247 times out of 280 (about 88 %; about 80 % on 6.6 and 6.1);
  - one comparable MGMT status fix with only `Fixes:` (`c1cec2bbbeb5`) reached none.
- **The cost of a tag:** a FAILED mail to the author when a tagged patch does not apply to a stable tree (48 such
  mails for 11 Bluetooth patches since 10-24, most settled within days). CO-44 applies everywhere, so that cost is
  unlikely.
- **Our own precedent:** `86ef0f58bdec` (ours, with the tag) changed a user-visible MGMT status (0x00 → 0x0f) and
  went to the stable lines without trouble.

## The choices

| | what | for | against |
|---|---|---|---|
| (a) | the tag ourselves: `Cc: stable@vger.kernel.org` (versions derived from `Fixes:`) | the documented "strongly preferred" route; near-certain backport; applies everywhere, so no FAILED mail is expected | the reviewers split (12-04: one for, four "leave it to the maintainer") |
| (b) | no tag; the maintainer may add it | the maintainer's call; 4 of 5 reviewers on 12-04 | he may not; then it is (c) |
| (c) | no tag; rely on automatic selection | worked for the closest precedent | about 1 in 8 such fixes is missed (1 in 5 on 6.6 and 6.1); one comparable status fix reached no branch |
| (d) | no tag now; ask the stable list after merge | full control | more mail later; it is the route the rules rank last |

## Recommendation (mine, for the operator to accept or not)

**(a), a plain `Cc: stable@vger.kernel.org`.**
- The fix is one line, tested on every affected line, and applies everywhere, so the tag costs almost nothing.
- Without it, the record shows a real chance that 6.6 or 6.1 is missed.
- The user-visible change is a corrected error text, of the same kind as our own `86ef0f58bdec`, which went through
  with the tag.

If the operator prefers the reviewers' majority, (b) is reasonable. The tag can still be added by the maintainer.
