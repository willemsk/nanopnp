#!/usr/bin/env bash
# Measure WP8.01's trial against its marks (D6, D7) and write docs/design/trial/results/<machine>.json.
#
#   .claude/scripts/gui/kit.sh <trial dir> <port>
#
# <trial dir> holds host/dist, wheels/, failcheck/, server/server.py, keyboard.json and the .venv that
# env.sh builds; the fixture is <git common dir>/wp8.01/fixture, which fixture.sh builds or fetches solved.
# NANOPNP_MACHINE names the results file (default `container`) and NANOPNP_KIT_OUT its folder (default
# docs/design/trial/results); NODE_PATH defaults to npm's global root, where Playwright is.
#
# K9: the host's dist/ is hashed with `fields` alone installed, and again after the other four
# wheels; the server runs with a PATH that holds no Node; kit.cjs --phase base, then full. Between
# them frames.cjs times C1 and C2 on each route and K7 and P2 on the route chosen, and exact.py reads
# C3's points apart. K10: the three failcheck plugins installed beside the five, kit.cjs --phase
# failcheck, then removed. A step that fails is recorded in the results file, which is written
# whatever passes; the script exits 1 only where it cannot start.
#
# NANOPNP_KIT_SMOKE=1 runs each step on its smallest selection and writes results/smoke.json: a check
# of the harness, never a measure.
#
# NANOPNP_KIT_ROUTES, where set, is passed to frames.cjs's C1 and C2 as --routes; set and empty, that
# step is skipped and C1 and C2 read "not measured". NANOPNP_KIT_ROUTE, where set, is the route K7, P2
# and each kit.cjs phase run on, in place of the one C1 and C2 chose (WP8.02's D7).
set -uo pipefail

trial="$(cd "${1:?usage: kit.sh <trial dir> <port>}" && pwd)"
port="${2:?usage: kit.sh <trial dir> <port>}"
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
root="$(git -C "$here" rev-parse --show-toplevel)"
fixture="$(git -C "$trial" rev-parse --path-format=absolute --git-common-dir)/wp8.01/fixture"
py="$trial/.venv/bin/python"
url="http://127.0.0.1:$port/"
machine="${NANOPNP_MACHINE:-container}"
smoke=()
routes_args=()
frames_smoke=()
if [[ "${NANOPNP_KIT_SMOKE:-}" == 1 ]]; then
    machine=smoke
    routes_args=(--routes heatmap --pages 1)
    frames_smoke=(--marks p2)
    smoke=(--only c3,k11)
fi
# The smoke's --pages 1 stays where NANOPNP_KIT_ROUTES names the routes.
[[ -n "${NANOPNP_KIT_ROUTES:-}" ]] && routes_args=(--routes "$NANOPNP_KIT_ROUTES" "${routes_args[@]:2}")
forced="${NANOPNP_KIT_ROUTE:-}"
out="${NANOPNP_KIT_OUT:-$root/docs/design/trial/results}"
work="$(mktemp -d)"
pid=""
# Not `halt`: a trap that runs before such a function exists runs halt(8).
stop_server() { [[ -n "$pid" ]] && kill "$pid" 2> /dev/null && wait "$pid" 2> /dev/null; pid=""; }
trap 'stop_server; rm -rf "$work"' EXIT
export NODE_PATH="${NODE_PATH:-$(npm root -g)}"
node="$(command -v node)"

[[ -x "$py" ]] || { echo "kit: no $py; run env.sh" >&2; exit 1; }
[[ -d "$trial/host/dist" ]] || { echo "kit: no $trial/host/dist; build the host" >&2; exit 1; }
[[ -d "$fixture/run" ]] || { echo "kit: no fixture at $fixture; run $here/fixture.sh" >&2; exit 1; }
[[ -d "$here/node_modules/axe-core" ]] || (cd "$here" && npm ci --silent) || { echo "kit: npm ci failed" >&2; exit 1; }
mkdir -p "$out"

# The server's PATH: each entry of this one that holds no `node`.
nonode="$(tr ':' '\n' <<< "$PATH" | while read -r dir; do [[ -n "$dir" && ! -x "$dir/node" ]] && printf '%s:' "$dir"; done)"
nonode="${nonode%:}"

say() { printf 'kit: %s\n' "$*" >&2; }
hash_dist() { (cd "$trial/host/dist" && find . -type f | LC_ALL=C sort | xargs sha256sum | sha256sum | cut -d' ' -f1); }
install() { uv pip install -q --python "$py" --force-reinstall --no-deps "$@"; }
remove() { uv pip uninstall -q --python "$py" "$@" > /dev/null 2>&1 || true; }

