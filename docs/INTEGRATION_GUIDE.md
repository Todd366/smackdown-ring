# Smackdown Ring Integration Guide

- Import pure state/memory/relay helpers from `ring_core` so `app.py` and `relay_cli.py` stay clean and easy to test.
- Add thin CLI wrappers under `ops/` for repeatable diagnostics and operator workflows.
- Keep unit tests in `test_batchN.py` aligned with helper behavior.
