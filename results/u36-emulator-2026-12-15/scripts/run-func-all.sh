#!/bin/sh
# Upstream functional tests test_bearer.py and test_a2dp.py on prototype A, and test_a2dp.py on unmodified master
# (test_bearer.py on master was run first as runs/func-master-bearer).
set -u
s=/root/exp/work-area/u36-emu-20261215/scripts
echo "== protoA bearer $(date -Is)"
$s/run-func.sh func-protoA-bearer src/protoA test_bearer.py
echo "== master a2dp $(date -Is)"
$s/run-func.sh func-master-a2dp build/master test_a2dp.py
echo "== protoA a2dp $(date -Is)"
$s/run-func.sh func-protoA-a2dp src/protoA test_a2dp.py
echo "== done $(date -Is)"
