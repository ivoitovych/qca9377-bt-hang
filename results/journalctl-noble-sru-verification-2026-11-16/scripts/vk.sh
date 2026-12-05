#!/bin/bash
# Edited 2026-12-05 (no change in behaviour): the published "<work dir>" and "<worktree>" placeholders became
# ${WORK:?...} and ${WORKTREE:?...}, valid shell.
# vk.sh SCRIPT ARGS... : run /work/verify/bin/SCRIPT in the verification image (nice, ionice, low cpu shares).
# Extra docker options in VKOPTS (mounts, -e VAR=value); they come before the image name.
W=${WORK:?set WORK to the work directory these runs used}
R=${WORKTREE:?set WORKTREE to the systemd worktree these runs used}
s=$1; shift
exec nice -n 19 docker run --rm --cpu-shares 256 -v $W:/work -v $R:/repo $VKOPTS co46-verify:1 nice -n 19 ionice -c 3 /work/verify/bin/$s "$@"
