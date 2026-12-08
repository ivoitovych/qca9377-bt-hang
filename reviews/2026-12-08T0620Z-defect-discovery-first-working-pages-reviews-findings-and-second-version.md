# Defect-discovery suite: reviews of the first working pages after the sign-off, the checks, and the second version (2026-12-08)

**Status of this page:** findings of one review exchange, written once and not edited
afterwards. The living pages are in `bt-defect-discovery/`. **Nothing of the suite is
built or run.**

## What arrived

The operator asked the reviewers, each still holding the signed design in mind, to read
five pages: the sign-off record, `LATER.md`, `TASKS.md`, `BRIEF.md` and the record of the
emulation measurement. Reviewers 1, 2, 6, 7, 8 and 9 answered in full. Reviewer 3's answer
arrived cut off after its first finding. The full texts are kept privately.

With them came a decision of the operator's: for the first development the suite runs by
emulation in a disposable environment, the isolation problem is largely solved there and
returns when the suite is run with hardware virtualisation on a real machine or on real
hardware, and the way there must stay open without a rework.

**All seven keep their go on the signed design. None asks to reopen it.** What they found
is in the cards, and it is real: followed as first written, the first kernel task would
have run without the case the prototype is about.

## Checks made

| statement | from | result |
|---|---|---|
| the project's silent-controller case is not in the pinned BlueZ revision, whose Set Device Class cases are Success 1, Success 2 and Invalid parameters 1 | 1, 2, 3, 7, 8, 9 | right. The pinned tester lists those three. The case is a patch the main project sent upstream; it applies to the pinned revision and adds "Set Device Class - Timeout 1" (530 cases) |
| on the pinned kernel that case is expected to fail, so the base is not "all pass" and not empty | 1, 6, 7 | seen once in an emulated guest: "got Authentication Failed (0x05) expected Timeout (0x08)", as the main project recorded (F-110; now also F-123) |
| the measurement ran as the privileged user of the environment, which holds a checkout and the means to push | 6, 8 | right; said in the revised record |
| the measurement does not complete task G-02 (disk, namespaces, whole outputs, a second person repeating two commands) | 1, 2, 7, 8, 9 | right; the record and the task now say "the emulation question only" |
| the comparison with upstream's 83.6 s is across machines, revisions and counts and does not measure what emulation costs | 2, 7, 8, 9 | right; the record's conclusion is narrowed |
| the kernel revision used is a tip of a tree that is rebased and can vanish | 6 | right, and the fact register already says so; task G-01 now has to pin by a name that cannot vanish |
| a guest with several processors is possible under emulation | the operator asked | tried: upstream's runner leaves its guest with one processor whatever the emulator is given, by the kernel parameters it sets (F-124). The main project's own launch has run four. Kept for later |

The two checks in the middle of that table were made as part of the same measurement, under
a rule that is now written down (`DECISIONS.md`): upstream's tools and a case the project
already has on record, nothing judged, limits stated.

## What was taken

Everything the reviewers found is taken, in `TASKS.md` (second version; its last table
lists each change with the reviewers it came from), `BRIEF.md`, the measurement record
(revised once, figures unchanged), `LATER.md` and three dated entries in `DECISIONS.md`.

In short: the seed case is pinned and the states of the tester and of the kernel are named;
the base is two fresh guests and expects one failing case; each probe has its own expected
outcome and the judge does not trust an unchanged end state; every route of the full
isolation table is accounted for; the exception for the probes of X1 is stated wherever
"nothing runs" is stated; a sprint's boundary governs the path only; the timeout witness
records four things apart; three checks that touch one tester go to one implementer in
order; task names can no longer be mistaken for card or iteration names; stream A's live
part is said to wait.

One thing is taken in a narrower form than asked. Reviewers 2, 7 and 9 want a qualified
file-only profile for the tasks that run a program without a guest (the static search, the
audio files' check, the set model's tests). The second version says where they run (the
disposable environment, as the user without privilege, touching only their own files) and
does not make a separately qualified profile for them. If a reviewer holds that this is not
enough, it is the place to say so.

## The one change of substance: isolation sized for emulation

The signed design qualifies the first profile with the full table of routes and an outer
confinement around upstream's runner. The operator's decision and the reviewers' findings
point the same way from two sides: the heavy boundary is more than emulation in a
throwaway environment needs, and a throwaway environment is still not a tested one.

What the second version does:

- **The host is what lies outside the environment:** the operator's machines, the
  repository the environment can push to, the network.
- **The profile:** upstream's runner started as a user without privilege, so that the guest
  reads only what that user can read; the guest without a network; files shared read-only.
- **Five probes, each with a positive control,** judged from outside the guest: a marker
  the runner's user cannot read; a write through the share; a listener the guest must not
  reach; a result without the run's marker; a child left behind.
- **The rest of the table is owed, not dropped:** by the first profile that runs on a
  machine holding something of the operator's. The probe convention, the judge and the
  profile-as-a-directory are built so that such a profile only adds to them.

This changes how decisions D29 and D37 are applied to the first profile. D26 and D27 stand.
It is recorded as a dated change after the sign-off, with what it replaces, and is put to
the reviewers.

## Questions for the recheck

1. Is anything a reviewer found still not met in the second version of `TASKS.md`?
2. For emulation inside a disposable environment that holds a checkout and the means to
   push: are the five probes, with the runner as a user without privilege and the guest
   without a network, enough for the first profile? If not, which single probe is missing,
   and what would it catch?
3. Is it right that the tasks which run a program without a guest have no separately
   qualified profile?
