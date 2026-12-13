#!/usr/bin/env bash
# Publish a built web viewer to GitHub Pages as a plain static site.
#
#   tools/minis/publish_pages.sh [SITE]       SITE: a folder, or HOST:/path over ssh
#                                             (default: site)
#   e.g. tools/minis/publish_pages.sh dandy:/tmp/minis-web/site
#
# Copies SITE into a throwaway git repository (a temporary folder, removed on
# exit) and force-pushes it as the single commit of the gh-pages branch,
# which GitHub Pages serves ("Deploy from a branch": gh-pages, / (root)).
# Each publish replaces that one commit, so built files never pile up in
# history, and they never touch this repository's own .git.
#
# Commits as nstbayless <bayless96@proton.me>. Pushes over the same remote
# as this repository (the github-nstbayless SSH alias), so no gh login is used.
set -euo pipefail
site=${1:-site}
remote=${REMOTE:-$(git -C "$(dirname "$0")" remote get-url origin)}
branch=gh-pages

# run a command where the site lives
if [[ $site == *:* ]]; then host=${site%%:*}; dir=${site#*:}; at() { ssh "$host" "$@"; }
else dir=$site; at() { bash -c "$*"; }; fi
q=$(printf %q "$dir")

at "test -f $q/index.html" || { echo "no $site/index.html: build it with tools/minis/web.py" >&2; exit 1; }
size=$(at "du -sb $q | cut -f1")
echo "site: $site, $((size / 1048576)) MB"
if [ "$size" -gt $((950 * 1048576)) ]; then
  echo "too big for GitHub Pages (1 GB limit)" >&2; exit 1
fi
big=$(at "find $q -type f -size +50M")
if [ -n "$big" ]; then echo "files over 50 MB:" >&2; echo "$big" >&2; exit 1; fi

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
at "tar -cf - -C $q ." | tar -xf - -C "$tmp"
touch "$tmp/.nojekyll"          # serve files as they are, no Jekyll build

g() { git -C "$tmp" "$@"; }
g init -q -b "$branch"
g config user.name nstbayless
g config user.email bayless96@proton.me
g add -A
g commit -q -m "Web viewer site, built by tools/minis/web.py"
g push -q --force "$remote" "$branch:$branch"
echo "pushed $branch ($(g rev-parse --short HEAD)); Pages: https://nstbayless.github.io/roll-dog-models/"
