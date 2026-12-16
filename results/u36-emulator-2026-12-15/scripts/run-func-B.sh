#!/bin/sh
# Upstream functional tests test_bearer.py and test_a2dp.py on master + prototype B.
set -u
s=/root/exp/work-area/u36-emu-20261215/scripts
echo "== protoB bearer $(date -Is)"
$s/run-func.sh func-protoB-bearer src/protoB test_bearer.py
echo "== protoB a2dp $(date -Is)"
$s/run-func.sh func-protoB-a2dp src/protoB test_a2dp.py
echo "== done $(date -Is)"
