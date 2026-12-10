#!/usr/bin/env bash
# Ask legacy GitHub Pages to build the latest commit on the default branch,
# then wait until that build finishes. A GITHUB_TOKEN push does not start
# this build on its own.
set -euo pipefail

: "${GH_TOKEN:?GH_TOKEN is required}"
repo="${GITHUB_REPOSITORY:?GITHUB_REPOSITORY is required}"
head="$(git rev-parse HEAD)"
requested_epoch="$(date -u +%s)"

echo "Requesting a Pages build of ${head}"
posted=0
for _try in 1 2 3 4 5 6; do
  if gh api --method POST -H "Accept: application/vnd.github+json" \
      "/repos/${repo}/pages/builds" > /tmp/pages-build-request.json; then
    posted=1
    break
  fi
  echo "Build request was not accepted yet. Retrying."
  sleep 10
done
if [[ "$posted" -ne 1 ]]; then
  echo "Could not request a Pages build."
  exit 1
fi
cat /tmp/pages-build-request.json

for attempt in $(seq 1 30); do
  gh api -H "Accept: application/vnd.github+json" \
    "/repos/${repo}/pages/builds/latest" > /tmp/pages-build-latest.json
  status="$(jq -r '.status' /tmp/pages-build-latest.json)"
  commit="$(jq -r '.commit' /tmp/pages-build-latest.json)"
  created="$(jq -r '.created_at' /tmp/pages-build-latest.json)"
  echo "attempt ${attempt}: status=${status} commit=${commit} created=${created}"
  if [[ "${commit}" == "${head}" ]]; then
    created_epoch="$(date -u -d "${created}" +%s)"
    # Allow a little clock skew between this runner and GitHub.
    recent=0
    if (( created_epoch + 180 >= requested_epoch )); then
      recent=1
    fi
    if [[ "${status}" == "built" && "${recent}" -eq 1 ]]; then
      echo "Pages build finished."
      exit 0
    fi
    if [[ "${status}" == "errored" && "${recent}" -eq 1 ]]; then
      echo "Pages build failed."
      cat /tmp/pages-build-latest.json
      exit 1
    fi
  fi
  sleep 10
done

echo "Timed out waiting for the Pages build."
cat /tmp/pages-build-latest.json
exit 1
