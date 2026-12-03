# CO-27 for Ubuntu 24.04's BlueZ 5.72: three quilt patches (2026-12-03)

Built on the Ubuntu bundle tree (`bluez_5.72-0ubuntu5.8` plus `../../ubuntu-bluez-5.72-0ubuntu5.9-bundle/`'s ten
patches), as series lines 50–52. All 47 patches apply with `--fuzz=0`.

**The patches:**
1. `adapter-Infer-BR-EDR-only-at-public-LE-addresses.patch`: upstream `9965f36c6`, needed first, because 5.72 has no
   public-address restriction.
2. `eir-Infer-BR-EDR-support-from-a-Flags-field-with-no-bits-set.patch`: commit 1 of `../patch-20261203/`, with its
   unit tests.
3. `device-Fall-back-to-LE-when-inferred-BR-EDR-support-is-unreachable.patch`: commit 3, rewritten for 5.72's
   `device.c`. The deviations are listed in `WORK-README.md`.

**Measured:**
- `dpkg-buildpackage -b` in the project's noble build container exits 0.
- `make check` gives 30 of 32, with the same two failures as stock and the bundle (`test-vcp`, `test-mesh-crypto`).
  `test-eir` passes with the new cases.
- No new compiler warning.

**Not measured:**
- **No behaviour on 5.72.** In the QEMU guest pair, 5.72's management tool does not return when run
  non-interactively. Swapping in master's tool was refused by the safety hook, and that refusal stands: the hook
  guards the laptop's Bluetooth.
- The fallback (patch 3) is tested only on master (`../patch-20261203/`).

**Install: the operator's decision. Read this first.**
- The packages are kept privately: `~co27.1`, with a placeholder changelog address to replace.
- ~~They are built on the bundle, so they lack the two BT-7 crash fixes that the staged `~co03.1` build (the laptop's
  current daemon) carries.~~
- **Superseded the same morning by `~co27.2` (`v2-co27.2/`):** 49 patches, a superset of `~co03.1`:
  - the 34 Ubuntu patches;
  - the bundle's ten;
  - the two BT-7 fixes (`co03-01`, `co03-02`), unchanged in code;
  - the three CO-27 patches.

  All apply with `--fuzz=0`. `make check` gives 30 of 32 (the same two as stock), and the warning count is
  unchanged.
- `v2-co27.2/series-vs-co03.1.txt` shows that nothing of `~co03.1` is dropped. Its `co03-03` to `co03-05` are present
  as the bundle's equivalents, with identical added and removed lines.
- Rollback is a `dpkg -i` of the previous packages, then a service restart. A device whose BR/EDR support was
  inferred keeps it in its stored settings after a rollback, until it is removed (by code reading).
