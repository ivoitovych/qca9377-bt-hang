# Measurement: a guest kernel and upstream's management tester under software emulation, in the cloud environment (2026-12-08)

**What this is.** A measurement made at the operator's request, before any task of
`TASKS.md` was started: can the environment in which this sub-project is written run a
guest kernel and Bluetooth tests at all, without hardware virtualisation, and what does it
cost in time? It answers task G-2 for that environment and bears on the choice of task G-3.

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
2. **Emulation costs little for this kind of test.** Upstream's published figure for the
   same tester with hardware virtualisation is 83.6 s for 514 cases (F-065); here it is 85 s
   for 529. The tests spend their time waiting for timers, not computing.
3. **The detectors are what cost.** With the memory-error detector and the lock prover the
   whole tester takes about 224 s, some two and a half times longer, and a boot takes 13 s
   in place of 4. Still every case passes.
4. **A kept guest saves the boot and nothing else.** A job on a guest that is already up
   costs 0.6 s of overhead (2.5 s with detectors) against 3.8 s (13 s) for a fresh boot.
   Running the whole tester did not disturb a later single case on the same guest.
5. **A few dozen cases cost seconds,** unless they wait for long timers.

## Limits of this measurement

- One environment, one day; the first plain runs shared the processors with a kernel build,
  the later ones did not (the figures above are the later ones, except the kept-guest plain
  column, whose whole-tester figure was taken during the build).
- One guest processor. Defects that need two processors really running at once are not
  exercised this way; emulating several is possible and was not tried.
- Under emulation, time in the guest is the host's real time, so timeouts behaved; how far
  timing-sensitive races behave as on hardware is not shown by passing tests.
- A kept guest carries state from one job to the next. For measurement that is a saving;
  for evidence it has to be shown, case by case, that the reset between cases is real
  (`PLAN.md`: a failed reset invalidates the next case). Not examined here.
- The cloud environment is rebuilt from nothing each time it is started: QEMU, the build
  tools and the built kernels have to be installed or built again, or prepared by the
  environment's own set-up.
- The raw logs hold emulated device addresses and are kept privately, not here.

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
