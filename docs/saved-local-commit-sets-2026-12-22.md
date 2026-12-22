# What the saved local-commit patch sets of the old kernel and BlueZ work areas contain

Written 2026-12-22 from the patch files that eight old working copies of the kernel tree (and one of BlueZ) saved before they were cleaned up (`saved-before-cleanup/*/local-commits/*.patch`, in the work-area archive of 2026-12-21). The eight kernel copies hold the same history: each lists 181 patches authored by the owner and 152 by other authors (304 and 362 in the one copy that lists two ranges), which after removing repeats of the same author and subject leave 165 distinct kernel patches (about 37 of them the owner's, 117 other authors' Bluetooth patches and a few of other kinds), 39 distinct BlueZ patches and 6 project commits. Classification is from the author line and the subject only; no patch was applied or built for this note. "Ours" means authored by the owner; "upstream" means authored by someone else and applied locally as a base, backport source or comparison (the author names include Pauli Virtanen (22 patches), Cen Zhang (11), Zijun Hu (7), Chandrashekar Devegowda (7), Chris Lu (6), Luiz Augusto von Dentz (6), Kiran K (5)).

## Kernel patches by the owner (distinct subjects)

| group (subjects) | kind | belongs to |
|---|---|---|
| "MGMT: Fix use-after-free in mesh_send_sync()" | candidate fix (sent form) | CO-04 |
| "MGMT: Take hdev->lock in mesh_send_sync()", "Return the error when mesh_send_sync() cannot add its instance", "Stop mesh_send_sync() when it cannot add the instance" | candidate fixes | CO-05, CO-26 |
| "MGMT: Fix Read Advertising Features hiding instances" | candidate fix (sent form) | CO-38 |
| "Fix extended advertising duration overflow" (two forms: `Bluetooth:` and `hci_sync:` prefix) | candidate fix | CO-12 |
| "MGMT: Fix status of pending commands flushed on power off" | candidate fix | the power-off status fix (mesh v3 and the private branch `kernel/mgmt-flush-status`) |
| "MGMT: complete the mesh transmission that owned the instance / was on air", "finish a mesh transmission that ends while powered off", "hand mesh transmissions over under hdev->lock", "leave room for cnt events in the mesh done deadline", "note what the mesh done deadline does to Count", "remove the mesh advertising instance when done", "stop advertising when a mesh transmission is done" | parts of the mesh v3 series (five kernel patches plus follow-ups) | the split mesh work (CO-05, CO-06, CO-14), overtaken by the maintainer's own fix `1d7a52778858` (STATUS, 2026-11-23) |
| "hci_conn: don't reuse an aborting SCO connection", "hold a reused SCO connection for its caller", "refuse to reuse a SCO connection that is being aborted", "synchronize with SCO disconnect work before reuse", "take the caller's hold when a SCO connection is reused", "wait for a running SCO disconnect before reuse" | successive forms of the series (v1 to v7 and v2 alternatives) | CO-02 |
| "SCO: defer a connect until the link being aborted is gone" | RFC prototype | CO-30 |
| "Keep the air mode of SCO links that came up", "btusb: Pick the SCO alternate setting from the links that are up" | candidate fix (two patches) | CO-21 |
| "btusb: Log SCO data for a just closed link at debug level", "btusb: Report SCO receive failures by cause", "hci_core: Log SCO data after the last SCO link at debug level" | logging variants for real-hardware tests | CO-20 |
| "PROTOTYPE (not for submission): re-check abort_reason after taking the hold, waiting for a running hci_conn_timeout()" | experiment | CO-02 (the waiting variant, withdrawn: it sleeps under `hdev->lock`) |
| "scratch: park hci_conn_timeout for SCO after refcnt 0 (diagnostic, not for submission)", "scratch: park only once" | diagnostic kernel to widen the race window | CO-02 tests (the late-park and early-park runs) |
| "scratch: assert hdev->lock in the adv_instances mutators (gate I12 ...)", "... fail mesh adds on request", "scratch: delay in mesh_send_done_sync() ...", "scratch: hold hci_unregister_dev() before the sync queue is cleared", "scratch: widen the unregister window for the mesh tear-down entry" (three forms), "scratch: local equivalent of the posted mesh_tx cleanup fix" | diagnostic kernels: lock assertions, delay and fault injection, widened windows | CO-04, CO-05, CO-14 and the mesh state-machine research (gates) |
| "TEST ONLY: Revert 'Bluetooth: hci_event: fix simultaneous discovery stuck in FINDING'" | control kernel for a test | the simultaneous-discovery tester cases (BlueZ `mgmt-tester: Add simultaneous discovery stop tests`) |
| "compare: series v3 4/5 adapted to bluetooth-next without 1/5" | comparison tree | mesh v3 against another author's patch |
| "Ubuntu 7.0.0-42 Bluetooth sources on v7.0" and the matching -38 entry; "CO-02 v5 series on Ubuntu 7.0.0-38 with abd93c85c8667 and 816fb1590a4c" | base trees for laptop module builds and Ubuntu-code tests | CO-02, CO-38 |

