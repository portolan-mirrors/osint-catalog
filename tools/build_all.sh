#!/usr/bin/env bash
# Rebuild every built collection, then the icons, the root catalog and the gates.
# Builders download their own sources into sources/ (gitignored), so a fresh
# checkout rebuilds the whole catalog with this script.
#
# A builder that needs a credential reads it from the environment. It stops the
# run with a message that names the variable when the variable is missing.
# Export the variable before this script. Never write one into the repository
# (AGENTS.md).
#
# Every collection is listed in build order per HANDOFF.md. A builder that does
# not exist yet is skipped, so a new builder joins the run as soon as someone
# writes it.
#
# Pass --skip-heavy to skip the GDELT builders. They need a cloud workspace.
# See portolan-mirrors/osint-catalog#1.
set -euo pipefail
cd "$(dirname "$0")/.."
PY=${PYTHON:-python3}

skip_heavy=false
while [[ $# -gt 0 ]]; do
  case "$1" in
    --skip-heavy) skip_heavy=true ; shift ;;
    *) echo "unknown flag: $1" >&2 ; exit 1 ;;
  esac
done

# Phase 1, tier 1, in build order per HANDOFF.md.
ORDER=(
  "gur-vessels"
  "gur-ports"
  "gur-port-visits"
  "gur-companies"
  "gur-masters"
  "ucdp-ged"
  "ucdp-candidate"
  "gdelt-events"
  "gdelt-conflict-events"
  "gdelt-event-grid"
  "unosat-gaza-damage"
  "unosat-ukraine-damage"
  "firms-conflict-fires"
  "ofac-sdn-vessels-aircraft"
  "uk-sanctions-list"
  "bellingcat-ukraine-civilian-harm"
  "deepstatemap"
  "isw-control-of-terrain"
  "ref-fieldmaps-admin"
  "ref-ghsl-population"
  "ref-worldpop-h3"
  "ref-gem-energy"
  "ref-overture"
  "ref-unosat"
  "ref-firms"
  "ref-maritime"
)

# Tier 3 derived products. They read the collections above, so they run last.
LAST=(
  "sanctioned-vessels"
  "all-conflict-events"
)

# The gdelt-* builders that --skip-heavy must NOT skip. gdelt-conflict-events
# is a filtered slice, not the archive: a cold build downloads about 255 MB of
# zips and takes about 42 minutes, and a warm rebuild takes about 60 seconds.
# It is meant to run on the maintainer's Mac. The full archive, the H3 grid,
# Mentions and the GKG subsets are the heavy ones, and GitHub issue 1 tracks
# them for a cloud workspace.
NOT_HEAVY="gdelt-conflict-events"

# True when the builder for $1 must not run in this invocation.
heavy() {
  [ "$skip_heavy" = true ] || return 1
  [[ "$1" == gdelt-* ]] || return 1
  for id in $NOT_HEAVY; do
    [ "$1" = "$id" ] && return 1
  done
  return 0
}

run_builder() {
  local id="$1"
  local f="tools/collections/build_${id}.py"
  [ -f "$f" ] || return 0
  if heavy "$id"; then
    echo "skip (heavy): $id"
    return 0
  fi
  echo "build: $id"
  "$PY" "$f"
}

for id in ${ORDER[@]+"${ORDER[@]}"}; do
  run_builder "$id"
done

# Tier 2 and anything else with a builder that the lists above do not name.
for f in tools/collections/build_*.py; do
  [ -f "$f" ] || continue
  id=$(basename "$f" .py)
  id=${id#build_}
  [[ " ${ORDER[*]-} " == *" $id "* ]] && continue
  [[ " ${LAST[*]-} " == *" $id "* ]] && continue
  run_builder "$id"
done

for id in ${LAST[@]+"${LAST[@]}"}; do
  run_builder "$id"
done

"$PY" tools/icons.py
"$PY" tools/make_catalog.py
"$PY" tests/run_all.py
