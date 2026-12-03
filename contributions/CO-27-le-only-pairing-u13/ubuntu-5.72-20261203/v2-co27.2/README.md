# ~co27.2: the 5.72 packages as a superset of the laptop's ~co03.1 build (2026-12-03)

Nothing was installed. The 5.72 behaviour test stays "not done" (the coordinator confirmed the hook refusal stands; the
management tool is not swapped).

## Series (`deliver/series`, 49 patches; full comparison `deliver/series-vs-co03.1.txt`)

Ubuntu `5.72-0ubuntu5.8` (34 patches), then, in this order:

| # | patch | purpose versus ~co03.1 |
|---|---|---|
| 35-36 | bundle: two `monitor-*` patches | added: btmon abort fix |
| 37 | bundle: `adapter-clear-discovery_found-list-before-discovery_cleanup` | added: U24 exit use-after-free |
| 38-40 | bundle: three `media-*` patches | added: U23 exit use-after-free |
| 41-43 | bundle: `transport-Add-transport_a2dp_get_stream-helper`, `transport-don-t-disconnect-A2DP-if-canceling-Acquire-with-Release`, `a2dp-don-t-change-setup-sep-when-it-is-reconfiguring` | replace ~co03.1's `co03-03`, `co03-04`, `co03-05`; **code identical** (added and removed lines compared, 13/159/6 lines: `deliver/code-compare-co03-vs-bundle.txt`) |
| 44 | bundle: `a2dp-Fix-connection-error-message` | added: br-connection-refused instead of unknown |
| 45 | `co03-01-adapter-Fix-crash-on-short-start-discovery-reply` | BT-7 fix, same as ~co03.1 |
| 46 | `co03-02-a2dp-Fix-crash-on-NULL-stream-in-transport-cb` | BT-7 fix, same as ~co03.1 |
| 47 | `adapter-Infer-BR-EDR-only-at-public-LE-addresses` | added, CO-27 (upstream 9965f36c6) |
| 48 | `eir-Infer-BR-EDR-support-from-a-Flags-field-with-no-bits-set` | added, CO-27 (Flags 0x00 counts as BR/EDR-capable, unit tests) |
| 49 | `device-Fall-back-to-LE-when-inferred-BR-EDR-support-is-unreachable` | added, CO-27 (page timeout on inferred BR/EDR falls back to LE, once) |

The row numbers are by position among applied patches (34 Ubuntu patches first); `series-vs-co03.1.txt` is the script's
exact list. **Nothing of ~co03.1 is dropped** [measured by that script]: 36 patch names are in both series (the 34 Ubuntu patches
and `co03-01`, `co03-02`); the other three of ~co03.1 (`co03-03` to `co03-05`) are present as the bundle's identical-code
equivalents. The only change in the two BT-7 files is the header `Author:` line, from which the e-mail address was removed
(code unchanged).

## Applying [measured, `deliver/series-apply-full.log`]

`quilt push -a --fuzz=0`: all 49 apply, no fuzz, no rejects. Offsets reported:

| patch | hunk | offset |
|---|---|---|
| monitor-Fix-crash-due-to-negative-max_len | 1 | -8 |
| monitor-clamp-max_len-in-print_packet | 1 | -115 |
| adapter-clear-discovery_found-list-before-discovery_cleanup | 1 | +16 |
| a2dp-Fix-connection-error-message | 1 | -18 |
| co03-01 (BT-7, adapter) | 1 | none |
| co03-02 (BT-7, a2dp) | 1 | +1 |
| adapter-Infer-BR-EDR-only-at-public-LE-addresses | 1 | +6 |
| eir-Infer-BR-EDR-support-from-a-Flags-field-with-no-bits-set | 1, 2 | +6, +6 |
| device-Fall-back-to-LE-when-inferred-BR-EDR-support-is-unreachable | 1, 2, 3 (adapter.c) | +6, +6, +6 |

The +6 on the CO-27 patches is the six lines `co03-01` adds to `adapter.c` above them; the first four offsets are the
bundle's own, as before. The two BT-7 patches go in before the CO-27 patches, as asked.

## Build and check [measured]

Same container (`co03-noble-build:1`, no `--privileged`, no `--security-opt`, 4 CPUs, low priority):
- `dpkg-buildpackage -b -us -uc`: exit 0, 12 compiler warnings (the same count as `~co27.1`) (`deliver/pkg-build.log`).
- `make check`: 30 of 32 pass; the same two fail as on stock and the bundle (`test-vcp`, `test-mesh-crypto`); `unit/test-eir`
  passes with the three CO-27 cases (`deliver/pkg-check.log`, `deliver/pkg-check-test-suite.log`).
- Packages (stay in this area, `deliver/debs/`, `SHA256SUMS-debs`): `bluez`, `libbluetooth3`, `bluetooth` at
  `5.72-0ubuntu5.9~co27.2` (changelog top: `deliver/changelog-top.txt`, trailer placeholder `noreply@invalid`).
  The version sorts above `~co03.1` and `~co27.1`, below `5.72-0ubuntu5.9`.

## Install and rollback

As in `../README.md`, with `~co27.2` for `~co27.1`. Because the BT-7 fixes are back, the package is a superset of ~co03.1 and
the "drops BT-7" remark there no longer applies. Rollback: the private copy of the `~co03.1` debs.

## Limits

- No 5.72 behaviour test (the master tests of the three CO-27 patches passed 3/3 on master); BT-7 fixes were not exercised
  by any test, as in CO-03.
- The superset claim is about patch content: the code of the bundle's patches 41-43 equals ~co03.1's `co03-03` to `co03-05`
  line for line, but the two source trees were not diffed as a whole.
- Build trees were removed after the packages and logs were copied; `../README.md` has the earlier steps.
