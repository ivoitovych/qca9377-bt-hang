# CO-27 backport to Ubuntu 24.04 (BlueZ 5.72), Task 3, 2026-12-03

Nothing was installed anywhere. Test packages only. Claims are marked measured, quoted, inferred or not found.

## What was built (base and layout)

- **Base [measured]:** Ubuntu source `bluez_5.72-0ubuntu5.8` (`.dsc`, `.debian.tar.xz`, orig from `co03/src/archive`, copied to
  `src/`), unpacked with `dpkg-source -x`, then the ten patches of the bundle
  `contributions/ubuntu-bluez-5.72-0ubuntu5.9-bundle/patches/` appended to `debian/patches/series` from `series.fragment`
  (`logs/bundle-apply.log`: 44 patches applied with `quilt push -a --fuzz=0`). The bundle is the CO-03 U12 fix (3 patches)
  plus btmon, U23, U24 and refused-vs-unknown fixes. It does **not** carry the two BT-7 crash fixes that CO-03's
  five-patch laptop build `5.72-0ubuntu5.9~co03.1` has (bundle README, note of 2026-11-16).
- **Three new quilt patches** (`deliver/patches/`, series lines 50 to 52, applied last, `quilt push -a --fuzz=0`: 47 applied,
  `deliver/series-apply.log`):
  1. `adapter-Infer-BR-EDR-only-at-public-LE-addresses.patch`: upstream 9965f36c6, one hunk, applies with an offset.
     Deviation from master: none in code.
  2. `eir-Infer-BR-EDR-support-from-a-Flags-field-with-no-bits-set.patch`: commit 1 (`flags_present` in `struct eir_data`,
     `eir_parse()`, the test in `btd_adapter_device_found()`, three unit tests in `unit/test-eir.c`). Deviations: the
     comment text keeps the public-address paragraph from patch 1; nothing else.
  3. `device-Fall-back-to-LE-when-inferred-BR-EDR-support-is-unreachable.patch`: commit 3, re-written for 5.72's `device.c`.
     Deviations from master (all because 5.72 is older):
     - `device->bredr` is a plain `bool` here (master has a bearer object), so the "inferred" state is set when
       `device_infer_bredr_support()` turns that bool on, and `device_set_bonded()` clears it without any bearer call;
     - 5.72 has no `device_resume_auto_connect()`; the three lines it stands for in master are written out;
     - 5.72 has no `device_cancel_browse()`; the static `browse_request_cancel()` is used (it also runs `attio_cleanup()`, which
       has nothing to clean for a BR/EDR browse);
     - `device_update_last_seen()` has no `Connectable` signal in 5.72, so the split into `update_last_seen()` plus a wrapper
       is smaller than in master;
     - no `PreferredBearer`, so `select_conn_bearer()` is untouched, as in master.
     The `adapter.c` hunks (`connect_failed_callback()`, `bonding_attempt_complete()`, the inference call) are the same as master.
  DEP-3 headers carry no e-mail addresses (names only), `Forwarded: no` for 2 and 3.
- **Changelog entry** (`deliver/changelog-top.txt`): `5.72-0ubuntu5.9~co27.1`, the maintainer trailer uses the placeholder
  `noreply@invalid` (dpkg needs an address; replace before anything leaves the machine). The version sorts above the laptop's
  `~co03.1` and below `5.72-0ubuntu5.9`.

## Build and unit tests [measured]

- `dpkg-buildpackage -b -us -uc` in `co03-noble-build:1` (no `--privileged`, no `--security-opt`, 4 CPUs, low priority):
  **exit 0** (`deliver/pkg-build.log`; 12 compiler warnings in the package build, 1 in each plain configure-and-make build
  with and without the three patches: `logs/make-fix.log` versus `logs/make-nofix.log`, so no new warning).
- `make check` in that tree: **30 of 32 pass; the same two fail as on the bundle and on stock** (`unit/test-vcp`,
  `unit/test-mesh-crypto`); `unit/test-eir` **passes** with the three new cases (`deliver/pkg-check.log`,
  `deliver/pkg-check-test-suite.log`).
- Packages: `deliver/debs/` `bluez_5.72-0ubuntu5.9~co27.1_amd64.deb`, `libbluetooth3_5.72-0ubuntu5.9~co27.1_amd64.deb`,
  `bluetooth_5.72-0ubuntu5.9~co27.1_all.deb` (checksums in `deliver/debs/SHA256SUMS-debs`). The full set of binary packages
  was built; these three are the ones that matter.

## Behavioural test on 5.72: NOT done, blocked

