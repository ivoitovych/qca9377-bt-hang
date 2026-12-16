#!/bin/sh
# Count the verdict lines of test_disconnect_return.py per build and test in a batch output file.
# Usage: dr-count.sh <batch output file>
f=$1
for b in build/master src/protoA src/protoB; do
    for t in test_disconnect_peer_returns test_disconnect_peer_connects_later test_disconnect_then_connect; do
        p=$(grep -c "$b/test/functional/test_disconnect_return.py::$t\[.*PASSED" "$f")
        x=$(grep -c "$b/test/functional/test_disconnect_return.py::$t\[.*FAILED" "$f")
        echo "$b $t pass $p fail $x"
    done
done
