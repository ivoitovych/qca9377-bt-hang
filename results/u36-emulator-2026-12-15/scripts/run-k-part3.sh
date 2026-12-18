#!/bin/sh
# Step 9 part 3: tests/upstream-form/test_disconnect_return.py (unchanged) on unmodified master,
# guest kernel K-before and K-after, N invocations each (default 30), the two kernels in parallel.
# Usage: run-k-part3.sh [N]
set -u
s=/root/exp/work-area/u36-emu-20261215/scripts
n=${1:-30}
(
export U36_KERNEL=/u36/kbuild/k-before/arch/x86/boot/bzImage
i=1
while [ $i -le $n ]; do
    $s/run-func.sh k9-p3-before-$i build/master test_disconnect_return.py > /dev/null 2>&1
    i=$((i + 1))
done
echo "== before done"
) &
(
export U36_KERNEL=/u36/kbuild/k-after/arch/x86/boot/bzImage
i=1
while [ $i -le $n ]; do
    $s/run-func.sh k9-p3-after-$i build/master test_disconnect_return.py > /dev/null 2>&1
    i=$((i + 1))
done
echo "== after done"
) &
wait
echo "== done $(date -Is)"