## Project commits saved with them (6): `CO-04: independent fix ...`, `CO-05 and CO-04: refreshed ...`, `CO-23: a2dp_reconfig() use-after-free ...`, `CO-35: 7.3.y and the older lines tested; send package v2 complete`, `CO-35: option-3 mail series ...`, `bot-ci-local: run from a worktree (--cache, root from the script's location)` (whether each of these is on main or only on a branch was not checked).

## BlueZ patches by the owner (39 distinct subjects in 101 saved patches)

| group | kind | belongs to |
|---|---|---|
| "tools/sco-tester: Add SCO reconnect tests" (and "Add reconnect and connect twice tests") | the sent test | CO-02 |
| `EXPERIMENT` patches (PipeWire-style retry, double connect, Race Park cases for the scratch kernels, ACL idle check, close and power-off while the connect is pending, withhold the first link) | research test cases, not for submission | CO-02 and CO-30 research |
| "tools/mesh-tester: ..." (extended advertising and send sequence, lifecycle, failed start, advertising race and unregister timing, power-off comparison and unregister sweep), "mesh-tester: Add Mesh Send test with extended advertising", "mgmt-tester: Add extended advertising timeout tests", "research only, not for submission: long advertising timeout cases", "co12 v1 line-length fix", "co12 v2 reorder two-instance case" | tests for the mesh and advertising work | CO-04, CO-05, CO-06, CO-12, CO-14 |
| "mgmt-tester: Add test for listing a remaining instance 2" | test | CO-38 |
| "mgmt-tester: Add simultaneous discovery stop tests", "emulator/vhci: Add vhci_set_quirk_simultaneous_discovery" | test and emulator support | the discovery test series |
| "emulator: Add btdev_send_event", "Free hooks in btdev_destroy", "emulator/hciemu: Add hooks on client controllers", "Avoid variable length array in send_cmd", "Fix smatch warning in send_cmd", "doc: Enable fault injection in the tester kernel config", "ioctl-tester: Fix name of the 3-DH packet type test" | emulator and tester support patches | CO-44 (hooks), the mesh work, a small tester fix |
| "shared/mgmt: Fix leak when unregistering from a notify callback" (two forms), "unit/test-mgmt: Add tests for mgmt_unregister() from callbacks" (two forms) | library fix and its test | the BlueZ library leak fix (STATUS row `shared/mgmt`) |
| "a2dp: Remove duplicate stream check in transport_cb()" (three forms) | cleanup, another author's patch tested | the Tested-by on another author's pending cleanup (STATUS step 1) |

## Not covered
Whether each subject is in a register entry or a dossier was checked only for the contribution that the subject names; no subject-by-subject search of the dossiers was made for the 148 subjects the audit counted. The other authors' 152 patches are upstream commits (author lines of other people); their origin was not checked against the kernel history, since that needs a lookup in the partial-clone cache repositories, which was not done.