serve() {
    local log="$work/server-$1.log"
    env PATH="$nonode" "$py" "$trial/server/server.py" --fixture "$fixture" --dist "$trial/host/dist" --port "$port" > "$log" 2>&1 &
    pid=$!
    for _ in $(seq 240); do
        grep -q "coarse's potential held" "$log" 2> /dev/null && return 0
        kill -0 "$pid" 2> /dev/null || break
        sleep 1
    done
    say "the server did not warm up; its log:"; cat "$log" >&2
    return 1
}
# Run a measuring script, its JSON to <name>.json; a failure leaves {"failed": <its stderr's tail>}.
measure() {
    local name=$1; shift
    say "$name"
    if ! "$node" "$@" --json > "$work/$name.json" 2> "$work/$name.err"; then
        "$node" -e 'const t=require("fs").readFileSync(process.argv[1],"utf8").slice(-1500); console.log(JSON.stringify({failed: t}))' "$work/$name.err" > "$work/$name.json"
    fi
}

no_node_where_served=$(env PATH="$nonode" bash -c 'command -v node > /dev/null && echo false || echo true')

# --- fields alone -------------------------------------------------------------------------------
remove nanopnp-trial-molecule nanopnp-trial-outline nanopnp-trial-table nanopnp-trial-volume \
    nanopnp-trial-broken nanopnp-trial-future nanopnp-trial-missing
install "$trial"/wheels/nanopnp_trial_fields-*.whl || { say "no fields wheel"; exit 1; }
before=$(hash_dist)
serve base && measure base "$here/kit.cjs" "$url" --phase base --route "${forced:-heatmap}"; stop_server

# --- the five -----------------------------------------------------------------------------------
install "$trial"/wheels/nanopnp_trial_{molecule,outline,table,volume}-*.whl || { say "a wheel is missing"; exit 1; }
after=$(hash_dist)
site="$("$py" -c 'import sysconfig; print(sysconfig.get_paths()["purelib"])')"
if serve full; then
    if [[ -n "${NANOPNP_KIT_ROUTES+set}" && -z "$NANOPNP_KIT_ROUTES" ]]; then
        say "routes: skipped, NANOPNP_KIT_ROUTES is empty"
    else
        measure routes "$here/frames.cjs" "$url" --marks c1,c2 "${routes_args[@]}"
    fi
    route=$("$node" -e 'try { console.log(JSON.parse(require("fs").readFileSync(process.argv[1], "utf8")).chosen || "") } catch { console.log("") }' "$work/routes.json")
    say "route chosen: ${route:-none, heatmap measured}"
    route="${route:-heatmap}"
    [[ -n "$forced" ]] && { route="$forced"; say "route measured: $route, from NANOPNP_KIT_ROUTE"; }
    measure frames "$here/frames.cjs" "$url" --marks k7,p2 --route "$route" "${frames_smoke[@]}"
    points=(--points "$work/points.json")
    (cd "$root" && uv run --frozen python "$here/exact.py" points) > "$work/points.json" 2> "$work/points.err" \
        || { say "exact.py points failed; C3 is not measured"; points=(); }
    measure full "$here/kit.cjs" "$url" --phase full --route "$route" "${points[@]}" --keys "$trial/keyboard.json" "${smoke[@]}"
    stop_server
    "$node" -e 'const f=require("fs"); const d=JSON.parse(f.readFileSync(process.argv[1],"utf8")); if (d.c3) f.writeFileSync(process.argv[2], JSON.stringify(d.c3))' "$work/full.json" "$work/c3.json"
    if [[ -f "$work/c3.json" ]]; then
        (cd "$root" && uv run --frozen python "$here/exact.py" check "$fixture/run" "$work/c3.json") > "$work/exact.json" 2> "$work/exact.err" \
            || echo '{"failed": "exact.py check"}' > "$work/exact.json"
    fi
fi

