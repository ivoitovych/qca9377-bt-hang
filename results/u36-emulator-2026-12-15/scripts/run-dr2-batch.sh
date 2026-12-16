#!/bin/sh
# Step 8: test_disconnect_return.py (3 tests), 10 invocations on each of master, master + A, master + B.
set -u
s=/root/exp/work-area/u36-emu-20261215/scripts
for i in 1 2 3 4 5 6 7 8 9 10; do
    echo "== master $i $(date -Is)"
    $s/run-func.sh dr2-master-$i build/master test_disconnect_return.py
    echo "== protoA $i $(date -Is)"
    $s/run-func.sh dr2-protoA-$i src/protoA test_disconnect_return.py
    echo "== protoB $i $(date -Is)"
    $s/run-func.sh dr2-protoB-$i src/protoB test_disconnect_return.py
done
echo "== done $(date -Is)"
