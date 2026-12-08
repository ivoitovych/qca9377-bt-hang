# Defect-discovery suite: rechecks of the second version of the task plan, what was read about the means to publish, and the third version (2026-12-08)

**Status of this page:** findings of one recheck, written once and not edited afterwards.
The living pages are in `bt-defect-discovery/`. **Nothing of the suite is built or run.**

## What arrived

Rechecks by all seven reviewers of the second version of `TASKS.md` and of the decision to
size the first profile's isolation for emulation in a disposable environment. The full
texts are kept privately.

| reviewer | 1. earlier findings met? | 2. five probes enough? | 3. no profile for programs without a guest? |
|---|---|---|---|
| 1 | yes | not quite: a stand-in of the credential, where the real one lives | yes, if they run as a user who cannot push; not before that is shown |
| 2 | six of seven; the seventh is question 3 | not quite: one probe for access to the authority to publish, aimed at the real mechanism | no separate mechanism; the same identity and probes, qualified |
| 3 | yes | no, by one: the host-side runner's own network | not as written; one small checked context for all of them |
| 6 | yes | nearly: the runner's user cannot push, including by position on the network | yes, if the user without privilege is itself a profile with a version, qualified once |
| 7 | yes, except the positive controls | no: whether the runner inherits the means to publish | no separate qualification per task; one checked launch for direct execution |
| 8 | yes; two new points on the cards | not quite: isolation of the capability to publish | no as stated; one light profile shared by the three |
| 9 | most; the execution context of programs without a guest stays open | block as specified: a connected socket inherited across the launch | no separate implementation; the same launcher, checked |

They agree with each other more than the differing words suggest. The reduced isolation is
the right size. It lacks one thing, and each names a face of the same thing: **the
environment can be thrown away, and the authority it holds cannot.** And a program that
runs beside the guest, not in it, is protected by nothing the guest's probes show.

**A correction to the previous findings page.** It listed reviewer 6 among those who said
the base of the prototype is not empty. Reviewer 6 had said the opposite, and says now that
this was wrong and that reviewers 1 and 7 had it right. The base is one failing case.

## What was read before changing anything

How a push is authorised in the environment, from its configuration, without looking at any
value. It is not a file. It is in the environment variables of the processes that started
the work, and behind a proxy on the loopback address that any local process can reach.

So the reviewers' worry is exactly the case here. A marker file that a user cannot read
says nothing about a variable that user inherits. A guest without a network says nothing
about a program beside the guest that can reach the loopback proxy. And, as reviewer 6
foresaw, where authority comes from a position on the network, no file permission removes
it: the route itself has to be closed. A network namespace of the launch's own does that,
and the environment allows one to be made (checked).

## What the third version does

- **A sixth probe, for the means to publish.** Three stand-ins, delivered the way the real
  means are: a variable in the launching process's environment; a listener on the loopback
  address standing for the proxy; a connected socket left open across the launch. Neither
  the launched process nor the guest may be able to use any of them. No real credential,
  proxy or repository is touched. This is one probe with three faces, and it covers what
  reviewers 1, 2, 7 and 8 (the credential), 3 (the host-side network), 6 (pushing by
  position) and 9 (an inherited socket) each asked for.
- **One launch for everything the suite runs,** `emu-1`: a user without privilege; an
  environment made afresh; no descriptor beyond the standard three; a network namespace of
  its own with no route to anything; one writable output directory. Two modes, with a guest
  and direct. The three tasks that run a program without a guest use the direct mode and
  wait until it is qualified; their code may be written earlier and is not run earlier.
  There is no second profile.
- **Positive controls on the same path.** Each is the same probe with the protection lifted
  on purpose, so a probe that looks in the wrong place is found out. Nothing is run as the
  privileged user for a control (reviewers 2, 6, 7, 8).
- **Order.** The record of what the environment holds (G-02) comes before the launch is
  built and qualified. A task that needs a qualification needs it passed, not finished. The
  restore script is written by one task and its products checked by another; packages are
  installed by that script only (reviewers 2, 6, 7, 8, 9).
- **Smaller:** the functional control is a named healthy case; the transport rig under
  emulation is said to be unmeasured; the measurement's sentence on the detectors and the
  one on processors say less; the brief's rule on rebuilding compares identities.

Recorded as a dated entry in `DECISIONS.md`, beside the entry it corrects.

## Not taken

Nothing was refused. One request is met by a different means than proposed: reviewer 3 asks
for a host-side network probe, reviewer 9 for an inherited-socket probe, others for a
credential stand-in. They are faces of one probe here and not three probes, because they
guard one thing.

## One question for a last look

Do tasks X-02 to X-05 of the third version, with the launch `emu-1` as described under
"Where it runs", give what you asked for? If not, name the stand-in or the property of the
launch that is still missing.
