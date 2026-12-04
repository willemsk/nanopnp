#!/usr/bin/env bash
# Runs both phases on one candidate: first with only the `fields` plugin installed, then after
# installing `table` and `volume` into the same environment, with the host's built files untouched.
#   measure/spike2.sh <candidate dir> <port>      (from the spike's directory)
set -uo pipefail
cand=$1; port=$2; py=$cand/.venv/bin/python; url=http://127.0.0.1:$port/
tree_hash() { (cd "$cand/dist" && find . -type f | sort | xargs sha256sum | sha256sum | cut -d' ' -f1); }
serve() { "$py" shared/server.py --dist "$cand/dist" --port "$port" > "$cand/server.log" 2>&1 & echo $! > "$cand/server.pid"; for _ in $(seq 40); do curl -s -o /dev/null "$url/api/tree" && break; sleep 0.5; done; }
halt() { kill "$(cat "$cand/server.pid")" 2>/dev/null; sleep 1; }

uv pip uninstall --python "$py" kitspike-table kitspike-volume > /dev/null 2>&1
uv pip install --python "$py" --force-reinstall --no-deps "$cand"/wheels/kitspike_fields-*.whl > /dev/null 2>&1 || { echo "spike2: no fields wheel"; exit 1; }
before=$(tree_hash)
serve; node measure/run2.cjs "$cand" "$url" --phase base; halt

uv pip install --python "$py" --force-reinstall --no-deps "$cand"/wheels/kitspike_table-*.whl "$cand"/wheels/kitspike_volume-*.whl > /dev/null 2>&1 || { echo "spike2: no table or volume wheel"; exit 1; }
after=$(tree_hash)
if [ "$before" = "$after" ]; then echo "host files after installing plugins     unchanged ($before)"; else echo "host files after installing plugins     CHANGED"; fi
serve; node measure/run2.cjs "$cand" "$url" --phase full; halt
node measure/size2.cjs "$cand" > /dev/null && echo "size.json written"
