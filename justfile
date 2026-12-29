# The commands people and agents run, in one place (CLAUDE.md, Commands). `uv sync` installs just
# with the dev tools; `uv run just` lists the recipes and `uv run just <recipe>` runs one.
#
# No recipe commits or pushes but `land`: the gate hook judges the command as typed, so `git commit`
# and `git push` stay commands of their own, and `land` runs the push gate itself before it pushes.

set shell := ["bash", "-euo", "pipefail", "-c"]
set positional-arguments

# List the recipes
default:
    @{{just_executable()}} --list --unsorted

# Refresh .venv from uv.lock as it is, as the session hook does
sync:
    uv sync --all-extras --frozen

# The default test selection: Tiers 1 and 2 without the nightly walks and the slow tests
test *args:
    uv run pytest "$@"

# The default selection in parallel
test-parallel:
    OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
        uv run pytest -n auto --dist loadfile

# By these times CI's browser legs and its component tests' legs are cut (tests/gui/seconds.json and
# web/tests/seconds.json). The run's id is the number after /actions/runs/ in its address.
# Record each browser test's and component test file's time in a passed CI run
gui-seconds run:
    uv run .github/scripts/gui_seconds.py "$1"

# The list is tests/ci_tests.txt, by the limit of tests/ci_selection.py. The run includes the tests it
# lists now, so it takes about 6 minutes on four idle cores; a test marked `ci` in its file stays out.
# It fails where a backend is missing, since a skipped test has no time and would leave the list.
# List the tests too slow for the push gate, which only CI then runs
ci-tests:
    OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
        NANOPNP_REQUIRE_BROWSER=1 NANOPNP_REQUIRE_GMSH=1 NANOPNP_REQUIRE_APBS=1 \
        uv run pytest -q -n auto --dist loadfile -m "(tier1 or tier2) and not ci" --record-ci-tests

# Lint, format check and strict types; the gate adds the lock and records checks
lint:
    uv run ruff check .
    uv run ruff format --check .
    uv run mypy src/

# Apply ruff's fixes and format
fix:
    uv run ruff check --fix .
    uv run ruff format .

# The documentation build with CI's checks: the docs tools, the records, links, style, strict build
docs: docs-sync docs-build

# What the documentation build needs, added to .venv
[private]
docs-sync:
    uv sync --all-extras --group docs --frozen

# The build and its checks on .venv as it is, which `land` runs beside the push gate
[private]
docs-build $UV_NO_SYNC="1":
    uv run .claude/scripts/decisions.py --check
    uv run .claude/scripts/bibliography.py --check
    uv run docs/scripts/brand.py --check
    uv run docs/scripts/figures.py --check
    uv run docs/scripts/generate.py
    uv run docs/scripts/explainers.py check
    uv run .claude/scripts/links.py
    uv run .claude/scripts/user_docs_lint.py
    uv run mkdocs build --strict -f mkdocs.generated.yml

# <run> is the number after /actions/runs/ in the address of the workflow's run, which a person starts by
# hand (.github/workflows/trial-fixture.yml, `explainers`). It writes docs/explainers/<name>.json, to commit,
# and prints each state whose current moved by more than 1% or whose status changed
# Take the results of a run into the explainers' indexes
explainer-data run:
    uv run docs/scripts/explainers.py take "$1"

# The pinned files come from the release `explainer-data`. It solves about 66 states, 30 of them to compare and
# the rest on the way to those, in some ten minutes on four cores by estimate; `--record` writes the version into the indexes
# Solve a few states of each explainer again, and say whether its data need a new computation
explainer-confirm *args:
    OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 uv run docs/scripts/explainers.py confirm "$@"

# Build the workbench's front end into src/nanopnp/gui/workbench/static/ with Node 22.12 or later, then
# the example plugin and its wheel, which VER-101 loads, and Comment Mode, the development plugin, and its
# wheel (tools/comment-mode/); Biome first checks the format and lint of the three folders and of the
# documentation's explainers, whose types the build checks too, then Knip web/ for what nothing uses,
# and npm installs a folder's packages again only where its lock moved (ADR-004's packaging NOTE)
web: web-install
    cd web && npx biome ci --colors=off . ../examples/plugin ../tools/comment-mode ../docs/javascripts/explainers && npx knip --treat-config-hints-as-errors && npm run build
    cd examples/plugin && { cmp -s package-lock.json node_modules/.lock || { npm ci --no-audit --no-fund && cp package-lock.json node_modules/.lock; }; } && npm run build
    uv build --wheel examples/plugin --out-dir examples/plugin/dist --quiet
    cd tools/comment-mode && { cmp -s package-lock.json node_modules/.lock || { npm ci --no-audit --no-fund && cp package-lock.json node_modules/.lock; }; } && npm run build
    uv build --wheel tools/comment-mode --out-dir tools/comment-mode/dist --quiet

# Each draws one view, or the whole page, in a headless Chromium over the answers of web/tests/answers/, with no
# server (web/vitest.config.mjs). The arguments go to `vitest run`, as `just web-test tests/views/table.test.ts`
# Run the workbench's component tests
web-test *args: web-install
    cd web && npx patch-package --error-on-fail && npx vitest run "$@"

