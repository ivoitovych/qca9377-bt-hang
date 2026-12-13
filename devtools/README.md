# devtools

Tooling for **contributing to this repository**, not for diagnosing Bluetooth.

If you came here because your controller hangs, you want
[`tools/`](../tools/) and the [README](../README.md) instead — nothing in this
directory touches Bluetooth.

| Script | Purpose |
|---|---|
| `check [--quick]` | the one pre-commit command: repo-validate (incl. tests) + a full-tree scan + the journal contract + install state (`--quick` skips the install state); with a trial open it validates without the suite, and says so |
| `repo-scan <dir> [--all \| --range <base> <head>]` | Refuse-to-publish scan: MAC addresses, BSSIDs, UUIDs, IPv4, **email addresses**, binary captures. `--range` scans the net diff **and** the lines every commit in the range adds, so a leak added and removed within one push is still seen |
| `repo-validate <dir> [--no-suite]` | over every tracked or staged file: `bash -n`, `systemd-analyze verify`, `udevadm verify`, `jq`, a Python parse (`ast.parse`, not `py_compile`, which writes `.pyc` files), an awk parse; then `tests/run-tests` (`--no-suite` skips it and says so), the documentation-drift alarm, `doc-main-hashes` and `status-tables`. A checker that is not installed is shown as skipped |
| `doc-main-hashes [dir] [file...]` | a commit id BRIEF/STATUS/tooling-index place on `main` must be on the PUBLIC main (the remote whose URL is the public repository), or stand beside its cherry-pick there (same patch-id). An id only on this branch is PENDING (exit 4) while the branch can fast-forward, a failure once it cannot. A shallow clone or no public main reference is "inconclusive" (exit 3), never clean |
| `status-tables <STATUS.md> [--expect <text>]...` | the Submissions and Issues tables of `docs/STATUS.md` read whole: no row after the end of the table in its section, every row closed and as wide as the header, each expected record still among the rows a reader sees. A list written inside a cell on lines of its own ends a Markdown table there (2026-12-05 to 12-13: 4 of 20 submission rows were readable). Run by `repo-validate` |
| `repo-save <dir> "<msg>"` | stage everything (`git add -A`) → validate → scan → check the identity → commit → push → **verify the remote hash actually matches**; with a trial open it validates without the suite, and says so |
| `coverage [--min N]` | How much of the shell this repo ships does `tests/run-tests` actually execute |
| `assert-test-catches <file> <line> <substr>` | prove a suite invariant actually fails when violated |
| `journal-contract` | do the journal fixtures still match the shapes the REAL journalctl emits |
| `sandbox [--self-test] [-- cmd]` | run the suite in a **decoy world** and list every place it reached for the real machine |
| `ci-container <job> [tree]` | **where tests run:** one CI job (`serial`, `validate`, `coverage`, `awk-coverage`, `awk-uncovered`, `py-coverage`, `decoy`) in a container with no network, only the tree's tracked and new (not ignored) files exported and mounted read-only, an unprivileged user; image `ci-image/Dockerfile`. Never a home-made harness on the machine (2026-11-16: one overwrote `/usr/bin/journalctl`). Known in this image (2026-11-22, the same on `e420203` and on the tree after it): `access-audit`'s self-test fails on the user lookup's reads of `/etc/passwd` and `/etc/nsswitch.conf`, and `doc-main-hashes` is inconclusive with no network. Judge a run against the same job on its base |
| `access-audit [--self-test] [-- cmd]` | run the suite under **strace** and list every file access, made or attempted, that reached the machine outside `tests/access-allowlist` |
| `mutate <file> [--lines A-B] \| --self-test` | flip each decision in a file, one at a time, and list the ones the suite does not notice |
| `mutants <file>` | the list `mutate` works from: every live operator, awk programs inside shell included |
| `save <message-file> [--no-push]` | index the exhibits, then validate, scan, commit and push: one command, one argument, no shell syntax (the usual way to commit) |
| `status` | is everything updated, rebuilt, logged, collected, committed and pushed? (git, the install state, `bt-mode`, the open trial) |
| `ci [<sha>] [--wait] [--recent N] [--failed]` | the CI verdict for a commit, read on the machine |
| `branch-status [--unique] [--files] [--fetch]` | how every branch stands against `main`, and whether any holds work `main` lacks |
| `held status \| sync \| commit <msgfile> \| edit` | the held `kernel/*` branch without hand-typed git chains; pushes only to `private` |
| `review-open [--all] [--counts]` | every action-register row in `reviews/README.md` whose status is not closed |
| `awk-coverage [--uncovered] [--min N]` | statement coverage for the awk programs |
| `py-coverage [--uncovered] [--min N]` | line coverage for the Python the repository ships |
| `test-comprehension [<unit>] [--min N]` | per-unit comprehensiveness (modes, refusals, seams, branches), which line coverage is not |
| `access-classify <strace-log> --root … --scratch …` | every file access in an strace log, sorted by where it landed (used by `access-audit`) |
| `coverage-exclude` | not a script: the lines `coverage` must not count, each with its reason |
| `repo-scan-public-addresses`, `repo-scan-quoted-examples` | not scripts: addresses upstream already published, which the scan lets through; made-up addresses that outside reviews quote, each allowed in its own file only |
| `hooks/` | `pre-push` (the publish scan on every push), `install-hooks.sh`, `test-pre-push.sh` |
| `journal-speed/` | the benchmarks behind the fast kernel-journal path (`bench*.sh`) |
| `test-bt-journal-files.sh`, `test-journal-fast.sh` | tests for `tools/bt-journal-files` (on a fake journal) and for the fast journal path (equal to plain journalctl, on the real journal, read-only) |

