#!/usr/bin/env bash
# The page's frames on a Colab T4, through colab_t4.py.
#
#   .claude/scripts/gui/colab.sh <static build dir>
#   .claude/scripts/gui/colab.sh --workbench <out>
#
# The first measures C1, C2 and P2 on the trial's static build (WP8.01, D8) and writes
# docs/design/trial/results/t4.json. The second measures the rebuilt workbench (WP8.15, D10; criterion 7) and
# writes <out>/wp8.15-t4.json: the empty page's control and C2 on the finely meshed tube, then the charge map's
# redraw on the pore. It builds the page and the wheel, and packs them with the lock's versions, this folder, the
# two pictures that render_workbench.py crops, and the projects `fine` and `pore` from <git common dir>/wp8.08/,
# which render_workbench.py must have built. With NANOPNP_COLAB_DRY=1 it then unpacks the pack into an empty
# folder outside the repository, runs both measures there in software (NANOPNP_CHROMIUM names the browser), and
# writes <out>/wp8.15-t4-dry.json, starting no session: a check of the pack, never a measure. It exits 1 where that
# check fails; a login that fails is said, and does not stop it.
#
# <static build dir> is a build the page serves without a server, such as the host/static of WP8.01's trial
# (`npm run static -- <dir the server's --freeze wrote>`): it holds every answer frames.cjs's C1, C2
# and P2 ask for. NANOPNP_COLAB_ADC holds the text of an application-default login file
# (`gcloud auth application-default login` with the colaboratory scope); its first JSON object alone
# is written to a file of mode 600 that GOOGLE_APPLICATION_CREDENTIALS names, deleted on exit.
# NANOPNP_MACHINE names the results file (default `t4`), NANOPNP_KIT_OUT its folder.
# NANOPNP_KIT_SMOKE=1 measures the heatmap route on one page and writes t4-smoke.json: a check of
# the route, never a measure. NANOPNP_COLAB_DRY=1 stops before the session: the install, the login,
# `colab usage` and the pack alone.
#
# google-colab-cli 0.8.1 is installed by `uv tool install` from its wheel, checked by sha256, into
# <git common dir>/colab/. `colab run` takes one script and no file, so the build goes by the
# session's commands: new, upload (3 MB parts), exec, download, stop. `colab usage` is printed
# before and after. A step on this side that fails writes {"failed_at": <step>} to <machine>-failed.json
# beside the results file, which keeps its last measured run; the session is stopped on any exit.
# Exits 0 once a results or a failure file is written, 1 where it cannot start.
set -uo pipefail

usage="usage: colab.sh <static build dir> | colab.sh --workbench <out>"
workbench=""
static=""
if [[ "${1:?$usage}" == --workbench ]]; then
    workbench=1
    mkdir -p "${2:?$usage}"
    NANOPNP_KIT_OUT="$(cd "$2" && pwd)"
else
    static="$(cd "$1" && pwd)"
fi
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
root="$(git -C "$here" rev-parse --show-toplevel)"
common="$(git -C "$here" rev-parse --path-format=absolute --git-common-dir)"
machine="${NANOPNP_MACHINE:-${workbench:+wp8.15-}t4}"
dry=""
[[ "${NANOPNP_COLAB_DRY:-}" == 1 ]] && dry=1
frames_args='["--marks", "c1,c2,p2"]'
if [[ "${NANOPNP_KIT_SMOKE:-}" == 1 ]]; then
    machine="$machine-smoke"
    frames_args='["--marks", "c1,c2", "--routes", "heatmap", "--pages", "1"]'
fi
out="${NANOPNP_KIT_OUT:-$root/docs/design/trial/results}"
result="$out/$machine.json"
failure="$out/$machine-failed.json"
wheel_url="https://files.pythonhosted.org/packages/9c/d2/0dbeb2f3951169c85f22746c886fc500aab012d3cde71333a96457addbf1/google_colab_cli-0.8.1-py3-none-any.whl"
wheel_sha256="ea7cb8a6a2ec33ac02394dc7be8acd11ca1f31444e1fa529813e8298a1d0b29e"
tools="$common/colab"
session="nanopnp-t4-$(head -c 4 /dev/urandom | od -An -tx1 | tr -d ' \n')"
work="$(umask 077 && mktemp -d)"
started=""

