#!/bin/sh
# Daily backup for cPanel (Cron Jobs). Keeps 14 days in ~/backups.
# Cron command:  sh /home/CPANELUSER/rangichangi/deploy/cpanel_backup.sh
APP="$(cd "$(dirname "$0")/.." && pwd)"
DEST="$HOME/backups"; STAMP=$(date +%Y-%m-%d)
mkdir -p "$DEST"
[ -f "$APP/db.sqlite3" ] && cp "$APP/db.sqlite3" "$DEST/db-$STAMP.sqlite3"
tar -czf "$DEST/media-$STAMP.tar.gz" -C "$HOME/public_html" media 2>/dev/null
find "$DEST" -type f -mtime +14 -delete
