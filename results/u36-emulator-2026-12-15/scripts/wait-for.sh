#!/bin/sh
# Wait until a file contains a marker string (poll every 10 s).
# Usage: wait-for.sh <file> <marker>
until grep -q "$2" "$1"; do sleep 10; done
echo "found: $2"