say() { printf 'colab: %s\n' "$*" >&2; }
# Write {"machine", "failed_at", "tail"} where the route stopped before the VM's own results.
failed() {
    say "failed at $1"
    mkdir -p "$out"
    python3 - "$failure" "$machine" "$1" "$work/exec.log" <<'EOF'
import datetime, json, pathlib, sys
file, machine, step, log = sys.argv[1:]
text = pathlib.Path(log).read_text(errors="replace")[-1500:] if pathlib.Path(log).exists() else ""
record = {"machine": machine, "when": datetime.datetime.now(datetime.UTC).isoformat(), "failed_at": step, "tail": text}
pathlib.Path(file).write_text(json.dumps(record, indent=1) + "\n")
EOF
    [[ -n "$workbench" && -n "$dry" ]] && exit 1
    exit 0
}
colab() { "$tools/bin/colab" --auth adc --config "$work/sessions.json" "$@"; }
finish() {
    if [[ -n "$started" ]]; then
        say "stopping $session"
        colab stop -s "$session" > /dev/null 2>&1 || say "stop failed: run \`colab --auth adc sessions\` and stop it"
        say "usage after:"; colab usage >&2 || true
    fi
    rm -rf "$work"
}
trap finish EXIT

# The dry run of the workbench checks the pack, so a login or an install that fails is only said.
login_failed() {
    [[ -n "$workbench" && -n "$dry" ]] || failed "$1"
    say "the login's check failed at $1; the pack is checked all the same"
}

