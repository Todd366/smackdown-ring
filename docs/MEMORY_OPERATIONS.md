# Smackdown Ring Memory Operations Guide

## Budgeted Context & Conflict Scans
- Use `ops/budget_preview.py --max-chars 2000` to fit pinned + recent active memories into a fixed context window.
- Use `ops/conflict_scan.py` to check for duplicate summaries or multiple pinned entries per room/kind.
- Use `ops/verify_latest_backup.py` to confirm the newest backup snapshot is valid JSON and compute its SHA-256.
