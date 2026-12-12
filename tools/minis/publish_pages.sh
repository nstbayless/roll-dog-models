#!/usr/bin/env bash
# Publish a built web viewer to GitHub Pages.
#
#   tools/minis/publish_pages.sh [SITE]       SITE: a folder, or HOST:/path over ssh
#                                             (default: site)
#   e.g. tools/minis/publish_pages.sh dandy:/tmp/minis-web/site
#
# Packs SITE into site.tar, replaces the asset on the release tagged "site"
# (created on first use), and starts .github/workflows/pages.yml, which
# deploys it. The tar is a temporary file, removed on exit. The site is
# never committed: GitHub Pages serves at most 1 GB, and built binaries in
# git history would bloat every clone.
#
# gh acts as GH_USER (default nstbayless, the repo owner) for these commands
# only, whichever gh account is active; set GH_USER= to use the active one.
set -euo pipefail
site=${1:-site}
repo=${REPO:-nstbayless/roll-dog-models}
GH_USER=${GH_USER-nstbayless}
if [ -n "$GH_USER" ]; then
  GH_TOKEN=$(gh auth token --user "$GH_USER")
  export GH_TOKEN
fi
login=$(gh api user -q .login)
[ "$(gh api "repos/$repo" -q .permissions.push)" = true ] \
  || { echo "gh account $login cannot push to $repo" >&2; exit 1; }
echo "publishing as $login to $repo"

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
at "touch $q/.nojekyll && tar -cf - -C $q ." > "$tmp/site.tar"

if ! gh release view site --repo "$repo" >/dev/null 2>&1; then
  gh release create site --repo "$repo" --title "Web viewer site" \
    --notes "Built web viewer, deployed to GitHub Pages by .github/workflows/pages.yml. Replaced on every publish." \
    --latest=false
fi
gh release upload site "$tmp/site.tar" --repo "$repo" --clobber
gh workflow run pages.yml --repo "$repo"
echo "deploying: https://${repo%%/*}.github.io/${repo#*/}/  (gh run watch --repo $repo)"
