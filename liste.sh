#!/usr/bin/env bash
# Frischt die gemeinsame Liste (repo.json und READMEs) in diesem Repo auf. Jedes hochladen.sh startet es nach dem Hochladen.
# bash liste.sh GITHUBNAME [REPO]
set -euo pipefail
cd "$(dirname "$0")"
user=$1
python3 sammeln.py "$@"
git add repo.json README.md README.en.md
git diff --cached --quiet && exit 0
git -c user.name="$user" -c user.email="$user@users.noreply.github.com" commit --quiet -m "Liste der Plugins"
git push --quiet