# --- three plugins that cannot load ---------------------------------------------------------------
rm -rf "$work/failwheels"
for name in broken future missing; do (cd "$trial/failcheck/$name" && uv build --wheel -q --out-dir "$work/failwheels" > /dev/null 2>&1); done
shopt -s nullglob
failwheels=("$work"/failwheels/*.whl)
shopt -u nullglob
# K10 measured without its three plugins would read as the host's miss: a build that fails is the harness's.
if (( ${#failwheels[@]} == 3 )) && install "${failwheels[@]}"; then
    serve failcheck && measure failcheck "$here/kit.cjs" "$url" --phase failcheck --route "${forced:-${route:-heatmap}}"; stop_server
else
    say "the failcheck wheels did not build or install; K10 is not measured"
fi
remove nanopnp-trial-broken nanopnp-trial-future nanopnp-trial-missing

# --- the results file ---------------------------------------------------------------------------
"$node" - "$work" "$out/$machine.json" "$machine" "$before" "$after" "$no_node_where_served" "$site" <<'EOF'
const fs = require("fs"), path = require("path");
const [work, file, machine, before, after, noNode, site] = process.argv.slice(2);
const read = (name) => { try { return JSON.parse(fs.readFileSync(path.join(work, `${name}.json`), "utf8")); } catch { return null; } };
const base = read("base"), routes = read("routes"), frames = read("frames"), full = read("full"), exact = read("exact"), fail = read("failcheck");
// K9's bundles: React 19's own marker in a plugin's built files.
const REACT = /react\.transitional\.element|__CLIENT_INTERNALS_DO_NOT_USE_OR_WARN_USERS_THEY_CANNOT_UPGRADE/;
const bundle = (name) => {
  const dir = path.join(site, `nanopnp_trial_${name}`, "static");
  if (!fs.existsSync(dir)) return null;
  const files = fs.readdirSync(dir, { recursive: true }).filter((f) => /\.js$/.test(f));
  const react = files.some((f) => REACT.test(fs.readFileSync(path.join(dir, f), "utf8")));
  return { files: files.length, react };
};
const bundles = Object.fromEntries(["fields", "table", "volume", "molecule", "outline"].map((n) => [n, bundle(n)]));
const allOrigins = [...new Set([...(base?.origins || []), ...(full?.origins || []), ...(fail?.origins || [])])];
const pageErrors = [...(base?.page_errors || []), ...(full?.page_errors || []), ...(routes?.page_errors || []), ...(frames?.page_errors || [])];
const k3 = full?.k3;
const played = (t) => (t?.actions ? `${t.actions.filter((a) => a.good).length} of ${t.actions.length}` : "failed");
const marks = {
  K1: full?.k1 && fail?.k1 && { runs: full.k1.runs + fail.k1.runs, failing: full.k1.failing + fail.k1.failing, met: full.k1.met && fail.k1.met },
  K2: full?.k2 && fail?.k2 && { runs: full.k2.runs + fail.k2.runs, failing: full.k2.failing + fail.k2.failing, met: full.k2.met && fail.k2.met },
  K3: k3 && { light: played(k3.light), dark: played(k3.dark), met: Boolean(k3.light?.met && k3.dark?.met) },
  K5: full?.k5 && { ...full.k5, idleRequests: undefined },
  K6: full?.k6 && { ...full.k6, boxes: undefined },
  K7: frames?.k7 && { route: frames.k7.route, median_ms: frames.k7.median_ms, p95_ms: frames.k7.p95_ms, lost: frames.k7.lost, met: frames.k7.met && frames.k7.lost === 0 },
  K9: {
    hashBefore: before, hashAfter: after, hashEqual: before === after, noNodeWhereServed: noNode === "true", origins: allOrigins,
    base: base?.plugins, full: full?.plugins, bundles,
    met: before === after && noNode === "true" && allOrigins.length === 1 && Boolean(base?.plugins?.met && full?.plugins?.met) && bundles.table?.react === false && bundles.fields?.react === true,
  },
  K10: fail?.plugins && { ...fail.plugins, pageErrors: fail.page_errors, met: fail.plugins.met && fail.page_errors.length === 0 },
  K11: full?.k11,
  C1: routes?.routes && {
    routes: Object.fromEntries(routes.routes.map((r) => [r.route, r.c1])), chosen: routes.chosen,
    met: routes.chosen ? true : routes.routes.some((r) => r.c1?.met),
  },
  C2: routes?.routes && { routes: Object.fromEntries(routes.routes.map((r) => [r.route, { ...r.c2, drag_ms: undefined, zoom_ms: undefined }])), chosen: routes.chosen, met: Boolean(routes.chosen) },
  C3: exact && { placed: full?.c3?.placed, max_relative: exact.max_relative, tolerance: exact.tolerance, largest_nodal: exact.largest_nodal, met: exact.met && full?.c3?.placed === 20 },
  P1: full?.p1,
  P2: frames?.p2 && { route: frames.p2.route, median_ms: frames.p2.median_ms, p95_ms: frames.p2.p95_ms, missed: frames.p2.missed, met: frames.p2.met },
  P3: full?.p3,
};
const first = full || base || routes || {};
const result = {
  machine, when: new Date().toISOString(), chromium: first.chromium ?? null, gpu: first.gpu ?? null, viewport: first.viewport ?? null,
  route: frames?.k7?.route ?? null, marks, page_errors: pageErrors, raw: { base, routes, frames, full, exact, failcheck: fail },
};
fs.writeFileSync(file, JSON.stringify(result, null, 1) + "\n");
const line = (m, v) => console.log(`${m.padEnd(4)} ${v == null ? "not measured" : v.met ? "pass" : "MISS"}`);
for (const [m, v] of Object.entries(marks)) line(m, v);
console.log(`results: ${file}`);
EOF
