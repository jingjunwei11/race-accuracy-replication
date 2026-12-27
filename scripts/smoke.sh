#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
SKIP_PREP=1 SKIP_BUILD=1 JOBS=1 MEMORY=1050m bash scripts/racer.sh pilot
base=(--platform linux/amd64 --network none --memory 1100m --cpus 1 --rm)
docker run "${base[@]}" artifact-855 bash -ec '
./aa source/examples/alarm1.cu | tee /tmp/pilot.txt
grep -q "CIDI" /tmp/pilot.txt
rc=0
./faial-aa --show-map source/examples/alarm2.cu > /tmp/example.txt || rc=$?
# The plain-text client exits 1 on a race. Check both code and actual diagnosis.
test "$rc" = 1
grep "potential alarm" /tmp/example.txt'
SKIP_PREP=1 SKIP_BUILD=1 GOB_MEMORY=1050m bash scripts/goblint.sh pilot
echo "All smoke checks passed."
