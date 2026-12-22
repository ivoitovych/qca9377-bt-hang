# Files of this record, state of 2026-12-22

`SHA256SUMS` lists what the test run produced. Until 2026-12-22 this folder lacked 24 of the listed files; they
were still in the work area of the run. Added on 2026-12-22, unchanged, from there: most logs of the superseded
runs (`logs-run1-superseded/`, `logs-run2-superseded/`, `logs-run3-superseded/`), `lp-published-hwe70.json` and
`progress.log` (the later version of the file; its line in `SHA256SUMS` was updated).

Still not here, and why:

- `logs-run1-superseded/dbg-grub.log`: it begins with a script listing, which this repository's checks take for a
  script. It is kept in the work-area archive of 2026-12-21 and in the private export of 2026-12-22.
- `linux-hwe-7.0_7.0.0-43.43~24.04.1.diff.gz` (6 MB): Ubuntu's source diff, to be had from the Ubuntu archive.
- `logs/patch-id.log` names the path of the work area as it was at the time; the area is archived.
- `logs-run2-superseded/dbg-grub.log`, `logs-run3-superseded/s2-install-42-nonet.log`, `logs-run3-superseded/s4-noheaders.log`, `logs-run3-superseded/s5-patch-fails.log`, `logs/s2-install-42-nonet.log`, `logs/s4-noheaders.log`, `logs/s5-patch-fails.log`, `logs/s9-rollback.log`: these logs print a test fixture's placeholder
  identifier in a form this repository's publish scan refuses. They are kept in the work-area archive of
  2026-12-21 and in the private export of 2026-12-22.
