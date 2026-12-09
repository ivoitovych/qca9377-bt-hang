# Measurement: a guest kernel and upstream's management tester under software emulation, in the cloud environment (2026-12-08)

**What this is.** A measurement made at the operator's request, before any task of
`TASKS.md` was started: can the environment in which this sub-project is written run a
guest kernel and Bluetooth tests at all, without hardware virtualisation, and what does it
cost in time? It answers the emulation question of task TK-G02 for that environment (the rest
of that task is still owed) and bears on the decision of TK-G03.

**Names changed 2026-12-09** (no other change): the task names of this record take the form
`TK-G02` (`BRIEF.md`, "Names used here").

**Revised twice on 2026-12-08, after the reviewers read it** (the second time: point 3
below, and the note on processors at the end)**:** the conclusions say less
(points 2 and 4 of "What it shows"), what the environment holds is stated, and two later
checks of the same day are added at the end. No figure was changed.

**What it is not.** Not a run of the suite, and not in a qualified profile. What ran was
upstream's unmodified management tester, started by upstream's unmodified runner, on a
kernel built from the pinned tree. The runner hands its guest the root of the machine it
runs on, read-only (F-069); here that machine is a short-lived cloud environment with no
Bluetooth and no device of the operator's. The isolation questions of iteration X1 are not
answered by this.

## The environment

Four processors (Intel Xeon, 2.1 GHz), 15 GB of memory, Ubuntu 24.04. No hardware
virtualisation (`/dev/kvm` absent). QEMU 8.2.2 from the distribution, which falls back to
software emulation when the runner asks for "kvm, else tcg". The guest has one processor
and 256 MB, the runner's defaults.

## What was built

| thing | from | time |
|---|---|---|
| the kernel tree | the pinned revision `cf357cfc02`, checked out | 29 s |
| kernel "with detectors" | the default configuration plus upstream's `doc/tester.config`, which turns on the memory-error detector and the lock prover | 652 s on four processors |
| kernel "plain" | the same with those detectors and the lock debugging turned off | 507 s on four processors |
| the tester and the runner | BlueZ at the pinned revision `1adfe662e`, `--enable-testing` | 17 s |

**Installed for it** (the distribution's packages; about a minute):

```
apt-get install -y --no-install-recommends qemu-system-x86 flex libtool automake \
    libelf-dev libssl-dev libglib2.0-dev libdbus-1-dev libudev-dev libical-dev \
    libreadline-dev libjson-c-dev python3-docutils cpio
```

`bison`, `bc`, `make`, `autoconf`, `pkg-config` and the compiler were already present.
BlueZ was configured with `--enable-testing --enable-experimental --disable-systemd
--disable-udev --disable-cups --disable-obex --disable-mesh --disable-manpages
--disable-midi`, and only `tools/mgmt-tester` and `tools/test-runner` were built.

## Results

All times are wall-clock seconds on the host side. Every case that ran passed, in every
run; the detectors reported nothing.

**A fresh guest for each run** (boot, run, shut down):

| run | plain kernel | kernel with detectors |
|---|---|---|
| boot, run `/bin/true`, shut down | 3.8 | 13.1 |
| 52 cases (names beginning "Pair") | 7.2 | 31.8 |
| 115 cases (names beginning "Add") | 9.0 | 43.7 |
| the whole tester, 529 cases | 85.1 (529 passed) | — (measured on a kept guest, below) |

**One guest kept up, given jobs one after another.** The guest runs a small loop that waits
for a job file to appear in a directory it can read, runs it, and prints a line when it
ends; the host writes the files. Time is from writing the job to seeing its end.

| job | plain kernel | kernel with detectors |
|---|---|---|
| guest ready after start | 3.8 | 14.0 |
| `/bin/true` | 0.6 | 2.5 |
| one case | 0.7 to 1.0 | 3.3 to 3.5 |
| 3 cases ("Set Device Class") | 0.7 to 0.8 | 3.7 |
| 5 cases ("Stop Discovery") | 0.8 | |
| 34 cases ("Pair Device") | 4.1 | 16.1 |
| 47 cases ("Add Advertising") | 2.6 | |
| 14 cases ("Start Discovery") | 25.9 | |
| the whole tester, 529 cases | 88.9 (529 passed) | 223.8 (529 passed) |
| one case again, after the whole tester on the same guest | 0.7 | 3.5 |
| the same single case five times in a row | 0.67 to 0.72 each | |

**Per case, from the tester's own figures on the plain kernel** (500 of the 529 lines were
parsed): median 0.03 s; nine in ten under 0.15 s; 469 under one second. The slow ones wait
for real timers and not for the processor: the two simultaneous-discovery cases take 12.3 s
each, because the scan timeout they wait for is 10.24 s; a handful take 2 to 4 s for
command timeouts and suspend. That is why 14 discovery cases cost 26 s while 47 advertising
cases cost under 3 s.

## What it shows

1. **It works here.** Software emulation boots the pinned kernel in under four seconds and
   runs upstream's whole management tester with every case passing.
2. **Software emulation is practical here for this kind of test.** The whole tester passes
   in 85 to 89 s without detectors and in about 224 s with them. Upstream's published 83.6 s
   for 514 cases with hardware virtualisation (F-065) is of the same order, but it is
   another machine, another revision and another count, so this is not a measure of what
   emulation costs. The per-case figures show where the time goes: waiting for timers.
3. **The kernel with the detectors took longer in these runs.** With the memory-error
   detector and the lock prover the whole tester took about 224 s against 85 to 89 s, and
   a boot 13 s against 4. The runs differ in more than the detectors (the rest of the
   configuration, and for some the load), so this is not a measure of the detectors
   alone. Every case passed.