```bash
./devtools/check
./devtools/repo-validate .
./devtools/repo-scan . --all
./devtools/repo-save . "commit message"
./devtools/repo-save . -F message.txt --no-push
./devtools/coverage
./devtools/coverage --quiet --min 30
```

## Knowing whether a test is worth anything

Two of these answer questions a green test suite cannot.

`assert-test-catches` breaks a thing on purpose and asserts the suite goes red. A test
that has never been observed to fail is evidence that the test ran, not that the
invariant holds — this repository has shipped several checks that could not fail, and
each printed a tick.

`coverage` answers the other one: how much of the code has ever been *run*. It executes
the suite under `xtrace` and records every line bash actually reached. When first
measured, 41 of 43 tracked shell scripts had **zero** executed lines and the total was
13.1% — with `tests/run-tests` and `tools/bt-trial` the only two files contributing
anything. See [the unit-testing assessment](../reviews/2026-08-13T1214Z-unit-testing-assessment.md)
for what that means and what to do about it.

The figures are a deliberate **lower bound** — multi-line commands are traced once, at
their first line — so the tool is for ranking files and watching a trend, not for quoting
an exact percentage. If instrumentation fails it exits 2 rather than reporting 0%, because
a silent "everything is uncovered" reads like a finding.

## Knowing whether a test used its fixtures or the machine

A third question a green suite cannot answer: did the test get its answer from the
fixture it was given, or from the machine it happened to run on? On a machine with no
Bluetooth, no journal and nothing installed — a bare host, CI — the real machine
returns *nothing*, which is exactly what an empty fixture returns. A test that reads the
real journal passes there for the wrong reason, and on the investigation laptop it reads
the laptop's real history, runs slowly, and can misreport.

A leak is only visible where the real world and the mock **disagree**. `sandbox` builds a
world that disagrees with every fixture — every machine tool, every installed file of this
project, the USB tree under `/sys`, the boot id, `/var/log/bt-health`, `/var/lib/bluetooth`
— each answering with a per-run marker `DECOY-<nonce>`, in fresh user, pid, mount, network
and UTS namespaces, with every real directory under a throwaway overlay. Four detectors:

| | fires when | how |
|---|---|---|
| CALL | a machine tool was run | each decoy logs its path, argv and caller |
| DATA | decoy data was consumed | the marker appears in the output |
| READ | a decoy file was read, even if nothing of it was printed | planted with an access time in 2001; the first read moves it |
| WRITE | a real directory was written | the overlay's upper layer is the diff; the real tree is never touched |

`sandbox --self-test` plants a leak for every detector and every decoy and fails if any
goes unseen; each isolation probe first proves on the host that the thing it must fail to
reach is reachable there, or says it cannot be verified. Each of its mechanisms was
disabled in turn, and each time the self-test went red.

The world is built as namespace-root; the command itself runs as **the caller**, in a
nested user namespace with no capabilities — the uid the suite really runs as, and one
that cannot unmount a decoy. A call tagged by the suite's `real_tool()` — its one
sanctioned door, for checking a fixture's shape against the real tool — is listed
apart and not counted.

