#!/usr/bin/env bash
# Timestamped backup with rotation.
# Usage: lab-backup.sh <source-dir> <backup-dir> [keep-count]
set -euo pipefail
SRC="${1:?source dir required}"; DEST="${2:?backup dir required}"; KEEP="${3:-3}"
mkdir -p "$DEST"
stamp="$(date +%Y%m%d-%H%M%S)"
archive="$DEST/backup-${stamp}.tar.gz"
tar -czf "$archive" -C "$(dirname "$SRC")" "$(basename "$SRC")"
echo "created $archive ($(stat -c%s "$archive") bytes)"
# Rotate: keep newest $KEEP archives
ls -1t "$DEST"/backup-*.tar.gz | tail -n +"$((KEEP+1))" | while read -r old; do
  rm -f "$old"; echo "rotated out $old"
done
echo "retained: $(ls -1 "$DEST"/backup-*.tar.gz | wc -l) archive(s)"