4. **A kept guest saves the boot.** A job on a guest that is already up cost 0.6 s of
   overhead (2.5 s with detectors) against 3.8 s (13 s) for a fresh boot. One single case
   run after the whole tester on the same guest passed in the same time as before; that is
   one observation, and whether state carries from job to job was not examined.
5. **A few dozen cases cost seconds,** unless they wait for long timers.

## Limits of this measurement

- One environment, one day; the first plain runs shared the processors with a kernel build,
  the later ones did not (the figures above are the later ones, except the kept-guest plain
  column, whose whole-tester figure was taken during the build).
- One guest processor. Defects that need two processors really running at once are not
  exercised this way (see the later check below).
- Under emulation, time in the guest is the host's real time, so timeouts behaved; how far
  timing-sensitive races behave as on hardware is not shown by passing tests.
- A kept guest carries state from one job to the next. For measurement that is a saving;
  for evidence it has to be shown, case by case, that the reset between cases is real
  (`PLAN.md`: a failed reset invalidates the next case). Not examined here.
- The cloud environment is rebuilt from nothing each time it is started: QEMU, the build
  tools and the built kernels have to be installed or built again, or prepared by the
  environment's own set-up.
- It ran as the environment's privileged user, from a directory of that user. The
  environment holds a checkout of the repository, the means to push to it, and a private
  file used when publishing; the guest could read what that user can read. A profile for
  the suite starts the runner as a user without privilege (`TASKS.md`, TK-X04).
- All 529 passing is not a base for the prototype: the project's own case was not in that
  tester. It is in the later check below.
- The loop that fed jobs to a kept guest is a measuring aid. As an instrument it would need
  jobs published in one step, a run identifier on every job and result, and stale results
  refused.
- The raw logs hold emulated device addresses and are kept privately, not here. The two
  archives and the two kernel configurations are named by their SHA-256:
  `7c5840aa76b6224c2ffe8d30f888756c99126596411665a50d153616496490e7` (logs),
  `9e9d649e1dd8b47302e273d6891322b60a7cea894fcbc46067a24c85e6c2bf70` (logs of the later
  checks), `c42a8ce8b6141059d9c2621054790e43778faed34d462e35f128b37bdefd716a` (configuration
  without detectors), `3016a7c2c1296fb5a7a3c9d71036576fb1b9b09f11e4a46ba45215588c5f6fad`
  (with detectors). After the environment is rebuilt, what is rebuilt is compared with
  these, not merely found to exist.

## How it was run

The runner and the tester were copied outside `/tmp`, because the runner's guest mounts an
empty file system there and would not see them. Then, for a fresh guest:

```
./test-runner -k bzImage-plain -- /root/bt-exp/mgmt-tester -q -p "Pair Device"
```

and for a kept guest, with the loop below as the guest's command:

```
./test-runner -k bzImage-plain -- /root/bt-exp/jobloop.sh
```

```sh
#!/bin/sh
# Guest side: stays up and runs jobs that appear as files jobs/<n>.cmd, one after another.
J=/root/bt-exp/jobs
n=1
echo "LOOP READY uptime=$(cut -d' ' -f1 /proc/uptime)"
while :; do
	if [ -e "$J/$n.cmd" ]; then
		cmd=$(cat "$J/$n.cmd")
		[ "$cmd" = quit ] && break
		echo "JOB $n START uptime=$(cut -d' ' -f1 /proc/uptime)"
		sh -c "$cmd"
		echo "JOB $n END rc=$? uptime=$(cut -d' ' -f1 /proc/uptime)"
		n=$((n+1))
	else
		sleep 0.05
	fi
done
echo "LOOP QUIT uptime=$(cut -d' ' -f1 /proc/uptime)"
```

Output was stamped with the host's clock line by line. A selection passed through the
runner's own argument is split at spaces (a name of several words then selects by its first
word, which is how the 52 and 115 above came about); a job file does not have that problem.

## Two later checks of the same day

Made after the reviewers' reading, under the rule for a measurement ahead of the tasks
(`DECISIONS.md`, "Changes after the sign-off"): upstream's tools and a case the project
already has on record; nothing judged.

**The project's own case at the pinned revision.** The patch the main project sent to
BlueZ, "mgmt-tester: Add Set Device Class timeout test" (SHA-256
`fd38b1f7a534a73d47c5db46857d53bf9787d6e5b45b07e0c4e5a93242a5e625`), applies to the pinned
BlueZ revision; the tester rebuilds in 6 s and then lists 530 cases, the new one being "Set
Device Class - Timeout 1". On the pinned kernel without detectors, in a fresh guest:

```
Set Device Class - Timeout 1 - run
  Unexpected status got Authentication Failed (0x05) expected Timeout (0x08)
Set Device Class - Timeout 1 - test failed
Set Device Class - Timeout 1                         Failed       2.057 seconds
```

That is what the main project recorded for it (F-110), now seen once here. The other 156
cases selected with it passed. So the base of the prototype is not empty: it is this one
failing case.

**A guest with several processors.** Giving the emulator two or four processors, by a
wrapper script as the main project's harness does, left the guest with one: upstream's
runner starts the kernel with ACPI and the interrupt controller turned off (`acpi=off
noapic` on its command line), and the kernel then finds one processor. (The runner's
source leaves those two parameters out when a PCIe device is passed to the guest; that
launch was not tried.) The whole tester
still passed, 529 of 529, in 83.6 s. A guest with several processors therefore needs a
launch that differs from the runner's; the main project's logs show four-processor guests,
so a way exists. Not pursued here.
