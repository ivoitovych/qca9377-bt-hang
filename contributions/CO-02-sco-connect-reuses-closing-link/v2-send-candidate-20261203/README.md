# CO-02 v2: the send candidate (2026-12-03), nothing sent

Built on bluetooth-next `738af1958d2e` and BlueZ master `736384fcdc45`. The measurements behind every number in the
cover are in `../v2-readiness-20261203/`.

## Files

- **`kernel-variant-a/`:** `[PATCH v2 0/2]` cover plus 1/2 and 2/2, with a plain `Cc: stable@vger.kernel.org` on 2/2.
  The body says 2/2 depends on 1/2 and must not be backported without it.
- **`kernel-variant-b/`:** the same with `Cc: stable@vger.kernel.org # 6.13.x`.
- **The stable rules** (`Documentation/process/stable-kernel-rules.rst`, lines 100–122 at the tip): a prerequisite in
  the same series that is itself marked for stable need not be listed, and the version tag is optional when `Fixes:`
  lets the stable team derive it. 2/2 carries `Fixes: e6720779ae61` (in v6.13).
- **Checks:** both variants pass the bot's gitlint, and checkpatch `--strict` shows only the missing Signed-off-by.
  The old 124-column trailer failed gitlint B1.
- **The cover** (`msg/cover-v2.txt`):
  - today's base, with sco-tester 31 → 33 of 33 on v2's own test, l2cap-tester 152/152, mgmt-tester 529 and
    iso-tester 213 (in two of three runs);
  - "supersedes the three-patch series of 2026-10-27", with a change log (the fold of 2 and 3, and the non-sleeping
    refusal);
  - the `f99caa0d2467` interaction in two sentences: v1's patch 3 can deadlock without it; v2 does not wait.
- **`bluez/0001-tools-sco-tester-Add-SCO-reconnect-tests.patch`:** `[PATCH BlueZ v2]`, the 3-case test (the two
  "Other Voice" cases wait for the mismatch patch).
  - Its notes hold the placeholder `KERNEL-V2-LINK`.
  - The bot's BlueZ checks pass on a test copy (CheckPatch, GitLint, builds, IncrementalBuild, ScanBuild).
  - CheckSmatch's header note is the same on base.
  - TestFunctional and the unit checks were not run.
- **`early-park-note.txt`:** four sentences on the one interleaving where v2 refuses a connect that v1 allowed. Not in
  the cover.

## Left for the operator

1. His Signed-off-by on the three mails.
2. Variant (a) or (b).
3. Fill in `KERNEL-V2-LINK` once the kernel mail is on lore.
4. Whether the early-park note goes into the cover.
5. Re-read the cover's mgmt and iso remarks.
6. The send commands and a dry run to himself.
7. The pre-send check against the tips on the day (upstream-practice T-2).

This is a candidate, not a reviewed package: by the operator's rule of 11-27, CO-02 v2's focused review round comes
after CO-44's.