# web/'s packages as its lock and web/patches/ have them, installed again where either moved: `npm ci` applies the
# patches, and the build and `web-test` fail on a package that a patch does not fit
[private]
web-install:
    node -e 'const [a, b] = process.versions.node.split(".").map(Number); process.exit(a > 22 || (a === 22 && b >= 12) ? 0 : 1)' 2>/dev/null || \
        { echo "the workbench's build needs Node 22.12 or later on PATH (https://nodejs.org)" >&2; exit 1; }
    cd web && { cat package-lock.json patches/* | cmp -s - node_modules/.lock || { npm ci --no-audit --no-fund && cat package-lock.json patches/* > node_modules/.lock; }; }

# <folder> is <suite>/<state> under web/tests/answers/, whose index.json, written by hand, names the reads,
# or `all`, or `writes` for web/tests/writes.json, the arguments each write takes, which `all` records too;
# the test that compares each answer with the server's then runs on what was recorded
# `explainers` solves the small study whose index and maps web/tests/explainers/ draws the viewer from
# Record the answers the component tests draw from, on Linux, as the workbench's server gives them now
web-answers folder:
    NANOPNP_REQUIRE_BROWSER=1 uv run pytest -q \
        {{ if folder == "explainers" { "tests/tier1/validation/test_explainers.py -k component_tests" } else { "tests/tier1/gui/test_gui_answers.py" } }} \
        --record-answers "$1"

# The workbench under --dev with Comment Mode, which `just web` builds: Accel Shift K freezes the window. Run
# beside the environment, never installed into it: an installed extension makes every process load the
# library's registrar (ADR-004's NOTE on the front end rebuilt). The arguments go to `nanopnp gui`
comment-mode *args:
    NANOPNP_DEV_TOOLS=1 uv run --with-editable ./tools/comment-mode nanopnp gui --dev "$@"

# Remove Comment Mode's bundles and the QA agent's runs from $NANOPNP_FEEDBACK, else .nanopnp/feedback/,
# except those written in the last 10 minutes; --older-than-days N, --resolved-only and --dry-run narrow it (RUL-p941-4)
clean-feedback *args:
    PYTHONPATH=tools/comment-mode uv run python -m nanopnp_comment_mode.clean "$@"

# Close a comment of a bundle, as in `just resolve-feedback <session> 2.1 resolved "fixed in 1a2b3c4"`
resolve-feedback *args:
    PYTHONPATH=tools/comment-mode uv run python -m nanopnp_comment_mode.resolve "$@"

# Write the decisions pages, the review register and the indexes of the plans and reviews into
# docs/_generated/project/ for a local read; the site builds them, and none is committed
records:
    uv run .claude/scripts/decisions.py
    uv run .claude/scripts/index_records.py

# Print a folder's full listing: its index.md's lines, then each file it does not list yet, which a
# phase's close adds (SPECIFICATION.md §8.2.67 BQ9)
listing folder:
    uv run python -m nanopnp.validation.okf {{folder}}

# Check the records: the holds files' entries and the review items, numbers two items share, links
check-records:
    uv run .claude/scripts/decisions.py --check
    uv run .claude/scripts/bibliography.py --check
    uv run .claude/scripts/duplicates.py
    uv run .claude/scripts/links.py

# Print a clause of the specification with its NOTEs and rulings
clause id:
    uv run .claude/scripts/clause.py "$1"

# The push gate into a log that ends in "exit <status>"; an agent starts it in the background
gate log=(env("TMPDIR", "/tmp") / "nanopnp-gate.log"):
    status=0; .claude/hooks/gate.sh run > "$1" 2>&1 || status=$?; echo "exit $status" >> "$1"; exit $status

# Record the verification ledger into tests/data/ledger.json (FR-45); on Linux, never under CI
ledger:
    NANOPNP_RECORD_LEDGER=tests/data/ledger.json OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 uv run pytest -m ledger -n auto --dist loadfile

# .claude/workflow/land.md's steps 1 to 6, into a log whose last lines are "land: …" and "exit <status>";
# an agent starts it in the background. `just land <log> --lease <sha>` pushes a branch rewritten on main;
# `just land <log> --onto-main` brings a branch behind main up to date, repairing what it can; and
# `--group` after either joins the branch's commits before its pull request is marked ready. The
# log comes first
land log=(env("TMPDIR", "/tmp") / "nanopnp-land.log") *args:
    status=0; .claude/scripts/land.sh "${@:2}" > "$1" 2>&1 || status=$?; echo "exit $status" >> "$1"; exit $status

# The commit gate by hand, to reproduce a refusal
commit-gate:
    echo '{"tool_input":{"command":"git commit"}}' | .claude/hooks/gate.sh

# The resolved environment and data locations
env:
    uv run nanopnp --env

# Gmsh's system libraries, which the push gate needs (Debian or Ubuntu, as root)
gmsh-libs:
    libs="libglu1-mesa libxft2 libxinerama1 libxcursor1"; \
        apt-get install -y --no-install-recommends $libs || \
        { apt-get update && apt-get install -y --no-install-recommends $libs; }
