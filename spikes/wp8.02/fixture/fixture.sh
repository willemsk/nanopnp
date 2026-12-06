#!/usr/bin/env bash
# WP8.01's fixture (D1), restored by WP8.02: solves `trial` (example 07's 2WCD at size_scale 0.6) and `coarse`
# (example 07's own case) once, on one store under the git folder, and writes each run's
# fields.npz. A second call reads every stage from the store.
#
#   bash spikes/wp8.02/fixture/fixture.sh
#
# THREADS sets the solver's thread count (default 4).
set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
root="$(git -C "$here" rev-parse --show-toplevel)"
fixture="$(git -C "$here" rev-parse --path-format=absolute --git-common-dir)/wp8.01/fixture"
threads="${THREADS:-4}"
mkdir -p "$fixture"
cd "$root"

echo "start $(date +%s) $(date -Iseconds)"
if [[ ! -s "$fixture/2wcd-prepared.pdb" ]]; then
    uv run --frozen python examples/06-pdb-to-mesh/prepare.py \
        tests/data/structures/2wcd.pdb.gz "$fixture/2wcd-prepared.pdb"
fi
# Each case reads 2wcd-prepared.pdb beside itself.
cp "$here/trial.case.yaml" "$fixture/trial.case.yaml"
cp examples/07-pdb-to-charged-run/2wcd.case.yaml "$fixture/coarse.case.yaml"

for pair in "coarse.case.yaml coarse" "trial.case.yaml run"; do
    read -r case run <<<"$pair"
    if [[ -s "$fixture/$run/fields.npz" ]]; then
        echo "held $run"
        continue
    fi
    echo "walk $case into $run, $(date -Iseconds)"
    uv run --frozen nanopnp run "$fixture/$case" --store "$fixture/store" \
        --run-dir "$fixture/$run" --threads "$threads" --progress
done

uv run --frozen python - "$fixture" <<'PY'
import sys
from pathlib import Path

from nanopnp.api.results import RunData
from nanopnp.post.fields import field_values

fixture = Path(sys.argv[1])
for run in ("coarse", "run"):
    fields = RunData.open(fixture / run).fields(write=True)
    if fields is None:
        sys.exit(f"{run}: no fields file")
    points, cells, _ = field_values(fields, "potential")
    print(f"{run}: fields.npz written, {len(cells)} triangles, {len(points)} nodes")
PY
echo "end $(date +%s) $(date -Iseconds)"
