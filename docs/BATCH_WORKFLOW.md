# Smackdown Ring Modular Batch Workflow

- Each batch script writes modular helpers under `ring_core/`, CLI/ops tools under `ops/`, documentation under `docs/`, and unit tests in `test_batchN.py`.
- Every batch compiles all `.py` files and runs `python -m unittest discover -v` to verify zero regressions.
