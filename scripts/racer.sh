#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
test -n "${SKIP_PREP:-}" || python3 scripts/sv_inputs.py
test -n "${SKIP_BUILD:-}" || docker build --platform linux/amd64 -t race25:base - <Dockerfile.racer
mkdir -p logs results
function run_one_stage() {
    local name="race25-${1}-$$"
    local mode="$1"
    local dest=".cache/pilot"
    local args=()
    if [[ "$mode" == pilot ]]; then
        args+=(-e PILOT=1)
    else
        dest="logs/racerf"
    fi
    mkdir -p "$dest"
    echo "Starting $mode, ${JOBS:-4} jobs"
    docker run --name "$name" --platform linux/amd64 --network none --memory "${MEMORY:-7g}" -i -e JOBS="${JOBS:-4}" ${args[@]+"${args[@]}"} race25:base bash -ec 'tar xf -; gcc --version|head -1; python3 -V; python3 run_racer.py combined under over; cat /sys/fs/cgroup/memory.peak' < .cache/sv25/run.tar | tee "$dest/console.log"
    docker cp "$name":/job/out/. "$dest/"
    docker rm "$name"
    if [[ "$mode" == pilot ]]; then
        python3 - "$dest" <<'PY'
import csv,sys
for mode in ('combined','over','under'):
    rows=list(csv.DictReader(open(sys.argv[1]+'/'+mode+'.csv')))
    assert len(rows)==6 and all(r['rc']=='0' for r in rows),mode
    if mode=='combined':
        m={r['task']:r['prediction'] for r in rows}
        assert m['pthread/bigshot_p']=='race' and m['pthread/bigshot_s']=='safe'
PY
    fi
}
run_one_stage pilot
if [[ "${1:-}" != pilot ]]; then run_one_stage study; fi
