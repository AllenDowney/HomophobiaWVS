#!/usr/bin/env bash
# Push / pull HomophobiaWVS <-> Unity (rsync mirror; no .git on the cluster).
# Adapted from CultureWar 408bb44 scripts/unity_rsync.sh (read only there).
#
#   scripts/unity_rsync.sh push [--dry-run]   # code + aggregated cells (no microdata)
#   scripts/unity_rsync.sh pull [--dry-run]   # compact idata, diagnostics, logs from data/models/
#
# Requires Host unity in ~/.ssh/config, and UNITY_REMOTE (slurm/site.env).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
# The sandbox path is local configuration, kept out of git: slurm/site.env sets UNITY_REMOTE
# (see slurm/site.env.example).
[[ -f "${ROOT}/slurm/site.env" ]] && source "${ROOT}/slurm/site.env"
REMOTE="${UNITY_REMOTE:?set UNITY_REMOTE, e.g. in slurm/site.env}"
EXCLUDE="${ROOT}/unity_rsync.exclude"
STAMP="${ROOT}/UNITY_SYNC_STAMP"
cmd="${1:-}"; shift || true
DRY=(); for a in "$@"; do case "$a" in --dry-run|-n) DRY=(-n) ;; esac; done
write_stamp() {
  { echo "pushed_at=$(date -Is)"; echo "local_host=$(hostname)"
    echo "git_head=$(git -C "$ROOT" rev-parse HEAD)"
    if git -C "$ROOT" status --porcelain | grep -q .; then echo "git_dirty=1"; else echo "git_dirty=0"; fi
  } >"$STAMP"
}
case "$cmd" in
  push)
    write_stamp
    rsync -avP "${DRY[@]}" --delete --exclude-from="$EXCLUDE" "$ROOT"/ "$REMOTE"/
    # The cells derive from WVS/EVS (IVS Conditions of Use forbid redistribution): owner-only access.
    [[ ${#DRY[@]} -eq 0 ]] && ssh unity "chmod -R go-rwx ${REMOTE#unity:} && chmod 700 ${REMOTE#unity:}" ;;
  pull)
    mkdir -p "$ROOT"/data/models
    rsync -avP "${DRY[@]}" "$REMOTE"/data/models/ "$ROOT"/data/models/
    rsync -avP "${DRY[@]}" "$REMOTE"/logs/ "$ROOT"/logs/ ;;
  *) echo "Usage: $0 {push|pull} [--dry-run]" >&2; exit 2 ;;
esac
