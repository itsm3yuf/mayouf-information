#!/bin/sh
# Publish: build, commit, and push to both branches. The site is served from gh-pages.
# Usage: ./deploy.sh 2.0.1 "what changed"
set -e
cd "$(dirname "$0")"
git pull -q --rebase origin main   # the voice workflow commits clips to main
./build.sh "$1"
git add -A
git commit -q -m "Mayouf Information $1: $2"
git push -q origin main
git push -q origin main:gh-pages
