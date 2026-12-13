#!/usr/bin/env bash
# The trial's frames on a Colab T4 (D8): C1, C2 and P2 by frames.cjs on a graphics card, through
# colab_t4.py, written to docs/design/trial/results/t4.json.
#
#   .claude/scripts/gui/colab.sh <static build dir>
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

static="$(cd "${1:?usage: colab.sh <static build dir>}" && pwd)"
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
root="$(git -C "$here" rev-parse --show-toplevel)"
common="$(git -C "$here" rev-parse --path-format=absolute --git-common-dir)"
machine="${NANOPNP_MACHINE:-t4}"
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

[[ -n "${NANOPNP_COLAB_ADC:-}" ]] || { say "no NANOPNP_COLAB_ADC: the software mark gates alone (D8)"; failed login; }
[[ -f "$static/index.html" ]] || { say "no $static/index.html"; exit 1; }

# --- the CLI, by its wheel's sha256 ---------------------------------------------------------------
if [[ ! -x "$tools/bin/colab" ]] || [[ "$("$tools/bin/colab" version 2>/dev/null)" != *0.8.1* ]]; then
    say "installing google-colab-cli 0.8.1"
    mkdir -p "$tools"
    curl -fsSL -o "$work/google_colab_cli-0.8.1-py3-none-any.whl" "$wheel_url" || failed install
    echo "$wheel_sha256  $work/google_colab_cli-0.8.1-py3-none-any.whl" | sha256sum --check --quiet || failed install-sha256
    UV_TOOL_DIR="$tools/tools" UV_TOOL_BIN_DIR="$tools/bin" uv tool install -q --force \
        "$work/google_colab_cli-0.8.1-py3-none-any.whl" || failed install
fi

# --- the login: the secret's first JSON object, a trailing mark of the shell's dropped --------------
export GOOGLE_APPLICATION_CREDENTIALS="$work/adc.json"
python3 -c '
import json, os, sys
value, _ = json.JSONDecoder().raw_decode(os.environ["NANOPNP_COLAB_ADC"].strip())
fd = os.open(sys.argv[1], os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
with os.fdopen(fd, "w") as f:
    json.dump(value, f)
' "$GOOGLE_APPLICATION_CREDENTIALS" || failed login-file
say "usage before:"
colab usage >&2 || failed login

# --- the build, packed and split ------------------------------------------------------------------
mkdir -p "$work/stage"
ln -s "$static" "$work/stage/static"
cp "$here/frames.cjs" "$here/redraw.cjs" "$work/stage/"
printf '{"machine": "%s", "frames": %s}\n' "$machine" "$frames_args" > "$work/stage/args.json"
tar -czhf "$work/t4-build.tgz" -C "$work/stage" static frames.cjs redraw.cjs args.json || failed pack
split -b 3M -d -a 2 "$work/t4-build.tgz" "$work/t4-build.tgz.part"
say "build: $(du -h "$work/t4-build.tgz" | cut -f1), $(ls "$work"/t4-build.tgz.part* | wc -l) parts"

[[ "${NANOPNP_COLAB_DRY:-}" == 1 ]] && { say "dry: no session started"; exit 0; }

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
for mark, value in (data.get("marks") or {}).items():
    print(f"{mark:4} {'pass' if value.get('met') else 'MISS'}")
print(f"results: {sys.argv[1]}")
EOF
