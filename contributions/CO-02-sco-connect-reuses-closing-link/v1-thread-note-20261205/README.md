# CO-02: a "do not apply" note for the v1 thread (draft, 2026-12-05), nothing sent

**Why now:**
- v1 (sent 2026-10-27, `Cc: stable`, still `new` on patchwork) can deadlock on trees without `f99caa0d2467`. The
  evidence is `../v2-readiness-20261203/README.md`, "Finding": 3 of 3 hangs with the lock-cycle reproducer on
  `da3cc02587c6`; 7.3.y, 6.18.y and 6.12.y lack the commit.
- The project reviewer's page of 2026-12-05 (3.2) asks for this note now, rather than after v2's review round.

**The note:** `note.txt`. It is a reply to v1's cover letter (`<20261027165009.2401154-1-…>`, `docs/sent-mails.tsv`
row 22), on linux-bluetooth only. It names no link, so nothing needs fetching first.

**Before it goes:**
- The operator reads it, and changes it into his own words if he wants.
- He sends it himself (`git send-email` from the project checkout, with a dry run first; check RCPT TO).
- What "v2 follows" promises is the candidate in `../v2-send-candidate-20261203/`, not yet reviewed.

**Not claimed:** how likely the deadlock is without the debug delay. It was not measured, and the note says "can".
