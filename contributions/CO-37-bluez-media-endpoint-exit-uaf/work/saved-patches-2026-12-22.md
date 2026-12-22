# CO-37: the 53 saved local-commit patches of the exit-uaf work area, by author

The work area `exit-uaf` (archived, see `docs/work-area-archives.md`) saved, before cleanup, the local commits of two BlueZ working copies as patch files (`saved-before-cleanup/repo/local-commits` and `repo-ebbb4ee/local-commits`, identical lists of 53) and of two others (`bluez` and `bluez-5.72`, each the same 101 patches of the earlier mesh and SCO test work, see `docs/saved-local-commit-sets-2026-12-22.md`). This note says whose the 53 are. Classification is by the author line and subject of each patch file; no patch was applied for this note.

| group | patches | whose | what |
|---|---|---|---|
| 0001-0002 | 2 | Luiz Augusto von Dentz | `ranging:` channel-sounding role fixes: upstream, local base |
| 0003, 0011, 0012 | 3 | Kevin Dewald | `advertising:` fix leaking clients that exit; `adapter:` Discovering staying true after a rejected and after a failed start: upstream, local base |
| 0004, 0005 | 2 | Zijun Hu; a security researcher | `monitor:` stack-buffer-overflow fix; Return Link Keys length check: upstream, local base |
| 0006, 0007 | 2 | Jinwang Li | `obexd/pbap:` NewMissedCalls size and report: upstream, local base |
| 0013, 0015, 0016 | 3 | Zijun Hu | tester config, `obexd/bluetooth` profile registration and cleanup: upstream, local base |
| 0008-0010 | 3 | Luiz Augusto von Dentz | `shared/bap:` line length, LTV defines, metadata types: upstream, local base |
| 0017-0042 | 26 | Luiz Augusto von Dentz | tester framework work of 2026-10-20 to 10-22 (test-runner, teardown time-out, mainloop idle and deferred callbacks, removal of the GLib dependency from the tester and emulator, `btvirt` vhost-user and time-travel, User Mode Linux runner, virtio documentation): upstream, local base of the BlueZ master used for the tests |
| 0014 | 1 | the owner | `ioctl-tester: Fix name of the 3-DH packet type test` (CO-34, released in BlueZ 5.88) |
| 0043-0050, 0052, 0053 | 10 | the owner | CO-37 and its 5.72 work: a revert of the discovery-found patch to test without it (0043), the exit test with an acquired A2DP endpoint (0044, 0052), a local test of exit while discovering (0045), the fixes `media: Fix use-after-free of app when removing a locked ...` (0046), `media: Unlink endpoints from their application on ...` (0047), two forms of `media: Fix use-after-free releasing endpoints on ...` (0048, 0050), master's functional test harness added to the 5.72 tree (0049, local, not for submission), removal of a stale bus socket after the discovery test (0053, local) |
| 0051 | 1 | Pauli Virtanen | `adapter: clear discovery_found list before discovery_cleanup()` (2026-09-04), upstream commit `7e3212fa233e`: the U24 fix, kept to test the Ubuntu 5.72 backport (see CO-37 README) |

Total: 42 patches by other authors (upstream, as the base), 11 by the owner. The owner's patches belong to CO-37 (`work/patches/` holds the final forms) except 0014. Items named "local" were scratch for the runs and are not for submission.

## The two other patch files of the area
- `upstream-related/0001-profiles-audio-fix-UAF-on-external-media-service-tea.patch` is the upstream commit `7482aceece70` ("profiles/audio: fix UAF on external media service teardown", Frederic Danis, 2026-07-15), saved to read: it keeps the media application's endpoint and player queues in step with object lifetime. It is not ours; CO-37's first fix carries `Fixes: 7482aceece70` and its 5.72 backport includes the endpoint part of it as a prerequisite (README lines 46 to 54 and 98).
- `upstream-fix/0001-adapter-clear-discovery_found-list-before-discovery_.patch` is upstream `7e3212fa233e` (item 0051 above).