[[ -n "$workbench" || -f "$static/index.html" ]] || { say "no $static/index.html"; exit 1; }
login() {
    [[ -n "${NANOPNP_COLAB_ADC:-}" ]] || { say "no NANOPNP_COLAB_ADC: the software marks gate alone"; login_failed login; return; }

    # --- the CLI, by its wheel's sha256 ---------------------------------------------------------------
    if [[ ! -x "$tools/bin/colab" ]] || [[ "$("$tools/bin/colab" version 2>/dev/null)" != *0.8.1* ]]; then
        say "installing google-colab-cli 0.8.1"
        mkdir -p "$tools"
        curl -fsSL -o "$work/google_colab_cli-0.8.1-py3-none-any.whl" "$wheel_url" || { login_failed install; return; }
        echo "$wheel_sha256  $work/google_colab_cli-0.8.1-py3-none-any.whl" | sha256sum --check --quiet || { login_failed install-sha256; return; }
        UV_TOOL_DIR="$tools/tools" UV_TOOL_BIN_DIR="$tools/bin" uv tool install -q --force \
            "$work/google_colab_cli-0.8.1-py3-none-any.whl" || { login_failed install; return; }
    fi

    # --- the login: the secret's first JSON object, a trailing mark of the shell's dropped --------------
    export GOOGLE_APPLICATION_CREDENTIALS="$work/adc.json"
    python3 -c '
import json, os, sys
value, _ = json.JSONDecoder().raw_decode(os.environ["NANOPNP_COLAB_ADC"].strip())
fd = os.open(sys.argv[1], os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
with os.fdopen(fd, "w") as f:
    json.dump(value, f)
' "$GOOGLE_APPLICATION_CREDENTIALS" || { login_failed login-file; return; }
    say "usage before:"
    colab usage >&2 || login_failed login
}
login

# --- the build, packed and split ------------------------------------------------------------------
mkdir -p "$work/stage"
if [[ -n "$workbench" ]]; then
    (cd "$root" && uv run --frozen just web) > "$work/exec.log" 2>&1 || failed web
    (cd "$root" && uv build --wheel --quiet --out-dir "$work/stage/wheel") > "$work/exec.log" 2>&1 || failed wheel
    # Never `| grep -q`: under pipefail, a listing that grep stops reading fails.
    python3 -c '
import sys, zipfile
sys.exit("nanopnp/gui/workbench/static/index.html" not in zipfile.ZipFile(sys.argv[1]).namelist())
' "$work"/stage/wheel/nanopnp-*.whl || failed wheel-page
    (cd "$root" && uv export --frozen --quiet --no-emit-project --no-hashes --all-extras --group dev) \
        > "$work/stage/constraints.txt" 2> "$work/exec.log" || failed constraints
    scripts=.claude/scripts/gui
    renders=docs/design/trial/map-renders
    picture=canvas-map-and-cut-in-two-groups
    mkdir -p "$work/stage/repo/$scripts" "$work/stage/repo/$renders" "$work/stage/cache/wp8.08"
    tar -cf - -C "$here" --exclude=node_modules --exclude=__pycache__ . | tar -xf - -C "$work/stage/repo/$scripts" \
        || failed pack-scripts
    cp "$root/$renders/$picture"-{light,dark}.png "$work/stage/repo/$renders/" || failed pack-pictures
    for project in fine pore; do
        # The folder's name holds its script's digest, as render_workbench.py:project_folder reads it.
        built="$project-$(sha256sum "$here/$project.py" | cut -c1-12)"
        [[ -f "$common/wp8.08/$built/nanopnp-project.yaml" ]] \
            || { say "no $common/wp8.08/$built: render_workbench.py --frames builds it"; failed "project-$project"; }
        ln -s "$common/wp8.08/$built" "$work/stage/cache/wp8.08/$built"
    done
    printf '{"machine": "%s", "workbench": true}\n' "$machine" > "$work/stage/args.json"
else
    ln -s "$static" "$work/stage/static"
    cp "$here/frames.cjs" "$work/stage/"
    printf '{"machine": "%s", "frames": %s}\n' "$machine" "$frames_args" > "$work/stage/args.json"
fi
tar -czhf "$work/t4-build.tgz" -C "$work/stage" . || failed pack
split -b 3M -d -a 2 "$work/t4-build.tgz" "$work/t4-build.tgz.part"
say "build: $(du -h "$work/t4-build.tgz" | cut -f1), $(ls "$work"/t4-build.tgz.part* | wc -l) parts"

if [[ -n "$dry" ]]; then
    say "dry: no session started"
    [[ -n "$workbench" ]] || exit 0
    mkdir "$work/vm"
    cp "$work"/t4-build.tgz.part* "$here/colab_t4.py" "$work/vm/"
    (cd "$work/vm" && env -u VIRTUAL_ENV -u PYTHONPATH -u NODE_PATH -u NANOPNP_COLAB_ADC \
        NANOPNP_T4_DRY=1 NANOPNP_T4_ROOT="$work/vm" python3 colab_t4.py) 2>&1 | grep -v '^{' >&2
    [[ -f "$work/vm/t4.json" ]] || { say "the pack's check wrote no results"; exit 1; }
    cp "$work/vm/t4.json" "$out/$machine-dry.json"
    say "the pack's check: $out/$machine-dry.json"
    python3 -c '
import json, sys
found = json.load(open(sys.argv[1]))
print(json.dumps(found.get("marks"), indent=1))
print("failed_at:", found["failed_at"])
sys.exit(found["failed_at"] is not None)
' "$out/$machine-dry.json"
    exit
fi

# --- the session ----------------------------------------------------------------------------------
say "new session $session (T4)"
started=1
colab new -s "$session" --gpu T4 >&2 || failed session
for part in "$work"/t4-build.tgz.part*; do
    colab upload -s "$session" "$part" "$(basename "$part")" >&2 || failed upload
done
say "exec colab_t4.py"
colab exec -s "$session" --timeout 900 -f "$here/colab_t4.py" 2>&1 | tee "$work/exec.log" >&2
mkdir -p "$out"
if colab download -s "$session" t4.json "$work/t4.json" >&2 && python3 -c 'import json, sys; json.load(open(sys.argv[1]))' "$work/t4.json"; then
    cp "$work/t4.json" "$result"
elif grep -q T4-RESULT-END "$work/exec.log"; then
    say "download failed; the results from the run's output"
    sed -n '/^T4-RESULT-BEGIN/,/^T4-RESULT-END/p' "$work/exec.log" | sed '1d;$d' > "$result"
else
    failed exec
fi
python3 - "$result" <<'EOF'
import json, sys
data = json.load(open(sys.argv[1]))
print(f"failed_at: {data.get('failed_at')}")
print(f"renderer:  {data.get('renderer')}")
marks = data.get("marks") or {}
for each, value in (marks.get("control") or {}).items():
    print(f"control {each}: p95 {value.get('p95_ms')} ms")
for mark, value in marks.items():
    if not isinstance(value, dict) or "met" not in value:
        continue
    if "count" in value and not value["count"]:
        word = "not measured"
    elif value.get("gates", True) is None:
        word = "not judged, no control"
    elif value.get("gates") is False:
        word = "reported, gates nothing"
    else:
        word = "pass" if value["met"] else "MISS"
    print(f"{mark:7} {word}" + (f", p95 {value['p95_ms']} ms" if value.get("p95_ms") is not None else ""))
print(f"results: {sys.argv[1]}")
EOF
