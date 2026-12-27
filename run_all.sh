#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export COPYFILE_DISABLE=1 PYTHONPYCACHEPREFIX="$PWD/.cache/pycache" MPLCONFIGDIR="$PWD/.cache/matplotlib"
mode="${1:-full}"
case "$mode" in
    --verify) python3 scripts/collect_results.py; exit ;;
    --smoke) PLOT=0 bash setup.sh; bash scripts/smoke.sh; exit ;;
    --from-logs) ;;
    full)
        bash setup.sh
        if [ -e logs ] || [ -e results ]; then
            previous=$(mktemp -d .cache/previous.XXXXXXXX)
            echo "Saving previous output in $previous"
            for path in logs results; do if [ -e "$path" ]; then mv "$path" "$previous/"; fi; done
        fi
        mkdir -p logs results
        export SKIP_PREP=1 SKIP_BUILD=1
        bash scripts/faial.sh
        bash scripts/racer.sh
        bash scripts/goblint.sh
        ;;
    *) echo 'usage: bash run_all.sh [--smoke | --verify | --from-logs]' >&2;exit 2 ;;
esac
python3 scripts/faial_data.py
python3 scripts/extract.py
python3 scripts/gob_data.py
python3 scripts/collect_results.py
if [ "${PLOT:-1}" = 1 ]; then .cache/figenv/bin/python scripts/plot.py; fi
