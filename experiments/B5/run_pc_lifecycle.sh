#!/usr/bin/env bash
# Run from any directory, with existing isolated Python 3.12 environment activated.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
out="$(realpath -m "$1")"
test ! -e "$out"
export PYTHONHASHSEED=0 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
status=0
timeout 600s /usr/bin/time -q -o "$out.time" -f '%e %M' python "$here/pc_lifecycle_benchmark.py" "$out" || status=$?
if test -d "$out/raw"; then
  cp "$out.time" "$out/raw/resource.time"
  echo "$status" > "$out/raw/exit_status.txt"
  timeout 120s python "$here/../T01-K01-native/pack_evidence.py" "$out/raw" "$out.tar.gz" > "$out.archive.log"
fi
cat "$out.time"
test "$status" = 0
awk 'NF!=2 || $1>600 || $2>262144 {exit 1}' "$out.time"
python - "$out/raw/verdict.json" <<'PY'
import json,sys
v=json.load(open(sys.argv[1]))
assert v["correctness_pass"] and v["performance_pass"]
PY
echo B5_PC_LIFECYCLE_PASS=true
