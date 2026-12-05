# CO-46: three files from the 2026-11-16 packaging build

These come from `packaging/noble-lp-NNNNNNN/` on branch `research/journalctl-file-scaling` (commit `c6a69214922b`),
copied to `main` on 2026-12-05 byte for byte. The other seven files of that folder are already here, identical, under
`../patches/`.

| file | what |
|---|---|
| `systemd_255.4-1ubuntu8.20.dsc` | the source package description of the test build 8.20 |
| `debdiff-255.4-1ubuntu8.19-to-8.20.stderr.txt` | debdiff's error output when the debdiff in `../patches/` was made |
| `0001-d-p-lpNNNNNNN-cherry-pick-two-upstream-fixes-for-jou.patch` | the packaging-branch change as a format-patch, from the first export. `../patches/ubuntu-noble-branch-commit.patch` is the later export of the same change |

`lpNNNNNNN` is a placeholder for the Launchpad bug number, which does not exist yet.
