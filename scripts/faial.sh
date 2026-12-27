#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
dest=logs/faial
mkdir -p "$dest"
n="faial-study-$$"
echo "Running $n"
# ./run deletes the selected AA logs (or data/results for 3) in this disposable image.
docker run --platform linux/amd64 --network none --memory "${FAIAL_MEMORY:-1400m}" --cpus 1 --name "$n" artifact-855:latest bash -ec '
touch /tmp/started
date -u
./run 2
./table 3 | tee data/table3.log
date -u
./run 1
./table 1 | tee data/table1.log
./table 2 | tee data/table2.log
date -u
./run --full 3
./table 4 | tee data/table4.log
date -u
for dir in data/logs/{pre-commit,post-commit,cav14}/aa data/results; do
   echo "$dir"; find "$dir" -type f -newer /tmp/started | wc -l
   test -z "$(find "$dir" -type f ! -newer /tmp/started)"
done
cat /sys/fs/cgroup/memory.peak /sys/fs/cgroup/memory.events
' | tee "$dest/console.log"
for folder in pre-commit post-commit cav14; do
    mkdir -p "$dest/$folder"
    docker cp "$n":/home/verify/data/logs/$folder/aa/. "$dest/$folder/"
done
docker cp "$n":/home/verify/data/results/. "$dest/"
for t in 1 2 3 4; do docker cp "$n":/home/verify/data/table$t.log "$dest/"; done
docker rm "$n"