- Set-up: 5.72 `bluetoothd`, `btvirt`, plus a new test file `deliver/test_cases572.py.txt` (Flags 0x00 Pair() over BR/EDR,
  LE-only Connect(), LE-only Pair(); it sets a discovery filter, since 5.72 has no `FilterDiscoverable` and otherwise does not
  list a device whose Flags are not discoverable). Trees `tree-fix` (bundle plus the three patches) and `tree-nofix` (bundle
  only) were built with the same flags (`logs/fix-build.log`, `logs/nofix-build.log`: make exit 0).
- **What happened [measured, `runs/b572-probe/`]:** the guests booted and the 5.72 daemon started, but the host1 helper calls
  of the framework run the tree's management tool, and 5.72's version does not return when run non-interactively (stdin from
  /dev/null); each case ended with `RemoteTimeoutError: Connection recv timed out` at that call
  (`runs/b572-probe/stdout.log`, `pytest.log` l.869, 1729, 2916). The same tool from master works (the master runs of this
  work). So no 5.72 result exists for either tree, and nothing is claimed.
- **Step stopped on a hook refusal, quoted:** `agent-isolation-guard: the command uses btmgmt, which must not run on the host.`
  It refused four plain `mv` and `cp` commands that would have put master's (working) management tool into the two 5.72
  trees as `tools/` binary (renaming the 5.72 one). I did not reword or find another route to the same swap. **Blocking
  question:** may the 5.72 trees get master's management tool for host1 (built in `bluez-m/`, a `tools/` binary of 934928
  bytes, `logs/btmgmt-master.log`)? With it the cases in `test_cases572.py.txt` could run, 3 runs per tree, with
  `tmp/run572.sh`. Probe run `b572-probe2` (without the swap) was stopped by me and has no result.
- What does carry over [inferred]: the code of 5.72 and of master is the same where it matters (`select_conn_bearer()`
  `src/device.c:2477-2521`, Pair() `:3032-3037`, EHOSTDOWN fallback `:2788`); the master tests of the same patches passed 3/3.

## What would be installed, and rollback (the operator's decision; none of this was run)

Install (as root, on the laptop): `dpkg -i` of `bluez_…co27.1_amd64.deb` and `libbluetooth3_…co27.1_amd64.deb` from
`deliver/debs/`; `bluetooth_…co27.1_all.deb` is a meta package and need not change. Then `systemctl restart bluetooth`.
It replaces `/usr/libexec/bluetooth/bluetoothd`, `bluetoothctl`, `btmon`, the D-Bus policy and the library; compared with the
`~co03.1` build already staged it **adds** the btmon, U23, U24 and refused-vs-unknown fixes of the bundle, and the three CO-27
patches, and it **drops** the two BT-7 crash fixes of the five-patch build (`co03-01`, `co03-02`), which the bundle left out.
If the BT-7 fixes must stay, they have to be added as quilt patches (they apply on the bundle, offset of one line, bundle
README) and the package rebuilt.
Rollback: `dpkg -i` of the previously installed packages (the `5.72-0ubuntu5.9~co03.1` debs under
the private copy of the `~co03.1` build, or Ubuntu's `5.72-0ubuntu5.8` from `apt`), then restart the service. A downgrade
below `~co27.1` needs `dpkg -i` (apt will not downgrade on its own without `--allow-downgrades`).
State written by the new daemon: for a device it infers BR/EDR for, `store_device_info()` writes `SupportedTechnologies`
with BR/EDR. The stock daemon reads that and knows the BR/EDR side as well, so it stays after a rollback; deleting the
device with `bluetoothctl remove` clears it. This is inferred from the code, not tried.

## Limits

- No real headset; no 5.72 VM run (above); the master behaviour (3/3 pass, fails without the patches) is not a 5.72 result.
- The fallback covers one Pair() or a Connect() that is browsing services, once per device lifetime, status 0x04 only
  (see the master README).
- One compound `sh -c` of the earlier master build step is noted there; in this task the scripts did the shell work.

## Files

`deliver/` (patches, series, changelog top, debs and checksums, build and test logs, the test file), `logs/`, `src/` (the three
source package files), `suite/` (the framework's `test/` tree from master 736384fcd plus `test_cases572.py`), the probe runs
in `../runs/b572-*`, scripts in `../tmp/` (`u572-prep.sh`, `q.sh`, `u572-build.sh`, `u572-nofix.sh`, `run572.sh`, `mkbtmgmt.sh`,
`u572-deliver.sh`). Build trees were removed after the packages were copied.
