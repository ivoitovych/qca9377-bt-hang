# Defect-discovery suite: the last look at the third version of the task plan, and the fourth version (2026-12-08)

**Status of this page:** findings of one recheck, written once and not edited afterwards.
The living pages are in `bt-defect-discovery/`. **Nothing of the suite is built or run.**

## What arrived

All seven reviewers looked at tasks X-02 to X-05 and the launch `emu-1` of the third
version. The full texts are kept privately.

| reviewer | answer | still asked |
|---|---|---|
| 2 | go; no outstanding objection | nothing. Two notes for the cards: the standard descriptors, and that the positive controls need the launch to exist |
| 3 | go | nothing. Tried to find a fourth stand-in that differs from the three and found none; the conclusion rests on G-02 finding the real mechanisms, which the plan already requires |
| 7 | go; both holds withdrawn | nothing |
| 9 | go; the remaining block withdrawn | nothing |
| 1 | yes, with one property not pinned down | the files shared with a guest include the environment's `/proc`, where the processes that hold the real variables can be read |
| 6 | yes, on one condition | the launch must make its three standard descriptors, not inherit them. Three seams: sockets by path; what is really writable; the needs of X-04 per mode. One rule for whoever collects the output |
| 8 | almost go | the same condition on the standard descriptors; X-03 needs X-04 |

Reviewer 6 built the launch as described in a disposable environment of their own and
tried it: a stand-in socket above the standard three was gone, the same socket handed over
as descriptor 0 arrived usable; the network namespace closed a loopback listener and a
socket by abstract name, and did not close a socket by path; shared temporary directories
stayed writable. That is the first thing in this whole exchange that was run to check the
plan, not read, and all of it is taken.

## What the fourth version adds

Each as asked, and nothing else.

- **The launch makes its three standard descriptors itself:** input from the null device,
  output and errors into files of its output directory. The socket stand-in of the sixth
  probe is placed twice, once above the standard three and once as one of them. This
  matters more here than in general: upstream's runner connects its guest's console to its
  own input and output, so whatever the launch inherits as descriptor 0 reaches the kernel
  under test. That the runner still starts its guest with its input from the null device is
  to be shown by task X-04.
- **The launch has a process namespace and `/proc` of its own,** so that neither the
  launched program nor a guest reading the shared files can see the processes outside the
  launch. The guest's half of the sixth probe tries that way too, and the stand-in's token
  must not come out.
- **Sockets that listen by path** are listed by task G-02, with who may connect. If one
  carries authority, it becomes a fourth stand-in before the launch can be qualified.
- **The launch has temporary directories of its own,** so that "nothing else writable" is
  true and not only intended.
- **The needs of X-04 are given per mode,** so that the direct mode does not wait for kernel
  builds it never uses; X-03 needs X-04, since its controls run through the launch.
- **Whoever collects a launch's output** follows no link in it and runs nothing from it,
  because the collector is the one who can publish.

Recorded as a dated entry in `DECISIONS.md` beside the two it completes.

## Where this stands

Four reviewers have said go on the plan for the first profile. The other three each named
what was missing, and exactly that is now in the cards. None of the seven asks for another
review of the plan; several ask that the next thing they see be the record of the
qualification itself, with its commands and what was observed.
