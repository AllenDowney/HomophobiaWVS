#!/usr/bin/env bash
# Publish site/ to the gh-pages branch (GitHub Pages: allendowney.github.io/HomophobiaWVS).
# Run only when Allen asks. Build and check first:
#   .venv/bin/python scripts/build_country_pages.py && .venv/bin/python scripts/check_country_pages.py
# Each publication also needs a citation sent to the EVS and WVS repositories (CLAUDE.md).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
[[ -z "$(git -C "$ROOT" status --porcelain -- estimates scripts)" ]] || { echo "commit estimates/ and scripts/ first" >&2; exit 1; }
SRC="$(git -C "$ROOT" rev-parse --short HEAD)"
VERSION="$(cat "$ROOT/estimates/VERSION")"
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
git -C "$ROOT" fetch -q origin gh-pages
git -C "$ROOT" worktree add -q "$TMP/pages" origin/gh-pages
cd "$TMP/pages"
git rm -rq . && cp -r "$ROOT/site/." . && touch .nojekyll
git add -A .
git commit -qm "Country pages from estimates $VERSION (built at HomophobiaWVS $SRC)" || echo "no changes"
git push -q origin HEAD:gh-pages
cd "$ROOT" && git worktree remove --force "$TMP/pages"
echo "published estimates $VERSION from $SRC"
