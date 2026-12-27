#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
for cmd in docker curl python3 tar; do command -v "$cmd" >/dev/null || { echo "Missing $cmd";exit 2; }; done
docker info >/dev/null
mkdir -p .cache logs results
python3 -c 'import sys; assert sys.version_info >= (3,9) and __debug__, "Use Python 3.9+ with assertions enabled"'
export PYTHONPYCACHEPREFIX="$PWD/.cache/pycache"
if [ "${READY_IMAGES:-0}" = 1 ]; then
    for img in race25:base artifact-855:latest race26:goblint; do docker image inspect "$img" --format '{{.Id}}'; done
else
    python3 scripts/artifact.py faial
    docker build --platform linux/amd64 -t race25:base - <Dockerfile.racer
    docker build --platform linux/amd64 -t race26:goblint - <Dockerfile.goblint
fi
python3 scripts/sv_inputs.py
python3 scripts/gob_inputs.py
if [ "${PLOT:-1}" = 1 ]; then
    test -x .cache/figenv/bin/python || python3 -m venv .cache/figenv
    .cache/figenv/bin/python -m pip install --disable-pip-version-check -r requirements.txt
fi
