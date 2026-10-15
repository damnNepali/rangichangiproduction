#!/bin/sh
# Daily backup of the database and uploaded photos. Keeps 14 days.
# Add to crontab (crontab -e):  30 2 * * * /home/rangichangi/app/deploy/backup.sh
set -e
DEST=/home/rangichangi/backups
STAMP=$(date +%Y-%m-%d)
mkdir -p "$DEST"
pg_dump rangichangi | gzip > "$DEST/db-$STAMP.sql.gz"
tar -czf "$DEST/media-$STAMP.tar.gz" -C /home/rangichangi/app media
find "$DEST" -type f -mtime +14 -delete
