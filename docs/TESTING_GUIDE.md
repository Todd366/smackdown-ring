# Smackdown Ring Testing Guide

- Run `python -m unittest discover -v` to execute all unit and integration tests.
- Run `bash ops/verify_ring.sh` for full compilation and verification checks.
- Every new helper module in `ring_core/` should have corresponding coverage in `test_batchN.py`.
