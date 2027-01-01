#!/usr/bin/env bash
# Run a set of the comparison with the paper on GitHub, and fetch what it gives
# (SPECIFICATION.md section 7.6, the NOTE on the comparison).
#
# Usage: comparison_run.sh <branch> <marks|nightly|full> <folder>
#
# It dispatches ci.yml with `comparison: <set>` on the branch as GitHub holds it, writes the
# run's number to <folder>/run, and waits. Where that file is there already, it waits for the run
# it names and dispatches none, so the same command goes on after a wait that ended. Once the run
# has ended and its files are fetched, <folder>/results holds the file of each shard and the
# verdict's own, each in the folder of its artefact, and <folder>/run becomes <folder>/ended, so
# the same command then runs the set again.
#
# Exit codes: 0, the run passed; 1, it did not, or something here failed; 75, it still goes on
# after 110 minutes, and the same command waits again.
set -euo pipefail

if [[ $# -ne 3 || ! $2 =~ ^(marks|nightly|full)$ ]]; then
    echo "Usage: comparison_run.sh <branch> <marks|nightly|full> <folder>" >&2
    exit 1
fi
branch="$1" set="$2" folder="$3"
deadline=$((SECONDS + 110 * 60))
mkdir -p "$folder"

# The newest dispatch of this set on the branch, or 0. ci.yml names each by its set.
newest() {
    gh run list --workflow ci.yml --branch "$branch" --event workflow_dispatch --limit 50 \
        --json databaseId,displayTitle \
        --jq "[.[] | select(.displayTitle == \"comparison $set\") | .databaseId] | max // 0"
}

if [[ ! -s $folder/run ]]; then
    before="$(newest)"
    gh workflow run ci.yml --ref "$branch" -f "comparison=$set"
    run="$before"
    # GitHub lists a dispatched run some seconds later. Its number is above every earlier one's.
    for _ in {1..30}; do
        sleep 5
        run="$(newest)" || run="$before"
        if ((run > before)); then break; fi
    done
    if ((run <= before)); then
        echo "GitHub lists no new run of 'comparison $set' on $branch. Look for it before you start" \
            "another, and write its number to $folder/run." >&2
        exit 1
    fi
    echo "$run" > "$folder/run"
fi
run="$(< "$folder/run")"
title="$(gh run view "$run" --json displayTitle --jq .displayTitle)"
if [[ $title != "comparison $set" ]]; then
    echo "$folder/run names the run $run, '$title', and not one of 'comparison $set'." \
        "Give each set a folder of its own." >&2
    exit 1
fi
gh run view "$run" --json headSha,url --jq "\"run $run of \(.headSha): \(.url)\""

# A call that fails is made again at the next turn, so a lost connection does not end the wait.
until [[ "$(gh run view "$run" --json status --jq .status || true)" == completed ]]; do
    if ((SECONDS >= deadline)); then
        echo "run $run still goes on"
        exit 75
    fi
    sleep 60
done

# `gh` refuses to write over a file, so an earlier copy goes first.
rm -rf "$folder/results"
fetched=true
gh run download "$run" --dir "$folder/results" || fetched=false
gh run view "$run" --json jobs --jq '.jobs[] | select(.conclusion != "skipped")
    | "\(.name): \(.conclusion), \(((.completedAt | fromdate) - (.startedAt | fromdate)) / 60 | round) min"'
conclusion="$(gh run view "$run" --json conclusion --jq .conclusion)"
echo "run $run: $conclusion"
if [[ $fetched == false ]]; then
    echo "The run's files were not fetched. Where it left any, the same command fetches them;" \
        "remove $folder/run to run the set again." >&2
else
    mv "$folder/run" "$folder/ended"
fi
[[ $conclusion == success && $fetched == true ]]
