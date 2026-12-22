# patterns_final.tsv, state of 2026-12-22

Until 2026-12-22 the copy here lacked five lines (system crash-handler units, 2026-10-12 to 2026-11-06) that
the version listed in `SHA256SUMS` had, so it failed its own checksum. The full version is now here, with one
change: the at-sign in those five unit names is written `%40`, because this repository's publish scan reads
`name@host`-like strings as addresses. `SHA256SUMS` has the hash of the file as stored; the hash of the
original with the at-signs is `c2962c105f2cbad477d4382c80d2e3766dcc1b299d1ef83a00f832483cbf565d`.
The four `perlink_sec.tsv` files that `SHA256SUMS` lists were added the same day, unchanged.