The first full run (2026-09-29) found 312 machine-tool calls per suite run — among them
20 `logger` calls writing trial lines into the real journal and 6 runs of an *installed*
`bt-boot-list` — reads of the host's USB tree, btusb parameter, boot id and install stamp,
12 tests whose verdict depended on the machine, and a test creating `~/bt-journal-archive`.
All fixed the same day (tests/README.md, rule 5); CI now runs the suite in the decoy world
and fails on any leak.

It needs unprivileged user namespaces. A bare development host has them; Ubuntu 24.04's
AppArmor refuses them to ordinary users, so CI lifts that with a sysctl first, and on the
laptop it exits 3 — nothing measured, never a pass.

### What the decoy world cannot see, and the trace can

The decoy world learns of a read from an access time, and of a leak through
its markers. An access that answers nothing leaves neither. Three kinds pass
it everywhere:
- an existence check of a path that is absent;
- a read of a file that is missing here and present on the laptop;
- a lookup of a path no test names.

`access-audit` runs the suite under `strace -f -e trace=%file,%process` and
`access-classify` sorts every access by where it landed:
- the run's scratch space (TMPDIR, set by the audit);
- the checkout;
- system software;
- a namespace world's own mounts (followed from `unshare` to each `mount`
  inside it);
- the machine.

A machine access fails the audit unless `tests/access-allowlist` names it with
a reason. With the full suite, an allow line nothing matched fails it too. Each
process is followed through `clone` and recycled pids; a failed attempt counts
as much as a success. PATH searches and the walk to an ancestor directory are
recognised for what they are.

Recognised as the run's own, too:
- a `/proc/<pid>` entry of a process the run started;
- what a tool reads under `env BT_MACHINE_CONTRACT=<check>`, which is how the
  suite's `real_tool` runs it: a `contract` read, its declared purpose.

An allow line can be narrowed:
- `by=<command>` matches only that command's accesses;
- `when-asked=<word>` ties the line to one check. Where the run reports a check
  containing the word as NOT ASKED, the line is not expected to match.

The first run (2026-10-09) found nine kinds of access the decoy world had
passed, from the host's `~/.jq` to `uninstall.sh` planning its dry run against
the real `/etc`; tests/README.md, rule 8, lists them. `--self-test` plants each
kind of access, and each must be caught:
- a direct read;
- another process's `/proc` entry;
- an absent-path check;
- the caller's home;
- a refused write;
- `/tmp` outside the run;
- a checkout write;
- an installed copy run;
- a network client;
- an allowed path read by a command its line does not name;
- a stale line whose check was asked.

The clean controls must not be caught: the run's own process, a contract read,
and a line whose check was not asked, among others. Each classifier rule was
removed in turn, and the self-test went red each time.

It needs `strace` and permission to trace. It exits 3, nothing measured, where
either is missing or where it is itself being traced.

## Knowing whether a decision is checked

Coverage says a line ran. It does not say a test would notice if the line decided
differently. `mutate` asks that directly: every comparison, `&&`/`||`, `-z`/`-n` and
negation that `mutants` finds in a file is flipped **alone**, and the whole suite runs on
the result — each in its own git worktree and fresh namespaces, so a mutant that loops or
leaves a daemon dies with its run. A mutant the suite still passes is either a decision no
test checks or a change that cannot alter any output; the report lists them, and telling
the two apart is the work.

`mutants` scans shell statefully — quotes across lines, heredocs, `#` only at a word's
start, `>` as a comparison only inside `(( ))` — and scans the **awk programs quoted
inside shell scripts** with awk's rules, because the classifiers live there and neither a
per-line tool nor the coverage trace can see into them. Its proposals are pinned by the
suite on fixtures of both languages.

A verdict about a mutant is only worth the mutant. `mutate --self-test` runs the tool on a
fixture repository whose own suite fails with the line that changed, so every row names
exactly what was applied. Every run begins with it (under a second) and measures nothing
if it fails; CI also runs it as a step of its own. That check exists because the first `bt-trial` run applied every dropped
`!` wrongly: the row's empty replacement field collapsed under `read`, and the word
`shell-neg` was pasted where the `!` had been. It also checks that each mutant is applied
to the file **as it was when the run started**, even if the file is edited during the
run. Exit 0 means every mutant was applied and killed. Survivors and timeouts exit 1, and
a listed mutant that could not be applied exits 2.

First use (2026-09-29): 14 of `bt-actions`' 24 mutants survived — its rfkill rule turned
`&&` into `||` filed the Bluetooth toggle's ON as OFF and no test noticed, and its noise
test could not fail at all. 22 of 24 are killed now; the other two cannot change any
output here.

