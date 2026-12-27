#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
test -n "${SKIP_PREP:-}" || python3 scripts/gob_inputs.py
test -n "${SKIP_BUILD:-}" || docker build --platform linux/amd64 -t race26:goblint - <Dockerfile.goblint
stage="${1:-study}"
dest=logs/goblint
if [ "$stage" = pilot ]; then dest=.cache/gob-pilot; fi
mkdir -p "$dest"
name=race26-$stage-$$
docker run --name "$name" --platform linux/amd64 --network none --memory "${GOB_MEMORY:-4g}" --cpus 1 -i race26:goblint bash -ec '
python3 -c "import tarfile,sys;tarfile.open(fileobj=sys.stdin.buffer,mode=\"r|\").extractall(filter=\"fully_trusted\")"
./goblint/goblint --version; gcc --version | head -1; python3 -V
python3 run_gob.py "$1"
cat /sys/fs/cgroup/memory.peak' bash "$stage" < .cache/gob/job.tar | tee "$dest/console.log"
docker cp "$name":/job/out/. "$dest/"
docker rm "$name"
if [ "$stage" = pilot ]; then
    python3 - "$dest" <<'PY'
import csv,sys
rows=list(csv.DictReader(open(sys.argv[1]+'/bench.csv')))
assert len(rows)==12 and all(r['rc']=='0' and r['verdict'] for r in rows)
assert any(r['race_alarm']=='1' for r in rows) and any(r['verdict']=='true' for r in rows)
PY
fi
