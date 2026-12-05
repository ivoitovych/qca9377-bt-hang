#!/bin/bash
# Edited 2026-12-05 (no change in behaviour): the published "<work dir>" placeholder became ${WORK:?...}, valid shell.
# stage.sh DESTDIR FILE... : copy files into DESTDIR with the work-area path replaced by <work dir>.
W=${WORK:?set WORK to the work directory these runs used}
dest=$1; shift
mkdir -p "$dest"
for f in "$@"; do
    sed "s#<work dir>#<work dir>#g; s#<worktree>#<worktree>#g" "$f" > "$dest/$(basename "$f")"
done
