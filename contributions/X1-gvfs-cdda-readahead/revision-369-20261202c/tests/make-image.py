#!/usr/bin/env python3
"""make-image.py OUTDIR PREGAP_SECONDS

Writes OUTDIR/disc.bin and OUTDIR/disc.cue, a BIN/CUE audio image with identifiable samples:
  PREGAP_SECONDS of audio before track 1 (INDEX 00 at 00:00:00, INDEX 01 at the end of it;
  with 0 seconds, track 1 starts at 00:00:00 and has no INDEX 00), then track 1 of 4 s and
  track 2 of 3 s. Every byte comes from a fixed pseudo-random sequence, so a read from the
  wrong sector shows. OUTDIR/layout.txt records the sector ranges.
"""
import random
import sys
from pathlib import Path

SECTOR = 2352
FPS = 75


def main():
    out = Path(sys.argv[1])
    pregap = int(sys.argv[2]) * FPS
    t1 = 4 * FPS
    t2 = 3 * FPS
    out.mkdir(parents=True, exist_ok=True)
    rng = random.Random(369)
    total = pregap + t1 + t2
    (out / "disc.bin").write_bytes(rng.randbytes(total * SECTOR))

    def msf(sector):
        return f"{sector // (FPS * 60):02d}:{sector // FPS % 60:02d}:{sector % FPS:02d}"

    cue = ['FILE "disc.bin" BINARY', "  TRACK 01 AUDIO"]
    if pregap:
        cue.append("    INDEX 00 00:00:00")
    cue.append(f"    INDEX 01 {msf(pregap)}")
    cue += ["  TRACK 02 AUDIO", f"    INDEX 01 {msf(pregap + t1)}"]
    (out / "disc.cue").write_text("\n".join(cue) + "\n")
    (out / "layout.txt").write_text(
        (f"pregap sectors 0 to {pregap - 1}\n" if pregap else "no pregap\n") +
        f"track 1 sectors {pregap} to {pregap + t1 - 1}\n"
        f"track 2 sectors {pregap + t1} to {total - 1}\n"
        f"image {total} sectors, {total * SECTOR} bytes\n")


main()
