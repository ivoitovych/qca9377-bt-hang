#!/bin/sh
# test_disconnect_return.py, 5 invocations (2 tests each) on master, master + prototype A, master + prototype B.
set -u
s=/root/exp/work-area/u36-emu-20261215/scripts
for i in 1 2 3 4 5; do
    echo "== master $i $(date -Is)"
    $s/run-func.sh dr-master-$i build/master test_disconnect_return.py
done
for i in 1 2 3 4 5; do
    echo "== protoA $i $(date -Is)"
    $s/run-func.sh dr-protoA-$i src/protoA test_disconnect_return.py
done
for i in 1 2 3 4 5; do
    echo "== protoB $i $(date -Is)"
    $s/run-func.sh dr-protoB-$i src/protoB test_disconnect_return.py
done
echo "== done $(date -Is)"
