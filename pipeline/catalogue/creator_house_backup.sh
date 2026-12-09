#!/bin/sh
# An independent backup of the creator-house run, outside the worktree and outside Git:
#   sh pipeline/catalogue/creator_house_backup.sh [label]
# Writes $JAMNOVA/backups/<date>-creator-house-<label>/ holding a Git bundle of the
# branch (every commit), and archives of what Git ignores: exports and manifests, the uploaded
# batches, the house textures and the judging pictures. Restricted reference pictures are not copied.
set -e
cd "$(dirname "$0")/../.."
label=${1:-checkpoint}
JAMNOVA=$(cd "$(git rev-parse --git-common-dir)/.." && pwd)   # the main checkout, wherever it is
dest=$JAMNOVA/backups/$(date +%Y-%m-%d)-creator-house-$label
mkdir -p "$dest"
git bundle create "$dest/experiment-creator-house.bundle" experiment/creator-house >/dev/null 2>&1
git log --oneline -1 > "$dest/HEAD.txt"
git status --short > "$dest/uncommitted.txt"
tar -czf "$dest/exports.tar.gz" assets/generated/blender
tar -czf "$dest/roblox-batches.tar.gz" assets/roblox-ready/_batches assets/roblox-ready/_scripts
tar -czf "$dest/house-textures.tar.gz" assets/textures/house-tiles
tar -czf "$dest/pictures.tar.gz" assets/generated/props-run
cp art/production/creator-house/*.md art/production/creator-house/*.txt art/production/creator-house/*.json "$dest/" 2>/dev/null || true
du -sh "$dest"
ls "$dest"
