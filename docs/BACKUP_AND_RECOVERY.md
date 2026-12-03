# Smackdown Ring Backup & Recovery

- Inspect rolling snapshots via `python ops/backup_list.py`.
- Verify the newest backup via `python ops/verify_latest_backup.py`.
- Prune excess old snapshots while retaining the newest N via `python ops/prune_backups.py --keep 10`.
