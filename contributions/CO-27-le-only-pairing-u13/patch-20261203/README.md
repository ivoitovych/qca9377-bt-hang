# CO-27 on BlueZ master `736384fcd` (2026-12-03): BR/EDR support from a Flags field of 0x00, with an LE fallback

**For U32** (the Shure AONIC 50 advertises over LE with Flags `0x00` under its public BR/EDR address). Not sent. The
full work notes are in `WORK-README.md`.

## The problem in BlueZ (code reading on master)

`eir_data.flags` is a plain integer, so a Flags field of 0x00 that is present looks the same as an absent one
(`src/eir.c:275-278`). The only place that infers BR/EDR support from advertising requires a non-zero value
(`src/adapter.c:7834-7839`). That came from `61d41af30` (2014), so that LE-only devices are not marked BR/EDR from a
scan response without Flags.

So the device is known on LE only, and `Pair()` uses LE (`src/device.c:3453-3459`). This is U32's mechanism (a).

The other mechanism (b) is separate and untouched: when both bearers are known, `select_conn_bearer()` picks the one
heard last.

## The commits (no Signed-off-by; BlueZ takes none)

1. **`adapter: Infer BR/EDR support from a Flags field with no bits set`:**
   - a `flags_present` field in `eir_data`, tested instead of a non-zero value;
   - public addresses only, as now;
   - the "BR/EDR Not Supported" bit still denies it;
   - reports with no Flags field infer nothing;
   - unit tests in `unit/test-eir.c`.
2. **`test-functional: Add tests for BR/EDR support from advertising Flags`:** Flags 0x00, 0x18, 0x06 and absent, and
   `Pair()` on a device that advertises 0x00 goes over BR/EDR.
3. **`device: Fall back to LE when inferred BR/EDR support is unreachable`:**
   - commit 1 alone makes a truly LE-only device that advertises Flags 0x00 from a public address page BR/EDR and
     fail: `Connect()` gets no reply, and `Pair()` gets Page Timeout. This was measured;
   - a device whose BR/EDR support was only inferred now falls back to LE once, on a page timeout (status 0x04);
   - the inference is cleared by any real BR/EDR evidence: inquiry, EIR, a connection or a bond.
4. **`test-functional: Add tests for LE-only devices that advertise Flags 0x00`.**

`5.72-port-0001-…diff` is a hand port of commit 1 to Ubuntu 24.04's 5.72. It builds and its unit tests pass. 5.72
has no public-address restriction, so `9965f36c6` must come first. Commit 3 is not ported.

## Measured (QEMU guest pairs on emulated controllers, 3 runs a side)

| | base | commits 1+2 | commits 1–4 |
|---|---|---|---|
| Flags 0x00 to BR/EDR, and `Pair()` over BR/EDR (commit 2's tests) | fail 3/3 | pass 3/3 | pass |
| LE-only device with Flags 0x00: `Connect()` and `Pair()` (commit 4's tests) | pass 3/3 | **fail 3/3** | pass 3/3 |
| 25 tests (bearer, agent, bluetoothctl, btmgmt, adv_monitor) | 4 fail | 4 fail | 2 fail |

- **The two failures left with the full fix** are `le_conn_params` and `le_conn_update`. They are timeouts already
  present on base, unrelated.
- `make check` passes 37/37, and checkpatch is clean on all four.
- **Checked on copy:** the `v6-*` and `setv6-*` pytest summaries agree with this table.

## The BlueZ list bot's checks, locally (2026-12-03, base `736384fcd` vs base plus the four commits)

| check | base | patched |
|---|---|---|
| BuildEll, BluezMake, MakeDistcheck, CheckSmatch | pass | pass |
| MakeCheck | 43/43 | 43/43 |
| GitLint | — | pass |
| CheckPatch | — | **one warning:** an 81-column comment in commit 3, fixed in `after-bot-ci/` |
| TestFunctional | 4 failed | 4 failed |

- **TestFunctional:**
  - the same three fail on both sides (`le_conn_params`, `le_conn_update`, `test_hog`);
  - the fourth is a BASS transport-acquire case on each side, in code the patches do not touch (read as flaky, not
    rerun);
  - the seven new cases pass.
- **Not run:** CheckValgrind, bluezmakeextell, IncrementalBuild and ScanBuild.
- black passes on both trees.
- **`after-bot-ci/` is the series to use.** Commit 3's comment is shortened; commits 3 and 4 get new hashes, and
  CheckPatch and GitLint pass on it.

## Limits

- The fallback covers `Pair()` and a service-browsing `Connect()`, on status 0x04 only. It does not cover
  `ConnectProfile()` or `Bearer.BREDR1.Connect()`.
- A dual-mode device that misses one page is treated as LE until BR/EDR evidence arrives.
- **Not tested:** a real headset, the 5.72 port of commit 3, and the BlueZ CI bot.
- The Flags semantics are quoted from memory of the Core Specification (Vol 3 Part C 13.1, CSS Part A 1.3). Check
  them before any mail cites them.

Provenance (2026-12-22): the four patches in this directory are byte-identical to the final series of the 2026-12-03 work (local commits `48ae45d14`, `7009b150e`, `06f3dc540`, `857f8c0bc` on BlueZ master `736384fcdc45`) except for the author line, which that work kept as a placeholder. `WORK-README.md` is that work's README. An earlier first series (two commits) and an intermediate set (four commits before the final test order) are superseded and not kept here. `after-bot-ci/` is the series to use.
