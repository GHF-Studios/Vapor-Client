#!/usr/bin/env bash
set -euo pipefail

# PRE-ALPHA keeps the compatibility target fixed. Unseeded local releases
# start at 0.1.0; hosted releases advance after the newest available bootstrap.
compatibility_version=0.5.0
if [ "$#" -eq 0 ]; then
  printf '%s-pre-alpha-0.1.0\n' "$compatibility_version"
  exit 0
fi

latest_major=-1
latest_minor=-1
latest_patch=-1
for current_version in "$@"; do
  if [[ ! "$current_version" =~ ^0\.5\.0-pre-alpha-(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$ ]]; then
    echo "error: current version must use the pinned 0.5.0-pre-alpha SemVer form: $current_version" >&2
    exit 2
  fi
  current_major="${BASH_REMATCH[1]}"
  current_minor="${BASH_REMATCH[2]}"
  current_patch="${BASH_REMATCH[3]}"
  if (( current_major > latest_major ||
        (current_major == latest_major && current_minor > latest_minor) ||
        (current_major == latest_major && current_minor == latest_minor && current_patch > latest_patch) )); then
    latest_major="$current_major"
    latest_minor="$current_minor"
    latest_patch="$current_patch"
  fi
done

inner_major="$latest_major"
inner_minor="$latest_minor"
inner_patch="$latest_patch"
inner_patch=$((10#$inner_patch + 1))
printf '%s-pre-alpha-%s.%s.%s\n' \
  "$compatibility_version" "$inner_major" "$inner_minor" "$inner_patch"