`tools/bt-trial`, the trial lifecycle and its classifier (2026-09-29): 90 of 175 were caught
at first, and nothing about bt-trial was wrong. The tests were missing:
- No test ever let bt-trial find its checkout.
- No test read the treatment fingerprint's power field, the SCO interval as the closer
  writes it, or the measurement revision. Those fields could be inverted and every
  trial still passed.
- No trial was ever numbered against an existing results file.
- No fixture held a second device from the same vendor.

149 of the 175 mutants listed then were caught (the file has grown: `devtools/mutants tools/bt-trial` lists more today). Of the rest, 25 cannot change any output:
- 19 `|| true` status guards; bt-trial runs without `set -e`, and `grep -c` prints its count
  either way.
- 3 sysfs entries with only one of the two id files; a USB device has both or neither.
- A device with two hci nodes.
- A missing btmon, whose error is discarded.
- The `abort --discard` guard, where `ls-files` answers either way.

One cannot be tested without leaving the fixture: a checkout candidate with only one of its
two markers sends the search on to the laptop's own clone.

## Why these exist

This repository publishes **logs**. Kernel logs contain the Wi-Fi access point BSSID,
which public geolocation databases index — publishing one can reveal where a machine
physically is. They also contain device addresses, device names and filesystem UUIDs.

`repo-scan` is the last line of defence before that data leaves the machine. It knows
which placeholders are legitimate (`AA:BB:CC:*`, `11:11:11:*`, and the documented test
vectors used by `tools/sanitize-logs.sh`) and fails on anything else.

Deliberate allowlists, so the gate stays usable rather than being routinely bypassed:

- **Bluetooth SIG base UUIDs** (`0000xxxx-0000-1000-8000-00805f9b34fb`) are public
  constants that appear in every `bluetoothd` log this project publishes. Filesystem and
  machine UUIDs are still caught.
- **MAC separator form is normalised**, so the documented placeholders are accepted
  written either `AA:BB:CC:…` or `AA-BB-CC-…`.
- **Email**: the committer's own address (from `git config user.email`), public kernel
  mailing lists, and `example.com` are allowed; anything else fails.
- **Default mode scans added lines only** — of what is staged; with nothing staged it scans
  every tracked file. Scanning the whole staged diff meant a commit
  that *removed* a leaked secret still matched it on the `-` lines — so the tool blocked
  the one commit it exists to enable.

`repo-save` also scans the **commit message** for addresses, which `repo-scan` cannot
see, and checks the **identity**: every commit of this repository is authored and
committed by the project author, the `WANT` value of the identity job in
`.github/workflows/checks.yml`, which `repo-save` reads from the project's own copy of the
workflow and **not** from the checkout's git configuration (a configuration reset to an
environment's default would agree with itself). Both fields are checked before the commit
exists, on the recorded commit, and on every commit about to be pushed; CI checks the same
on every push. `held` takes the same identity from the same place. The one exception is
the test switch `BT_REPO_SAVE_CONFIG_IDENTITY=1` (the identity from the target's own
configuration), honoured only for a scratch repository: not in this checkout or any clone
of the project, only with local-path remotes (fetch and push URLs) and no `url.*.insteadOf`
rewrite; see `tests/system-resources.md`.

`repo-save` refuses to commit if validation or the scan fails, then confirms the remote
hash equals the local one. That last step is the one most often skipped by hand, and it
is the only thing that proves a push actually landed.

## Notes

- Most only read. These write:
  - `repo-save` and `save` commit and push (`save` also regenerates the exhibit index);
  - `held` switches branches, merges, commits and pushes to `private`, and returns to
    `main` except where it stops on purpose: `edit` stays on the held branch, and a
    `sync` that hits a conflict stops there, mid-merge, naming the file;
  - `assert-test-catches` changes a tracked file and restores it;
  - `mutate` adds and removes git worktrees;
  - `ci` writes `tmp/ci-<sha>.log` on a red run;
  - `sandbox --report` writes the directory it is given.
- Non-zero exit on failure, so they compose.
- `repo-scan`, `repo-validate` and `repo-save` take the target directory as an argument;
  the others work on the checkout they sit in.
- **Not installed** by `install.sh`. They are useless to end users and would only
  clutter `/usr/local/bin`.

These previously lived outside the repository, in a separate untracked-by-anything
directory. That meant they existed on exactly one machine and were backed up nowhere —
the same argument that motivated publishing this project in the first place.
